using System.ComponentModel;
using System.Diagnostics;
using System.IO;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Media;

namespace InferenceLab;

public partial class MainWindow : Window
{
    private enum State { Idle, Starting, Ready, Stopping, Failed }

    private readonly IReadOnlyList<SystemProfile> systems;
    private EngineSession? session;
    private CancellationTokenSource? lifetime;
    private Task? stopTask;
    private string? lastRunDirectory;
    private MonitorContext? monitored;
    private MonitorWindow? monitorWindow;
    private bool allowClosing;
    private bool closePending;

    public MainWindow()
    {
        InitializeComponent();
        var (loadedSystems, warning) = SystemProfile.Load(AppContext.BaseDirectory);
        systems = loadedSystems;
        SystemPicker.ItemsSource = systems;
        SystemPicker.SelectedIndex = 0;
        ModelPicker.ItemsSource = Profile.All;
        ModelPicker.SelectedIndex = 0;
        if (warning != null)
            StatusDetails.Text = warning;
        // Detect after Loaded: the window is built before App.Run starts the dispatcher, so awaiting here
        // would resume off the UI thread and the selection update would fail silently.
        Loaded += async (_, _) => await DetectGpuAsync();
        Closed += (_, _) => { OverlayWindow.CloseIfOpen(); monitorWindow?.Close(); };
    }

    private async Task DetectGpuAsync()
    {
        var gpu = await Task.Run(GpuInfo.Detect);
        if (gpu == null)
        {
            DetectedGpuText.Text = "GPU not detected (manual)";
            return;
        }

        var matched = SystemProfile.MatchGpu(systems, gpu);
        if (matched != null)
        {
            DetectedGpuText.Text = $"Auto: {gpu.DisplayLabel}";
            if (session == null && stopTask == null)
                SystemPicker.SelectedItem = matched;
        }
        else
        {
            DetectedGpuText.Text = $"Detected: {gpu.DisplayLabel} (no preset match)";
        }
    }

    private void OnSystemChanged(object sender, SelectionChangedEventArgs args)
    {
        if (SystemDescriptionText == null || SystemPicker.SelectedItem is not SystemProfile system)
            return;
        SystemDescriptionText.Text = system.Description;
    }

    private void OnModelChanged(object sender, SelectionChangedEventArgs args)
    {
        if (ThinkingOff == null || ModelPicker.SelectedItem is not Profile profile)
            return;
        ThinkingOff.IsEnabled = profile.SupportsThinkingOff;
        ThinkingOff.ToolTip = profile.SupportsThinkingOff ? null : "This Inkling profile requires a thinking budget. Use Low for a short budget.";
        if (!profile.SupportsThinkingOff && ThinkingPicker.SelectedItem == ThinkingOff)
            ThinkingPicker.SelectedItem = ThinkingLow;
        ThinkingMax.IsEnabled = profile.SupportsThinkingMax;
        ThinkingMax.ToolTip = profile.SupportsThinkingMax
            ? $"Up to {Profile.InklingMaxThinkingBudget / 1024}K thinking tokens, for hard coding and long reasoning. Clients must allow that many output tokens."
            : "Max is only for the Inkling profiles. This model already thinks up to 8K tokens at High.";
        if (!profile.SupportsThinkingMax && ThinkingPicker.SelectedItem == ThinkingMax)
            ThinkingPicker.SelectedItem = ThinkingHigh;
    }

    private async void OnStart(object sender, RoutedEventArgs args)
    {
        if (session != null || stopTask != null ||
            SystemPicker.SelectedItem is not SystemProfile system ||
            ModelPicker.SelectedItem is not Profile profile ||
            ContextPicker.SelectedItem is not ComboBoxItem window || !int.TryParse(window.Tag as string, out var context) ||
            ThinkingPicker.SelectedItem is not ComboBoxItem level || !Enum.TryParse<ThinkingLevel>(level.Tag as string, out var thinking))
            return;

        lastRunDirectory = null;
        SetState(State.Starting, $"Loading {profile.Engine} ({system.Name}) at {context / 1024}K context. You can stop while it loads.");
        EngineSession? started = null;
        var cancellation = new CancellationTokenSource();
        lifetime = cancellation;
        try
        {
            lastRunDirectory = EngineSession.CreateRunDirectory(profile, system);
            LogButton.IsEnabled = true;
            started = EngineSession.Start(AppContext.BaseDirectory, system, profile, context, thinking, lastRunDirectory);
            session = started;
            monitored = new MonitorContext(started, lastRunDirectory, profile, system, context, $"{level.Content}");
            await started.WaitForReadyAsync(cancellation.Token);
            if (cancellation.IsCancellationRequested || session != started)
                return;
            if (profile.WarmUp(system) is { } warmUp)
            {
                SetState(State.Starting, $"Warming up {profile.Title}: reading the model in from the SSD so the first request runs at full speed.");
                await started.WarmUpAsync(warmUp.Prompt, warmUp.MaxTokens, cancellation.Token);
                if (cancellation.IsCancellationRequested || session != started)
                    return;
            }
            monitored.Ready = DateTime.Now;
            var detail = $"{profile.Title} is ready on {system.Name} at {context / 1024}K. Thinking default is {level.Content}.";
            if (!profile.HasBrowserChat)
                detail += " Connect your client to the API endpoint below.";
            SetState(State.Ready, detail);
            ChatButton.IsEnabled = profile.HasBrowserChat;
            _ = WatchAsync(started, cancellation.Token);
        }
        catch (OperationCanceledException) when (cancellation.IsCancellationRequested) { }
        catch (Exception error)
        {
            if (cancellation.IsCancellationRequested)
                return;
            if (started != null && session == started)
                await StopAsync();
            else
            {
                cancellation.Dispose();
                lifetime = null;
            }
            SetState(State.Failed, error.Message);
        }
    }

    private async Task WatchAsync(EngineSession started, CancellationToken cancellation)
    {
        try
        {
            await started.WaitForExitAsync(cancellation);
            if (session != started || cancellation.IsCancellationRequested)
                return;
            await StopAsync();
            SetState(State.Failed, "The engine exited. Open the logs for details.");
        }
        catch (OperationCanceledException) when (cancellation.IsCancellationRequested) { }
        catch (ObjectDisposedException) when (cancellation.IsCancellationRequested) { }
    }

    private async void OnStop(object sender, RoutedEventArgs args) => await StopAsync();

    private Task StopAsync()
    {
        if (stopTask != null)
            return stopTask;
        if (session is not { } active)
            return Task.CompletedTask;
        SetState(State.Stopping, "Closing the server and releasing the model.");
        lifetime?.Cancel();
        stopTask = StopCoreAsync(active);
        return stopTask;
    }

    private async Task StopCoreAsync(EngineSession active)
    {
        await Task.Yield();
        try
        {
            await active.StopAsync();
            if (monitored?.Session == active)
                monitored.Stopped = DateTime.Now; // Before the status changes, so the Monitor and overlay never lag it.
            SetState(State.Idle, "Model unloaded. Select a model to start again.");
        }
        catch (Exception error)
        {
            SetState(State.Failed, error.Message);
        }
        finally
        {
            if (monitored?.Session == active && monitored.Stopped == null)
                monitored.Stopped = DateTime.Now;
            active.Dispose();
            session = null;
            lifetime?.Dispose();
            lifetime = null;
            stopTask = null;
        }
    }

    private async void OnClosing(object? sender, CancelEventArgs args)
    {
        if (allowClosing || (session == null && stopTask == null))
            return;
        args.Cancel = true;
        if (closePending)
            return;
        closePending = true;
        await StopAsync();
        allowClosing = true;
        Close();
    }

    private void OnMonitor(object sender, RoutedEventArgs args) => ShowMonitor();

    private void ShowMonitor()
    {
        if (monitorWindow == null)
        {
            monitorWindow = new MonitorWindow(() => monitored, systems, ShowMonitor) { Owner = null };
            monitorWindow.Closed += (_, _) => monitorWindow = null;
            monitorWindow.Show();
        }
        else
        {
            if (monitorWindow.WindowState == WindowState.Minimized)
                monitorWindow.WindowState = WindowState.Normal;
            monitorWindow.Activate();
        }
    }

    private void OnChat(object sender, RoutedEventArgs args) => Open("http://127.0.0.1:8080");

    private void OnLogs(object sender, RoutedEventArgs args)
    {
        if (lastRunDirectory != null && Directory.Exists(lastRunDirectory))
            Open(lastRunDirectory);
    }

    private void Open(string location)
    {
        try
        {
            Process.Start(new ProcessStartInfo(location) { UseShellExecute = true });
        }
        catch (Exception error)
        {
            MessageBox.Show(this, error.Message, "InferenceLab", MessageBoxButton.OK, MessageBoxImage.Warning);
        }
    }

    private void SetState(State state, string detail)
    {
        var canChoose = state is State.Idle or State.Failed;
        SystemPicker.IsEnabled = canChoose;
        ModelPicker.IsEnabled = canChoose;
        ContextPicker.IsEnabled = canChoose;
        ThinkingPicker.IsEnabled = canChoose;
        StartButton.IsEnabled = canChoose;
        StopButton.IsEnabled = state is State.Starting or State.Ready;
        ChatButton.IsEnabled = false;
        LogButton.IsEnabled = lastRunDirectory != null;
        var (title, color) = state switch
        {
            State.Starting => ("Starting", Color.FromRgb(241, 183, 109)),
            State.Ready => ("Running", Color.FromRgb(113, 214, 167)),
            State.Stopping => ("Unloading", Color.FromRgb(241, 183, 109)),
            State.Failed => ("Engine error", Color.FromRgb(255, 150, 145)),
            _ => ("Idle", Color.FromRgb(124, 141, 165)),
        };
        StatusTitle.Text = title;
        StatusDot.Fill = new SolidColorBrush(color);
        StatusDetails.Text = detail;
    }
}

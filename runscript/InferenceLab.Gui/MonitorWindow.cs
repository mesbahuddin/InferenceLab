using System.Windows;
using System.Windows.Automation;
using System.Windows.Controls;
using System.Windows.Controls.Primitives;
using System.Windows.Data;
using System.Windows.Markup;
using System.Windows.Media;
using System.Windows.Shapes;
using System.Windows.Threading;
using static InferenceLab.MonitorWindow;

namespace InferenceLab;

// What the Monitor window shows: the running (or last) engine session and how it was started. The same facts are
// saved as run.json in the run folder (at start, when ready and when stopped) for the Runs view.
internal sealed class MonitorContext
{
    private readonly string runDirectory;
    private readonly string profileId, systemId;
    private DateTime? ready, stopped;

    internal MonitorContext(EngineSession session, string runDirectory, Profile profile, SystemProfile system, int context, string thinking)
    {
        Session = session;
        this.runDirectory = runDirectory;
        Model = profile.Title;
        Engine = profile.EngineFor(system);
        profileId = profile.Id;
        SystemName = system.Name;
        systemId = system.Id;
        Context = context;
        Thinking = thinking;
        Save();
    }

    internal EngineSession Session { get; }
    internal string Model { get; }
    internal string Engine { get; }
    internal string SystemName { get; }
    internal int Context { get; }
    internal string Thinking { get; }
    internal DateTime Started { get; } = DateTime.Now;
    internal DateTime? Ready { get => ready; set { ready = value; Save(); } }
    internal DateTime? Stopped { get => stopped; set { stopped = value; Save(); } }

    private void Save() => new RunInfo(Model, profileId, Engine, SystemName, systemId, Context, Thinking, Session.Requests != null,
        Started, ready, stopped).Save(runDirectory);
}

// The Monitor as its own window (the "Pop out" mode). It hosts the same MonitorView the main window docks at its side;
// the view is detached on close so the main window can take it back.
internal sealed class MonitorWindow : Window
{
    internal MonitorWindow(MonitorView view)
    {
        Title = "InferenceLab Monitor";
        Width = 940;
        Height = 900;
        MinWidth = 640;
        MinHeight = 560;
        Background = Page;
        Foreground = Text;
        FontFamily = new FontFamily("Segoe UI");
        FontSize = 14;
        UseLayoutRounding = true;
        Content = view;
        Closed += (_, _) => Content = null;
    }

    internal static readonly Brush Page = Frozen(0x10, 0x15, 0x1E);
    internal static readonly Brush Card = Frozen(0x19, 0x22, 0x31);
    internal static readonly Brush Edge = Frozen(0x2B, 0x3A, 0x4C);
    internal static readonly Brush Text = Frozen(0xEC, 0xF2, 0xFA);
    internal static readonly Brush Muted = Frozen(0xB8, 0xC6, 0xD6);
    internal static readonly Brush Label = Frozen(0x9E, 0xB9, 0xD4);
    internal static readonly Brush Accent = Frozen(0x80, 0xB8, 0xF0);
    internal static readonly Brush Thinking = Frozen(0xF1, 0xB7, 0x6D);
    internal static readonly Brush Good = Frozen(0x71, 0xD6, 0xA7);

    internal static TextBlock Caption(string text) => new() { Text = text, Foreground = Label, FontSize = 12 };

    internal static Border CardOf(UIElement child) => new()
    {
        Background = Card, BorderBrush = Edge, BorderThickness = new Thickness(1), CornerRadius = new CornerRadius(7),
        Padding = new Thickness(14, 11, 14, 12), Child = child,
    };

    internal static SolidColorBrush Frozen(byte r, byte g, byte b)
    {
        var brush = new SolidColorBrush(Color.FromRgb(r, g, b));
        brush.Freeze();
        return brush;
    }
}

// Live readings (hardware, engine, current request, this session, recent requests) and the Runs history. Shown docked
// beside the launcher's controls by default, or in a MonitorWindow after "Pop out". Narrower than 780 px it switches
// to a compact layout: fewer tile and stat columns and fewer request columns.
internal sealed class MonitorView : UserControl
{
    private const double CompactBelow = 780;
    private readonly Func<MonitorContext?> source;
    private readonly DispatcherTimer timer;
    private readonly TextBlock header = new() { FontSize = 18, FontWeight = FontWeights.SemiBold, TextWrapping = TextWrapping.Wrap };
    private readonly TextBlock subheader = new() { Foreground = Muted, FontSize = 12, Margin = new Thickness(0, 3, 0, 0), TextWrapping = TextWrapping.Wrap };
    private readonly Tile vram = new("VRAM"), load = new("GPU load"), power = new("Power"),
        temperature = new("GPU temperature"), ram = new("Engine RAM"), cpu = new("Engine CPU");
    private readonly TextBlock engineCaption = Caption("Engine");
    private readonly WrapPanel engineItems = new();
    private readonly TextBlock engineEmpty = new() { Foreground = Muted, FontSize = 12, Margin = new Thickness(0, 4, 0, 0), TextWrapping = TextWrapping.Wrap };
    private string engineLabels = "";
    private readonly List<(TextBlock Value, TextBlock Note)> engineBlocks = [];
    private readonly TextBlock phase = new() { FontSize = 15, FontWeight = FontWeights.SemiBold };
    private readonly TextBlock liveRate = new() { FontSize = 26, FontWeight = FontWeights.SemiBold, Foreground = Accent, HorizontalAlignment = HorizontalAlignment.Right };
    private readonly TextBlock liveDetail = new() { Foreground = Muted, FontSize = 12, TextWrapping = TextWrapping.Wrap, Margin = new Thickness(0, 4, 0, 0) };
    private readonly TextBlock lastDetail = new() { Foreground = MonitorWindow.Label, FontSize = 12, TextWrapping = TextWrapping.Wrap, Margin = new Thickness(0, 8, 0, 0) };
    private readonly TextBlock statRequests = Stat(), statAverage = Stat(), statBest = Stat(), statTokens = Stat(), statPrompt = Stat();
    private readonly ProgressBar contextBar = new() { Height = 6, Minimum = 0, Maximum = 1, Background = Edge, Foreground = Accent, BorderThickness = new Thickness(0) };
    private readonly TextBlock contextText = new() { Foreground = Muted, FontSize = 12, Margin = new Thickness(0, 4, 0, 0) };
    private readonly ListView history = new() { Background = Card, Foreground = Text, BorderBrush = Edge, FontSize = 12, MinHeight = 150 };
    private (int Count, int FirstId) shownHistory = (-1, -1);
    private readonly RunsView runsView;
    private readonly Button liveTab = new() { Content = "_Live" }, runsTab = new() { Content = "_Runs" };
    private UIElement liveView = null!;
    private readonly UniformGrid tiles = new() { Columns = 3, Margin = new Thickness(0, 14, 0, 0) };
    private readonly UniformGrid stats = new() { Columns = 5 };
    private readonly GridView grid = new();
    private readonly List<(GridViewColumn Column, bool Compact)> columns = [];
    private readonly Button dockButton = new();
    private bool? compact;
    private bool docked;

    // Raised by the header's "Pop out" (docked) or "Dock" (window) button.
    internal event Action? DockToggleRequested;

    internal MonitorView(Func<MonitorContext?> source, IReadOnlyList<SystemProfile> systems, Action openMonitor)
    {
        this.source = source;
        Background = MonitorWindow.Page;
        Foreground = Text;
        FontFamily = new FontFamily("Segoe UI");
        FontSize = 14;
        UseLayoutRounding = true;
        AutomationProperties.SetAutomationId(this, "MonitorView");
        AutomationProperties.SetName(this, "Monitor");

        foreach (var tile in new[] { vram, load, power, temperature, ram, cpu })
            tiles.Children.Add(tile.Root);

        var liveTop = new DockPanel();
        DockPanel.SetDock(liveRate, Dock.Right);
        liveTop.Children.Add(liveRate);
        liveTop.Children.Add(new StackPanel { Children = { Caption("Current request"), phase } });
        var live = CardOf(new StackPanel { Children = { liveTop, liveDetail, lastDetail } });
        AutomationProperties.SetName(live, "Current request");

        var engineCard = CardOf(new StackPanel { Children = { engineCaption, engineEmpty, engineItems } });
        AutomationProperties.SetName(engineCard, "Engine details");

        stats.Children.Add(StatBlock("Requests", statRequests));
        stats.Children.Add(StatBlock("Average decode", statAverage));
        stats.Children.Add(StatBlock("Best decode", statBest));
        stats.Children.Add(StatBlock("Tokens generated", statTokens));
        stats.Children.Add(StatBlock("Prompt tokens read", statPrompt));
        var session = CardOf(new StackPanel
        {
            Children = { Caption("This session"), stats, new TextBlock { Text = "Largest context used", Foreground = MonitorWindow.Label, FontSize = 12, Margin = new Thickness(0, 10, 0, 4) }, contextBar, contextText },
        });

        // The compact layout keeps the columns marked true: drafting and the total time are the least used.
        foreach (var (title, path, width, inCompact) in new[]
                 {
                     ("Time", "Time", 64, true), ("Prompt", "Prompt", 140, true), ("First token", "Ttft", 78, true), ("Prefill t/s", "Prefill", 76, true),
                     ("Thinking", "Thinking", 70, true), ("Answer", "Answer", 64, true), ("Decode t/s", "Decode", 76, true), ("Draft", "Draft", 52, false),
                     ("Total", "Total", 64, false), ("Finish", "Finish", 80, true),
                 })
            columns.Add((new GridViewColumn { Header = title, DisplayMemberBinding = new Binding(path), Width = width }, inCompact));
        history.View = grid;
        AutomationProperties.SetName(history, "Recent requests");

        var layout = new DockPanel();
        var top = new StackPanel
        {
            Children =
            {
                header, subheader, tiles,
                new Grid { Margin = new Thickness(0, 2, 0, 0), Children = { engineCard } },
                new Grid { Margin = new Thickness(0, 12, 0, 0), Children = { live } },
                new Grid { Margin = new Thickness(0, 12, 0, 0), Children = { session } },
                new TextBlock { Text = "Recent requests (newest first, last 50)", Foreground = MonitorWindow.Label, FontSize = 12, Margin = new Thickness(0, 14, 0, 6) },
            },
        };
        DockPanel.SetDock(top, Dock.Top);
        layout.Children.Add(top);
        layout.Children.Add(history);
        // The live view scrolls as a whole when the window is short; the wheel over the table scrolls the page.
        var liveScroll = new ScrollViewer { VerticalScrollBarVisibility = ScrollBarVisibility.Auto, Content = layout };
        history.PreviewMouseWheel += (_, e) =>
        {
            if (e.Handled)
                return;
            e.Handled = true;
            liveScroll.RaiseEvent(new System.Windows.Input.MouseWheelEventArgs(e.MouseDevice, e.Timestamp, e.Delta) { RoutedEvent = MouseWheelEvent });
        };
        liveView = liveScroll;
        layout.Margin = new Thickness(18, 10, 18, 18);

        Resources.MergedDictionaries.Add((ResourceDictionary)XamlReader.Parse(DarkStyles));
        runsView = new RunsView(systems) { Visibility = Visibility.Collapsed };
        AutomationProperties.SetAutomationId(liveTab, "LiveTab");
        AutomationProperties.SetAutomationId(runsTab, "RunsTab");
        liveTab.Click += (_, _) => ShowView(runs: false);
        runsTab.Click += async (_, _) => { ShowView(runs: true); await runsView.ReloadAsync(); };
        var overlay = new Button { Content = "_Overlay", Margin = new Thickness(0), ToolTip = "Small always-on-top tok/s and VRAM readout" };
        AutomationProperties.SetAutomationId(overlay, "OverlayButton");
        overlay.Click += (_, _) => OverlayWindow.Toggle(source, openMonitor);
        DockPanel.SetDock(overlay, Dock.Right);
        AutomationProperties.SetAutomationId(dockButton, "DockButton");
        dockButton.Click += (_, _) => DockToggleRequested?.Invoke();
        DockPanel.SetDock(dockButton, Dock.Right);
        Docked = true;
        var tabs = new DockPanel { Margin = new Thickness(18, 12, 18, 0), LastChildFill = false, Children = { overlay, dockButton, liveTab, runsTab } };
        var root = new DockPanel();
        DockPanel.SetDock(tabs, Dock.Top);
        root.Children.Add(tabs);
        root.Children.Add(new Grid { Children = { liveScroll, runsView } });
        Content = root;
        ShowView(runs: false);
        SizeChanged += (_, e) => ApplyLayout(e.NewSize.Width < CompactBelow);
        ApplyLayout(compactLayout: false);

        // Loaded and Unloaded also fire when the view moves between the main window and its own window.
        timer = new DispatcherTimer(TimeSpan.FromMilliseconds(500), DispatcherPriority.Background, (_, _) => Refresh(), Dispatcher);
        Loaded += (_, _) => { Refresh(); timer.Start(); };
        Unloaded += (_, _) => timer.Stop();
    }

    // Docked: the button pops the Monitor out into its own window; in a window it docks it back beside the launcher.
    internal bool Docked
    {
        get => docked;
        set
        {
            docked = value;
            dockButton.Content = value ? "Pop _out" : "_Dock";
            dockButton.ToolTip = value ? "Move the Monitor into its own window" : "Dock the Monitor beside the launcher";
        }
    }

    private void ApplyLayout(bool compactLayout)
    {
        if (compact == compactLayout)
            return;
        compact = compactLayout;
        tiles.Columns = compactLayout ? 2 : 3;
        stats.Columns = compactLayout ? 3 : 5;
        grid.Columns.Clear();
        foreach (var (column, inCompact) in columns)
            if (!compactLayout || inCompact)
                grid.Columns.Add(column);
        columns[1].Column.Width = compactLayout ? 110 : 140;
    }

    private void ShowView(bool runs)
    {
        liveView.Visibility = runs ? Visibility.Collapsed : Visibility.Visible;
        runsView.Visibility = runs ? Visibility.Visible : Visibility.Collapsed;
        foreach (var (tab, selected) in new[] { (liveTab, !runs), (runsTab, runs) })
        {
            tab.Background = selected ? SelectedTab : Card;
            tab.Foreground = selected ? MonitorWindow.Page : Text;
            tab.FontWeight = selected ? FontWeights.SemiBold : FontWeights.Normal;
        }
    }

    private static readonly Brush SelectedTab = Frozen(0xA7, 0xD6, 0xFF);

    // Dark look for buttons, table headers and rows (WPF's defaults are light).
    private const string DarkStyles = """
        <ResourceDictionary xmlns="http://schemas.microsoft.com/winfx/2006/xaml/presentation"
                            xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml">
          <Style TargetType="Button">
            <Setter Property="Foreground" Value="#ECF2FA"/>
            <Setter Property="Background" Value="#253244"/>
            <Setter Property="BorderBrush" Value="#3A4D63"/>
            <Setter Property="Padding" Value="12,5"/>
            <Setter Property="Margin" Value="0,0,8,0"/>
            <Setter Property="FontSize" Value="13"/>
            <Setter Property="Template">
              <Setter.Value>
                <ControlTemplate TargetType="Button">
                  <Border x:Name="Surface" Background="{TemplateBinding Background}" BorderBrush="{TemplateBinding BorderBrush}"
                          BorderThickness="1" CornerRadius="5" Padding="{TemplateBinding Padding}">
                    <ContentPresenter HorizontalAlignment="Center" VerticalAlignment="Center" RecognizesAccessKey="True"/>
                  </Border>
                  <ControlTemplate.Triggers>
                    <Trigger Property="IsMouseOver" Value="True"><Setter TargetName="Surface" Property="BorderBrush" Value="#80B8F0"/></Trigger>
                    <Trigger Property="IsKeyboardFocused" Value="True"><Setter TargetName="Surface" Property="BorderBrush" Value="#80B8F0"/></Trigger>
                    <Trigger Property="IsEnabled" Value="False"><Setter Property="Opacity" Value="0.45"/></Trigger>
                  </ControlTemplate.Triggers>
                </ControlTemplate>
              </Setter.Value>
            </Setter>
          </Style>
          <Style TargetType="GridViewColumnHeader">
            <Setter Property="Foreground" Value="#9EB9D4"/>
            <Setter Property="HorizontalContentAlignment" Value="Left"/>
            <Setter Property="Template">
              <Setter.Value>
                <ControlTemplate TargetType="GridViewColumnHeader">
                  <Grid>
                    <Border Background="#141C28" BorderBrush="#2B3A4C" BorderThickness="0,0,1,1" Padding="6,4">
                      <ContentPresenter HorizontalAlignment="{TemplateBinding HorizontalContentAlignment}"/>
                    </Border>
                    <Thumb x:Name="PART_HeaderGripper" HorizontalAlignment="Right" Width="8" Margin="0,0,-4,0" Cursor="SizeWE">
                      <Thumb.Template><ControlTemplate TargetType="Thumb"><Border Background="Transparent"/></ControlTemplate></Thumb.Template>
                    </Thumb>
                  </Grid>
                </ControlTemplate>
              </Setter.Value>
            </Setter>
          </Style>
          <Style TargetType="ListViewItem">
            <Setter Property="Foreground" Value="#ECF2FA"/>
            <Setter Property="Template">
              <Setter.Value>
                <ControlTemplate TargetType="ListViewItem">
                  <Border x:Name="Row" Background="Transparent" Padding="0,3">
                    <GridViewRowPresenter Columns="{TemplateBinding GridView.ColumnCollection}" Content="{TemplateBinding Content}"/>
                  </Border>
                  <ControlTemplate.Triggers>
                    <Trigger Property="IsMouseOver" Value="True"><Setter TargetName="Row" Property="Background" Value="#1F2C3D"/></Trigger>
                    <Trigger Property="IsSelected" Value="True"><Setter TargetName="Row" Property="Background" Value="#2A4A6B"/></Trigger>
                  </ControlTemplate.Triggers>
                </ControlTemplate>
              </Setter.Value>
            </Setter>
          </Style>
        </ResourceDictionary>
        """;

    private void Refresh()
    {
        var context = source();
        if (context == null)
        {
            header.Text = "No model loaded";
            subheader.Text = "Start a model in the launcher. Readings appear here while it runs.";
            return;
        }

        var end = context.Stopped ?? DateTime.Now;
        var state = context.Stopped != null ? $"stopped {context.Stopped:HH:mm:ss}" : context.Ready != null ? "running" : "loading";
        header.Text = context.Model;
        subheader.Text = $"{context.Engine} · {context.SystemName} · {context.Context / 1024}K context · thinking {context.Thinking} · " +
                         $"{state} · up {Duration(end - context.Started)}";

        var hardware = context.Session.Hardware.Snapshot();
        var latest = hardware.Latest;
        var samples = hardware.History;
        var total = latest?.VramTotalMib;
        vram.Show(latest?.VramUsedMib is { } used ? $"{used / 1024:0.0} / {total / 1024:0.0} GB" : "–",
            hardware.PeakVramMib is { } peak ? $"peak {peak / 1024:0.0} GB" : "", samples.Select(s => s.VramUsedMib), total ?? 0);
        load.Show(latest?.GpuLoad is { } l ? $"{l:0}%" : "–", latest?.ClockMhz is { } clock ? $"core clock {clock:N0} MHz" : "",
            samples.Select(s => s.GpuLoad), 100);
        power.Show(latest?.PowerWatts is { } w ? $"{w:0} W" : "–", samples.Count > 0 && samples.Max(s => s.PowerWatts) is { } top ? $"max {top:0} W in 2 min" : "",
            samples.Select(s => s.PowerWatts), 0);
        temperature.Show(latest?.TemperatureC is { } t ? $"{t:0} °C" : "–", "", samples.Select(s => s.TemperatureC), 100);
        ram.Show(latest?.EngineRamMib is { } r ? $"{r / 1024:0.0} GB" : "–", hardware.PeakRamMib is { } rp ? $"peak {rp / 1024:0.0} GB · all engine processes" : "",
            samples.Select(s => s.EngineRamMib), 0);
        cpu.Show(latest?.EngineCpu is { } c ? $"{c:0}%" : "–", $"of {Environment.ProcessorCount} logical cores", samples.Select(s => s.EngineCpu), 100);

        ShowEngine(context);

        if (context.Session.Requests is not { } requests)
        {
            phase.Text = "Request statistics are off";
            liveRate.Text = "";
            liveDetail.Text = "\"requestMonitor\": false in systems.json lets the engine own port 8080 directly. Set it to true to time requests.";
            lastDetail.Text = "";
            return;
        }

        var snapshot = requests.Snapshot();
        ShowLive(snapshot, context);
        var stats = snapshot.Stats;
        statRequests.Text = stats.Failed > 0 ? $"{stats.Requests} (+{stats.Failed} failed)" : $"{stats.Requests}";
        statAverage.Text = stats.AverageDecode is { } avg ? $"{avg:0.0} tok/s" : "–";
        statBest.Text = stats.BestDecode is { } best ? $"{best:0.0} tok/s" : "–";
        statTokens.Text = $"{stats.OutputTokens:N0}";
        statPrompt.Text = $"{stats.PromptTokens:N0}";
        var largest = Math.Max(stats.LargestContext, snapshot.Active.Select(a => (a.PromptTokens ?? 0) + a.OutputTokens).DefaultIfEmpty().Max());
        contextBar.Value = Math.Min(1, largest / (double)context.Context);
        contextBar.Foreground = contextBar.Value > 0.85 ? Thinking : Accent;
        contextText.Text = largest > 0
            ? $"{largest:N0} of {context.Context:N0} tokens ({100.0 * largest / context.Context:0}%) — prompt plus output of the biggest request"
            : "No requests yet";

        if (snapshot.Recent.Count != shownHistory.Count || (snapshot.Recent.Count > 0 && snapshot.Recent[0].Id != shownHistory.FirstId))
        {
            history.ItemsSource = snapshot.Recent;
            shownHistory = (snapshot.Recent.Count, snapshot.Recent.Count > 0 ? snapshot.Recent[0].Id : -1);
        }
    }

    private void ShowEngine(MonitorContext context)
    {
        var details = context.Session.EngineStats?.Latest;
        if (details == null || context.Stopped != null && details.Items.Count == 0)
        {
            engineCaption.Text = $"Engine · {context.Engine}";
            engineEmpty.Text = context.Session.EngineStats == null ? "This engine reports no statistics of its own."
                : context.Ready == null ? "Statistics appear once the engine is ready." : "Waiting for the engine's statistics…";
            engineEmpty.Visibility = Visibility.Visible;
            return;
        }
        engineEmpty.Visibility = Visibility.Collapsed;
        var age = DateTime.Now - details.Time;
        engineCaption.Text = $"Engine · {context.Engine} · from {details.Title}" +
                             (context.Stopped != null ? " · last reading before unload" : age > TimeSpan.FromSeconds(6) ? $" · {age.TotalSeconds:0} s old" : "");
        var labels = string.Join("|", details.Items.Select(i => i.Label));
        if (labels != engineLabels)
        {
            engineItems.Children.Clear();
            engineBlocks.Clear();
            foreach (var item in details.Items)
            {
                var value = new TextBlock { FontSize = 16, FontWeight = FontWeights.SemiBold, Margin = new Thickness(0, 2, 0, 0) };
                var note = new TextBlock { Foreground = Muted, FontSize = 11, TextTrimming = TextTrimming.CharacterEllipsis };
                var label = Caption(item.Label);
                label.TextTrimming = TextTrimming.CharacterEllipsis;
                engineItems.Children.Add(new StackPanel { Width = 155, Margin = new Thickness(0, 6, 12, 0), Children = { label, value, note } });
                engineBlocks.Add((value, note));
            }
            engineLabels = labels;
        }
        for (var i = 0; i < details.Items.Count; i++)
        {
            engineBlocks[i].Value.Text = details.Items[i].Value;
            engineBlocks[i].Note.Text = details.Items[i].Note;
            engineBlocks[i].Note.ToolTip = details.Items[i].Note.Length > 0 ? details.Items[i].Note : null;
        }
    }

    private void ShowLive(MonitorSnapshot snapshot, MonitorContext context)
    {
        var current = snapshot.Active.LastOrDefault();
        if (current == null)
        {
            phase.Text = context.Stopped != null ? "Stopped" : "Idle";
            phase.Foreground = Muted;
            liveRate.Text = "";
            liveDetail.Text = context.Stopped != null ? "The engine is unloaded." : "Waiting for a request on http://127.0.0.1:8080.";
        }
        else
        {
            phase.Text = current.Phase + (snapshot.Active.Count > 1 ? $"  (+{snapshot.Active.Count - 1} waiting)" : "");
            phase.Foreground = current.Phase == "Thinking" ? Thinking : current.Phase == "Answering" ? Good : Text;
            liveRate.Text = current.LiveTps > 0 ? $"{current.LiveTps:0.0} tok/s" : "";
            var parts = new List<string>();
            if (current.PromptTokens is { } prompt)
                parts.Add($"prompt {prompt:N0} tokens");
            if (current.TimeToFirstToken is { } ttft)
                parts.Add($"first token after {ttft:0.0} s");
            parts.Add($"thinking {current.ThinkingTokens:N0}");
            parts.Add($"answer {current.AnswerTokens:N0}");
            parts.Add($"{current.Seconds:0.0} s so far");
            if (!current.Stream)
                parts.Add("not streamed: totals arrive at the end");
            liveDetail.Text = string.Join(" · ", parts);
        }

        if (snapshot.Recent.FirstOrDefault() is { } last)
        {
            var parts = new List<string> { $"Last request: {last.OutputTokens:N0} tokens" };
            if (last.DecodeTps is { } decode)
                parts.Add($"{decode:0.0} tok/s decode");
            if (last.PrefillTps is { } prefill)
                parts.Add($"{prefill:N0} tok/s prompt reading");
            if (last.TimeToFirstToken is { } ttft)
                parts.Add($"first token {ttft:0.0} s");
            if (last.DraftAcceptance is { } draft)
                parts.Add($"draft accepted {draft:0}%");
            parts.Add($"{last.Seconds:0.0} s total");
            parts.Add(last.Finish == "length" ? "stopped at the output limit" : $"finish: {last.Finish}");
            lastDetail.Text = string.Join(" · ", parts);
            lastDetail.Foreground = last.Finish is "length" or "aborted" || last.Status >= 400 ? Thinking : MonitorWindow.Label;
        }
        else
            lastDetail.Text = "";
    }

    private static string Duration(TimeSpan span) =>
        span.TotalHours >= 1 ? $"{(int)span.TotalHours}h {span.Minutes:00}m" : $"{span.Minutes}m {span.Seconds:00}s";

    private static TextBlock Stat() => new() { FontSize = 16, FontWeight = FontWeights.SemiBold, Margin = new Thickness(0, 2, 0, 0) };

    private static StackPanel StatBlock(string caption, TextBlock value)
    {
        return new StackPanel { Margin = new Thickness(0, 6, 10, 0), Children = { Caption(caption), value } };
    }

    // One hardware reading: label, value, a note, and a two-minute sparkline.
    private sealed class Tile
    {
        private readonly TextBlock value = new() { FontSize = 20, FontWeight = FontWeights.SemiBold, Margin = new Thickness(0, 2, 0, 0) };
        private readonly TextBlock note = new() { Foreground = Muted, FontSize = 11, TextTrimming = TextTrimming.CharacterEllipsis };
        private readonly Canvas canvas = new() { Height = 34, Margin = new Thickness(0, 6, 0, 0), ClipToBounds = true };
        private readonly Polyline line = new() { Stroke = Accent, StrokeThickness = 1.5, StrokeLineJoin = PenLineJoin.Round };

        internal Tile(string label)
        {
            canvas.Children.Add(line);
            Root = CardOf(new StackPanel { Children = { Caption(label), value, note, canvas } });
            Root.Margin = new Thickness(0, 0, 10, 10);
        }

        internal Border Root { get; }

        // scale is the top of the chart; 0 scales to the highest reading shown.
        internal void Show(string text, string detail, IEnumerable<double?> readings, double scale)
        {
            value.Text = text;
            note.Text = detail;
            var values = readings.ToList();
            var top = scale > 0 ? scale : Math.Max(1, values.Max() ?? 1) * 1.1;
            var width = canvas.ActualWidth;
            var height = canvas.Height;
            var points = new PointCollection();
            var step = width / (HardwareMonitor.HistorySeconds - 1);
            var offset = HardwareMonitor.HistorySeconds - values.Count;
            for (var i = 0; i < values.Count; i++)
                if (values[i] is { } v)
                    points.Add(new Point((offset + i) * step, height - 1 - Math.Clamp(v / top, 0, 1) * (height - 2)));
            line.Points = points;
        }
    }
}

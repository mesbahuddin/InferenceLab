using System.IO;
using System.Text.Json;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Input;
using System.Windows.Media;
using System.Windows.Threading;

namespace InferenceLab;

// A small always-on-top readout of tok/s and VRAM. Drag it anywhere; right-click to open the Monitor or close it.
// Its position is remembered in %LOCALAPPDATA%\InferenceLab\overlay.json.
internal sealed class OverlayWindow : Window
{
    private static OverlayWindow? open;
    private static readonly string PositionFile =
        Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "InferenceLab", "overlay.json");

    private readonly Func<MonitorContext?> source;
    private readonly DispatcherTimer timer;
    private readonly TextBlock rate = new() { FontSize = 22, FontWeight = FontWeights.SemiBold, Foreground = MonitorWindow.Accent };
    private readonly TextBlock line = new() { FontSize = 11, Foreground = MonitorWindow.Muted, Margin = new Thickness(0, 1, 0, 0) };

    private OverlayWindow(Func<MonitorContext?> source, Action openMonitor)
    {
        this.source = source;
        Title = "InferenceLab Overlay";
        WindowStyle = WindowStyle.None;
        AllowsTransparency = true;
        Background = Brushes.Transparent;
        Topmost = true;
        ShowInTaskbar = false;
        ResizeMode = ResizeMode.NoResize;
        SizeToContent = SizeToContent.WidthAndHeight;
        ShowActivated = false;
        FontFamily = new FontFamily("Segoe UI");
        UseLayoutRounding = true;

        var surface = new SolidColorBrush(Color.FromArgb(0xE6, 0x10, 0x15, 0x1E));
        surface.Freeze();
        Content = new Border
        {
            Background = surface, BorderBrush = MonitorWindow.Edge, BorderThickness = new Thickness(1), CornerRadius = new CornerRadius(8),
            Padding = new Thickness(12, 6, 14, 8), MinWidth = 170, Cursor = Cursors.SizeAll,
            Child = new StackPanel { Children = { rate, line } },
        };

        var menu = new ContextMenu();
        var monitorItem = new MenuItem { Header = "Open Monitor" };
        monitorItem.Click += (_, _) => openMonitor();
        var closeItem = new MenuItem { Header = "Close overlay" };
        closeItem.Click += (_, _) => Close();
        menu.Items.Add(monitorItem);
        menu.Items.Add(closeItem);
        ContextMenu = menu;
        ToolTip = "Drag to move · right-click for options";

        MouseLeftButtonDown += (_, e) => { if (e.ButtonState == MouseButtonState.Pressed) DragMove(); };
        MouseDoubleClick += (_, _) => openMonitor();
        Place();
        timer = new DispatcherTimer(TimeSpan.FromMilliseconds(500), DispatcherPriority.Background, (_, _) => Refresh(), Dispatcher);
        Loaded += (_, _) => { Refresh(); timer.Start(); };
        Closed += (_, _) =>
        {
            timer.Stop();
            SavePosition();
            if (open == this)
                open = null;
        };
    }

    internal static bool IsOpen => open != null;

    internal static void Toggle(Func<MonitorContext?> source, Action openMonitor)
    {
        if (open != null)
        {
            open.Close();
            return;
        }
        open = new OverlayWindow(source, openMonitor);
        open.Show();
    }

    internal static void CloseIfOpen() => open?.Close();

    private void Refresh()
    {
        var context = source();
        if (context == null)
        {
            Show("No model", MonitorWindow.Muted, "start one in the launcher");
            return;
        }
        var latest = context.Session.Hardware.Snapshot().Latest;
        var vram = latest?.VramUsedMib is { } used ? $"VRAM {used / 1024:0.0} / {(latest.VramTotalMib ?? 0) / 1024:0} GB" : "VRAM –";
        if (context.Stopped != null)
        {
            Show("Unloaded", MonitorWindow.Muted, context.Model);
            return;
        }
        if (context.Ready == null)
        {
            Show("Loading…", MonitorWindow.Thinking, $"{vram} · {context.Model}");
            return;
        }
        if (context.Session.Requests is not { } requests)
        {
            Show(vram, MonitorWindow.Text, "request statistics are off");
            return;
        }
        var snapshot = requests.Snapshot();
        if (snapshot.Active.LastOrDefault() is { } current)
        {
            if (current.LiveTps > 0)
                Show($"{current.LiveTps:0} tok/s", current.Phase == "Thinking" ? MonitorWindow.Thinking : MonitorWindow.Good, $"{current.Phase} · {vram}");
            else
                Show(current.Phase.StartsWith("Reading", StringComparison.Ordinal) ? "Reading prompt" : current.Phase, MonitorWindow.Text,
                    current.Phase.StartsWith("Reading", StringComparison.Ordinal) && current.Phase.Length > 15 ? $"{current.Phase[15..].Trim()} · {vram}" : vram);
            return;
        }
        var last = snapshot.Recent.FirstOrDefault();
        Show(last?.DecodeTps is { } decode ? $"{decode:0} tok/s" : "Idle", MonitorWindow.Muted, last != null ? $"last request · {vram}" : vram);
    }

    private void Show(string big, Brush color, string small)
    {
        rate.Text = big;
        rate.Foreground = color;
        line.Text = small;
    }

    private void Place()
    {
        var area = SystemParameters.WorkArea;
        Left = area.Right - 230;
        Top = area.Top + 40;
        try
        {
            if (File.Exists(PositionFile) && JsonSerializer.Deserialize<double[]>(File.ReadAllText(PositionFile)) is [var left, var top] &&
                left >= SystemParameters.VirtualScreenLeft && left < SystemParameters.VirtualScreenLeft + SystemParameters.VirtualScreenWidth - 40 &&
                top >= SystemParameters.VirtualScreenTop && top < SystemParameters.VirtualScreenTop + SystemParameters.VirtualScreenHeight - 30)
            {
                Left = left;
                Top = top;
            }
        }
        catch (Exception) { } // Default position.
    }

    private void SavePosition()
    {
        try
        {
            Directory.CreateDirectory(Path.GetDirectoryName(PositionFile)!);
            File.WriteAllText(PositionFile, JsonSerializer.Serialize(new[] { Math.Round(Left), Math.Round(Top) }));
        }
        catch (Exception) { }
    }
}

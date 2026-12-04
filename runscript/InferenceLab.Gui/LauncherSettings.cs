using System.IO;
using System.Runtime.InteropServices;
using System.Text.Json;
using System.Windows;
using System.Windows.Interop;

namespace InferenceLab;

// Launcher preferences kept between sessions in %LOCALAPPDATA%\InferenceLab\settings.json (not systems.json, which is
// shared between PCs): whether the Monitor button docks the Monitor or opens it in its own window, and the docked width. The
// launcher always starts with the Monitor docked.
internal sealed class LauncherSettings
{
    private static readonly string FilePath = Path.Combine(
        Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "InferenceLab", "settings.json");
    private static readonly JsonSerializerOptions Options = new() { WriteIndented = true, PropertyNameCaseInsensitive = true };

    // "docked" (default) or "window".
    public string MonitorMode { get; set; } = "docked";
    // 804 px gives the Monitor its full layout (compact below 780); with the controls that makes a 1,400 px window.
    public double MonitorWidth { get; set; } = 804;

    internal bool MonitorDocked => !string.Equals(MonitorMode, "window", StringComparison.OrdinalIgnoreCase);

    internal static LauncherSettings Load()
    {
        try
        {
            if (File.Exists(FilePath))
                return JsonSerializer.Deserialize<LauncherSettings>(File.ReadAllText(FilePath), Options) ?? new();
        }
        catch (Exception) { } // A damaged file only loses the preferences.
        return new();
    }

    internal void Save()
    {
        try
        {
            Directory.CreateDirectory(Path.GetDirectoryName(FilePath)!);
            File.WriteAllText(FilePath, JsonSerializer.Serialize(this, Options));
        }
        catch (Exception) { }
    }
}

// The work area (screen minus taskbar) of the monitor a window is on, in WPF units, so growing the window for the docked
// Monitor can keep it on that screen.
internal static class ScreenArea
{
    internal static Rect WorkAreaOf(Window window)
    {
        var handle = new WindowInteropHelper(window).Handle;
        var monitor = MonitorFromWindow(handle, 2 /* MONITOR_DEFAULTTONEAREST */);
        var info = new MonitorInfo { Size = Marshal.SizeOf<MonitorInfo>() };
        if (monitor == IntPtr.Zero || !GetMonitorInfo(monitor, ref info) || PresentationSource.FromVisual(window) is not { CompositionTarget: { } target })
            return SystemParameters.WorkArea;
        var toWpf = target.TransformFromDevice;
        var topLeft = toWpf.Transform(new Point(info.Work.Left, info.Work.Top));
        var bottomRight = toWpf.Transform(new Point(info.Work.Right, info.Work.Bottom));
        return new Rect(topLeft, bottomRight);
    }

    [StructLayout(LayoutKind.Sequential)]
    private struct Bounds { public int Left, Top, Right, Bottom; }

    [StructLayout(LayoutKind.Sequential)]
    private struct MonitorInfo { public int Size; public Bounds Monitor; public Bounds Work; public uint Flags; }

    [DllImport("user32.dll")]
    private static extern IntPtr MonitorFromWindow(IntPtr window, uint flags);

    [DllImport("user32.dll")]
    private static extern bool GetMonitorInfo(IntPtr monitor, ref MonitorInfo info);
}

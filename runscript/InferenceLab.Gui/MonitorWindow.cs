using System.Windows;
using System.Windows.Automation;
using System.Windows.Controls;
using System.Windows.Controls.Primitives;
using System.Windows.Data;
using System.Windows.Media;
using System.Windows.Shapes;
using System.Windows.Threading;

namespace InferenceLab;

// What the Monitor window shows: the running (or last) engine session and how it was started.
internal sealed class MonitorContext(EngineSession session, string model, string engine, string system, int context, string thinking)
{
    internal EngineSession Session { get; } = session;
    internal string Model { get; } = model;
    internal string Engine { get; } = engine;
    internal string SystemName { get; } = system;
    internal int Context { get; } = context;
    internal string Thinking { get; } = thinking;
    internal DateTime Started { get; } = DateTime.Now;
    internal DateTime? Ready { get; set; }
    internal DateTime? Stopped { get; set; }
}

internal sealed class MonitorWindow : Window
{
    private static readonly Brush Page = Frozen(0x10, 0x15, 0x1E);
    private static readonly Brush Card = Frozen(0x19, 0x22, 0x31);
    private static readonly Brush Edge = Frozen(0x2B, 0x3A, 0x4C);
    private static readonly Brush Text = Frozen(0xEC, 0xF2, 0xFA);
    private static readonly Brush Muted = Frozen(0xB8, 0xC6, 0xD6);
    private static readonly Brush Label = Frozen(0x9E, 0xB9, 0xD4);
    private static readonly Brush Accent = Frozen(0x80, 0xB8, 0xF0);
    private static readonly Brush Thinking = Frozen(0xF1, 0xB7, 0x6D);
    private static readonly Brush Good = Frozen(0x71, 0xD6, 0xA7);

    private readonly Func<MonitorContext?> source;
    private readonly DispatcherTimer timer;
    private readonly TextBlock header = new() { FontSize = 18, FontWeight = FontWeights.SemiBold, TextWrapping = TextWrapping.Wrap };
    private readonly TextBlock subheader = new() { Foreground = Muted, FontSize = 12, Margin = new Thickness(0, 3, 0, 0), TextWrapping = TextWrapping.Wrap };
    private readonly Tile vram = new("VRAM"), load = new("GPU load"), power = new("Power"),
        temperature = new("GPU temperature"), ram = new("Engine RAM"), cpu = new("Engine CPU");
    private readonly TextBlock phase = new() { FontSize = 15, FontWeight = FontWeights.SemiBold };
    private readonly TextBlock liveRate = new() { FontSize = 26, FontWeight = FontWeights.SemiBold, Foreground = Accent, HorizontalAlignment = HorizontalAlignment.Right };
    private readonly TextBlock liveDetail = new() { Foreground = Muted, FontSize = 12, TextWrapping = TextWrapping.Wrap, Margin = new Thickness(0, 4, 0, 0) };
    private readonly TextBlock lastDetail = new() { Foreground = Label, FontSize = 12, TextWrapping = TextWrapping.Wrap, Margin = new Thickness(0, 8, 0, 0) };
    private readonly TextBlock statRequests = Stat(), statAverage = Stat(), statBest = Stat(), statTokens = Stat(), statPrompt = Stat();
    private readonly ProgressBar contextBar = new() { Height = 6, Minimum = 0, Maximum = 1, Background = Edge, Foreground = Accent, BorderThickness = new Thickness(0) };
    private readonly TextBlock contextText = new() { Foreground = Muted, FontSize = 12, Margin = new Thickness(0, 4, 0, 0) };
    private readonly ListView history = new() { Background = Card, Foreground = Text, BorderBrush = Edge, FontSize = 12, MinHeight = 150 };
    private (int Count, int FirstId) shownHistory = (-1, -1);

    internal MonitorWindow(Func<MonitorContext?> source)
    {
        this.source = source;
        Title = "InferenceLab Monitor";
        Width = 940;
        Height = 820;
        MinWidth = 640;
        MinHeight = 560;
        Background = Page;
        Foreground = Text;
        FontFamily = new FontFamily("Segoe UI");
        FontSize = 14;
        UseLayoutRounding = true;

        var tiles = new UniformGrid { Columns = 3, Margin = new Thickness(0, 14, 0, 0) };
        foreach (var tile in new[] { vram, load, power, temperature, ram, cpu })
            tiles.Children.Add(tile.Root);

        var liveTop = new DockPanel();
        DockPanel.SetDock(liveRate, Dock.Right);
        liveTop.Children.Add(liveRate);
        liveTop.Children.Add(new StackPanel { Children = { Caption("Current request"), phase } });
        var live = CardOf(new StackPanel { Children = { liveTop, liveDetail, lastDetail } });
        AutomationProperties.SetName(live, "Current request");

        var stats = new UniformGrid { Columns = 5 };
        stats.Children.Add(StatBlock("Requests", statRequests));
        stats.Children.Add(StatBlock("Average decode", statAverage));
        stats.Children.Add(StatBlock("Best decode", statBest));
        stats.Children.Add(StatBlock("Tokens generated", statTokens));
        stats.Children.Add(StatBlock("Prompt tokens read", statPrompt));
        var session = CardOf(new StackPanel
        {
            Children = { Caption("This session"), stats, new TextBlock { Text = "Largest context used", Foreground = Label, FontSize = 12, Margin = new Thickness(0, 10, 0, 4) }, contextBar, contextText },
        });

        var grid = new GridView();
        foreach (var (title, path, width) in new[]
                 {
                     ("Time", "Time", 64), ("Prompt", "Prompt", 140), ("First token", "Ttft", 78), ("Prefill t/s", "Prefill", 76),
                     ("Thinking", "Thinking", 70), ("Answer", "Answer", 64), ("Decode t/s", "Decode", 76), ("Draft", "Draft", 52),
                     ("Total", "Total", 64), ("Finish", "Finish", 80),
                 })
            grid.Columns.Add(new GridViewColumn { Header = title, DisplayMemberBinding = new Binding(path), Width = width });
        history.View = grid;
        AutomationProperties.SetName(history, "Recent requests");

        var layout = new DockPanel { Margin = new Thickness(18) };
        var top = new StackPanel
        {
            Children =
            {
                header, subheader, tiles,
                new Grid { Margin = new Thickness(0, 12, 0, 0), Children = { live } },
                new Grid { Margin = new Thickness(0, 12, 0, 0), Children = { session } },
                new TextBlock { Text = "Recent requests (newest first, last 50)", Foreground = Label, FontSize = 12, Margin = new Thickness(0, 14, 0, 6) },
            },
        };
        DockPanel.SetDock(top, Dock.Top);
        layout.Children.Add(top);
        layout.Children.Add(history);
        Content = layout;

        timer = new DispatcherTimer(TimeSpan.FromMilliseconds(500), DispatcherPriority.Background, (_, _) => Refresh(), Dispatcher);
        Loaded += (_, _) => { Refresh(); timer.Start(); };
        Closed += (_, _) => timer.Stop();
    }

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
            lastDetail.Foreground = last.Finish is "length" or "aborted" || last.Status >= 400 ? Thinking : Label;
        }
        else
            lastDetail.Text = "";
    }

    private static string Duration(TimeSpan span) =>
        span.TotalHours >= 1 ? $"{(int)span.TotalHours}h {span.Minutes:00}m" : $"{span.Minutes}m {span.Seconds:00}s";

    private static TextBlock Stat() => new() { FontSize = 16, FontWeight = FontWeights.SemiBold, Margin = new Thickness(0, 2, 0, 0) };

    private static TextBlock Caption(string text) => new() { Text = text, Foreground = Label, FontSize = 12 };

    private static StackPanel StatBlock(string caption, TextBlock value)
    {
        return new StackPanel { Margin = new Thickness(0, 6, 10, 0), Children = { Caption(caption), value } };
    }

    private static Border CardOf(UIElement child) => new()
    {
        Background = Card, BorderBrush = Edge, BorderThickness = new Thickness(1), CornerRadius = new CornerRadius(7),
        Padding = new Thickness(14, 11, 14, 12), Child = child,
    };

    private static SolidColorBrush Frozen(byte r, byte g, byte b)
    {
        var brush = new SolidColorBrush(Color.FromRgb(r, g, b));
        brush.Freeze();
        return brush;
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

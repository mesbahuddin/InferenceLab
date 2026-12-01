using System.Diagnostics;
using System.IO;
using System.Windows;
using System.Windows.Automation;
using System.Windows.Controls;
using System.Windows.Data;
using System.Windows.Documents;
using System.Windows.Media;
using Microsoft.Win32;

namespace InferenceLab;

// The Monitor's Runs view: every saved run folder in a table, the selected runs compared side by side, and CSV export.
internal sealed class RunsView : DockPanel
{
    private const int MaxCompared = 6;

    // One comparison row: how to show it, its number, and whether higher (+1) or lower (-1) is better (0: not ranked).
    private sealed record Metric(string Label, Func<RunSummary, string> Text, Func<RunSummary, double?>? Value = null, int Better = 0);

    private static readonly Metric[] Metrics =
    [
        new("Model", r => r.ModelName),
        new("Engine", r => r.EngineName.Length > 0 ? r.EngineName : "–"),
        new("System", r => r.SystemName),
        new("Context", r => r.ContextText),
        new("Thinking default", r => r.Thinking),
        new("Started", r => r.When),
        new("Length", r => r.Duration),
        new("Load time", r => r.LoadSeconds is { } s ? $"{s:0} s" : "–", r => r.LoadSeconds, -1),
        new("Requests", r => r.RequestsText),
        new("Tokens generated", r => $"{r.OutputTokens:N0} ({r.ThinkingTokens:N0} thinking)"),
        new("Prompt tokens read", r => r.PromptTokens > 0 ? $"{r.PromptTokens:N0} ({r.CachedTokens:N0} cached)" : "0"),
        new("Decode tok/s (median)", r => r.Decode, r => r.DecodeMedian, 1),
        new("Decode tok/s (best)", r => r.Best, r => r.DecodeBest, 1),
        new("Prompt reading tok/s (median)", r => r.Prefill, r => r.PrefillMedian, 1),
        new("First token (median)", r => r.Ttft, r => r.TtftMedian, -1),
        new("Draft acceptance (median)", r => r.Draft, r => r.DraftMedian, 1),
        new("Largest context used", r => r.LargestContext > 0 ? $"{r.LargestContext:N0}" : "–"),
        new("Stops at output limit", r => $"{r.LengthStops}"),
        new("Peak VRAM", r => r.Vram, r => r.PeakVramMib, -1),
        new("Peak engine RAM", r => r.Ram, r => r.PeakRamMib, -1),
        new("GPU power under load", r => r.Power, r => r.PowerUnderLoad, -1),
        new("Max GPU temperature", r => r.MaxTemperature is { } t ? $"{t:0} °C" : "–", r => r.MaxTemperature, -1),
    ];

    private readonly IReadOnlyList<SystemProfile> systems;
    private readonly ListView runs = new() { Background = MonitorWindow.Card, Foreground = MonitorWindow.Text, BorderBrush = MonitorWindow.Edge, FontSize = 12, SelectionMode = SelectionMode.Extended };
    private readonly CheckBox onlyWithRequests = new() { Content = "Only runs with requests", IsChecked = true, Foreground = MonitorWindow.Muted, VerticalAlignment = VerticalAlignment.Center, Margin = new Thickness(0, 0, 14, 0) };
    private readonly TextBlock status = new() { Foreground = MonitorWindow.Muted, FontSize = 12, TextWrapping = TextWrapping.Wrap, Margin = new Thickness(0, 8, 0, 0) };
    private readonly Grid compare = new();
    private readonly TextBlock compareHint = new() { Foreground = MonitorWindow.Muted, FontSize = 12, TextWrapping = TextWrapping.Wrap };
    private IReadOnlyList<RunSummary> all = [];
    private bool loading;

    internal RunsView(IReadOnlyList<SystemProfile> systems)
    {
        this.systems = systems;
        Margin = new Thickness(18, 10, 18, 18);

        var refresh = MakeButton("Refresh", "RunsRefresh", async () => await ReloadAsync());
        var folder = MakeButton("Open folder", "RunsOpenFolder", OpenFolder);
        var exportRuns = MakeButton("Export runs…", "RunsExport", () => Export(false));
        var exportRequests = MakeButton("Export requests…", "RunsExportRequests", () => Export(true));
        AutomationProperties.SetAutomationId(onlyWithRequests, "RunsOnlyWithRequests");
        onlyWithRequests.Click += (_, _) => Show();

        var toolbar = new WrapPanel { Children = { onlyWithRequests, refresh, folder, exportRuns, exportRequests } };
        var top = new StackPanel
        {
            Children =
            {
                new TextBlock { Text = "Saved runs", FontSize = 18, FontWeight = FontWeights.SemiBold },
                new TextBlock
                {
                    Text = "Every model start is saved in its run folder. Click a run, then Ctrl- or Shift-click others to compare them below. " +
                           "Medians skip requests under 32 generated tokens (decode) or 256 new prompt tokens (prompt reading).",
                    Foreground = MonitorWindow.Muted, FontSize = 12, TextWrapping = TextWrapping.Wrap, Margin = new Thickness(0, 3, 0, 10),
                },
                toolbar, status,
            },
        };
        SetDock(top, Dock.Top);
        Children.Add(top);

        var compareScroll = new ScrollViewer
        {
            HorizontalScrollBarVisibility = ScrollBarVisibility.Auto, VerticalScrollBarVisibility = ScrollBarVisibility.Auto,
            Content = new StackPanel { Children = { MonitorWindow.Caption("Compare"), compareHint, compare } },
        };
        var compareCard = MonitorWindow.CardOf(compareScroll);
        compareCard.Margin = new Thickness(0, 12, 0, 0);
        compareCard.MaxHeight = 380;
        AutomationProperties.SetName(compareCard, "Compare runs");
        SetDock(compareCard, Dock.Bottom);
        Children.Add(compareCard);

        var grid = new GridView();
        foreach (var (title, path, width) in new[]
                 {
                     ("Started", "When", 112), ("Model", "Model", 180), ("System", "System", 120), ("Context", "ContextText", 58),
                     ("Thinking", "Thinking", 66), ("Length", "Duration", 66), ("Requests", "RequestsText", 64), ("Decode", "Decode", 56),
                     ("Best", "Best", 50), ("Prefill", "Prefill", 56), ("First token", "Ttft", 72), ("Draft", "Draft", 48),
                     ("VRAM", "Vram", 62), ("RAM", "Ram", 62), ("Power", "Power", 54),
                 })
            grid.Columns.Add(new GridViewColumn { Header = title, DisplayMemberBinding = new Binding(path), Width = width });
        runs.View = grid;
        runs.Margin = new Thickness(0, 10, 0, 0);
        AutomationProperties.SetName(runs, "Saved runs");
        AutomationProperties.SetAutomationId(runs, "RunsList");
        runs.SelectionChanged += (_, _) => ShowComparison();
        runs.MouseDoubleClick += (_, _) => OpenFolder();
        Children.Add(runs);
        ShowComparison();
    }

    internal async Task ReloadAsync()
    {
        if (loading)
            return;
        loading = true;
        status.Text = "Reading run folders…";
        try
        {
            all = await Task.Run(() => RunHistory.LoadAll(systems));
            Show();
        }
        catch (Exception error)
        {
            status.Text = $"Could not read {RunHistory.Root}: {error.Message}";
        }
        finally
        {
            loading = false;
        }
    }

    private void Show()
    {
        var keep = runs.SelectedItems.Cast<RunSummary>().Select(r => r.Directory).ToList();
        var shown = onlyWithRequests.IsChecked == true ? all.Where(r => r.RequestList.Count > 0 || r.Running).ToList() : all.ToList();
        runs.ItemsSource = shown;
        foreach (var directory in keep)
            if (shown.FirstOrDefault(r => r.Directory == directory) is { } again)
                runs.SelectedItems.Add(again);
        var hidden = all.Count - shown.Count;
        status.Text = $"{shown.Count} run{(shown.Count == 1 ? "" : "s")} shown" + (hidden > 0 ? $", {hidden} without requests hidden" : "") +
                      $" · {RunHistory.Root}";
        ShowComparison();
    }

    private void ShowComparison()
    {
        compare.Children.Clear();
        compare.ColumnDefinitions.Clear();
        compare.RowDefinitions.Clear();
        var selected = runs.SelectedItems.Cast<RunSummary>().Take(MaxCompared).ToList();
        if (selected.Count == 0)
        {
            compareHint.Text = "Select one run to see its details, or several to compare them. The first one you select is the baseline for the % differences.";
            return;
        }
        compareHint.Text = runs.SelectedItems.Count > MaxCompared ? $"Showing the first {MaxCompared} selected runs." :
            selected.Count > 1 ? "Best value in each row is green; % is the difference from the first run you selected." : "";

        compare.Margin = new Thickness(0, 6, 0, 0);
        compare.ColumnDefinitions.Add(new ColumnDefinition { Width = GridLength.Auto });
        foreach (var _ in selected)
            compare.ColumnDefinitions.Add(new ColumnDefinition { Width = GridLength.Auto, MinWidth = 120 });

        for (var row = 0; row < Metrics.Length; row++)
        {
            var metric = Metrics[row];
            compare.RowDefinitions.Add(new RowDefinition { Height = GridLength.Auto });
            Place(new TextBlock { Text = metric.Label, Foreground = MonitorWindow.Label, Margin = new Thickness(0, 2, 18, 2) }, row, 0);

            var values = selected.Select(r => metric.Value?.Invoke(r)).ToList();
            var ranked = metric.Better != 0 && selected.Count > 1 && values.Count(v => v.HasValue) > 1 &&
                         values.Where(v => v.HasValue).Distinct().Count() > 1;
            var best = ranked ? (metric.Better > 0 ? values.Max() : values.Min()) : null;
            for (var col = 0; col < selected.Count; col++)
            {
                var cell = new TextBlock { Margin = new Thickness(0, 2, 18, 2), FontWeight = row == 0 ? FontWeights.SemiBold : FontWeights.Normal };
                cell.Inlines.Add(new Run(metric.Text(selected[col]))
                {
                    Foreground = best != null && values[col] == best ? MonitorWindow.Good : MonitorWindow.Text,
                });
                if (col > 0 && metric.Better != 0 && values[0] is > 0 && values[col] is { } v)
                {
                    var change = (v - values[0]!.Value) / values[0]!.Value * 100;
                    if (Math.Abs(change) >= 0.5)
                        cell.Inlines.Add(new Run($"  {(change > 0 ? "+" : "")}{change:0}%") { Foreground = MonitorWindow.Muted, FontSize = 11 });
                }
                Place(cell, row, col + 1);
            }
        }
    }

    private void Place(UIElement element, int row, int column)
    {
        Grid.SetRow(element, row);
        Grid.SetColumn(element, column);
        compare.Children.Add(element);
    }

    private List<RunSummary> Chosen() =>
        runs.SelectedItems.Count > 0 ? runs.SelectedItems.Cast<RunSummary>().ToList() : (runs.ItemsSource as IEnumerable<RunSummary>)?.ToList() ?? [];

    private void Export(bool requests)
    {
        var chosen = Chosen();
        if (chosen.Count == 0)
        {
            status.Text = "Nothing to export.";
            return;
        }
        var dialog = new SaveFileDialog
        {
            Title = requests ? "Export requests" : "Export runs",
            Filter = "CSV file (*.csv)|*.csv",
            FileName = $"inferencelab-{(requests ? "requests" : "runs")}-{DateTime.Now:yyyyMMdd-HHmm}.csv",
            InitialDirectory = Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments),
        };
        if (dialog.ShowDialog(Window.GetWindow(this)) != true)
            return;
        try
        {
            if (requests)
                RunHistory.ExportRequests(dialog.FileName, chosen);
            else
                RunHistory.ExportRuns(dialog.FileName, chosen);
            var what = requests ? $"{chosen.Sum(r => r.RequestList.Count)} requests from {chosen.Count} runs" : $"{chosen.Count} runs";
            status.Text = $"Saved {what} to {dialog.FileName}";
        }
        catch (Exception error)
        {
            status.Text = $"Export failed: {error.Message}";
        }
    }

    private void OpenFolder()
    {
        var target = runs.SelectedItems.Cast<RunSummary>().FirstOrDefault()?.Directory ?? RunHistory.Root;
        try
        {
            Process.Start(new ProcessStartInfo(target) { UseShellExecute = true });
        }
        catch (Exception error)
        {
            status.Text = error.Message;
        }
    }

    private static Button MakeButton(string text, string id, Action click)
    {
        var button = new Button { Content = text };
        AutomationProperties.SetAutomationId(button, id);
        button.Click += (_, _) => click();
        return button;
    }
}

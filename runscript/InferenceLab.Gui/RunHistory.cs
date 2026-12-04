using System.Globalization;
using System.IO;
using System.Text;
using System.Text.Json;
using System.Text.Json.Serialization;

namespace InferenceLab;

// How a run was started, saved as run.json in its run folder and rewritten when the model is ready and when it stops.
internal sealed record RunInfo(string Model, string ProfileId, string Engine, string System, string SystemId, int Context,
    string Thinking, bool RequestMonitor, DateTime Started, DateTime? Ready, DateTime? Stopped)
{
    internal const string FileName = "run.json";
    private static readonly JsonSerializerOptions Options = new() { PropertyNamingPolicy = JsonNamingPolicy.CamelCase, WriteIndented = true };

    internal void Save(string runDirectory)
    {
        try
        {
            var path = Path.Combine(runDirectory, FileName);
            File.WriteAllText(path + ".tmp", JsonSerializer.Serialize(this, Options));
            File.Move(path + ".tmp", path, true);
        }
        catch (IOException) { }
        catch (UnauthorizedAccessException) { }
    }

    internal static RunInfo? Read(string runDirectory)
    {
        try
        {
            var path = Path.Combine(runDirectory, FileName);
            return File.Exists(path) ? JsonSerializer.Deserialize<RunInfo>(File.ReadAllText(path), Options) : null;
        }
        catch (Exception) { return null; }
    }
}

// One request from requests.jsonl.
internal sealed record RunRequest(int Id, DateTime Started, string Path, bool Stream, int Status, double Seconds, int? PromptTokens,
    int? CachedTokens, double? Ttft, double? PrefillTps, int ThinkingTokens, int AnswerTokens, double? DecodeTps,
    double? DraftAcceptance, string? Finish)
{
    internal int OutputTokens => ThinkingTokens + AnswerTokens;
    internal bool Ok => Status is > 0 and < 400 && Finish != "aborted";
}

// A saved run read back from its folder: run.json, requests.jsonl and hardware.csv.
internal sealed class RunSummary
{
    // Requests shorter than this say little about decode speed, and prompts this short little about prompt reading.
    internal const int MinDecodeTokens = 32;
    internal const int MinPrefillTokens = 256;

    internal string Directory { get; init; } = "";
    internal string Folder => global::System.IO.Path.GetFileName(Directory);
    internal DateTime Started { get; init; }
    internal string ModelName { get; init; } = "";
    internal string ProfileId { get; init; } = "";
    internal string EngineName { get; init; } = "";
    internal string SystemName { get; init; } = "";
    internal int? Context { get; init; }
    internal string ThinkingLevel { get; init; } = "";
    internal double? LoadSeconds { get; init; }
    internal TimeSpan? Length { get; init; }
    internal bool Running { get; init; }
    internal IReadOnlyList<RunRequest> RequestList { get; init; } = [];

    internal int Requests => RequestList.Count(r => r.Ok);
    internal int Failed => RequestList.Count(r => !r.Ok);
    internal int LengthStops => RequestList.Count(r => r.Finish == "length");
    internal long PromptTokens => RequestList.Sum(r => (long)(r.PromptTokens ?? 0));
    internal long CachedTokens => RequestList.Sum(r => (long)(r.CachedTokens ?? 0));
    internal long ThinkingTokens => RequestList.Sum(r => (long)r.ThinkingTokens);
    internal long AnswerTokens => RequestList.Sum(r => (long)r.AnswerTokens);
    internal long OutputTokens => ThinkingTokens + AnswerTokens;
    internal double? DecodeMedian => Median(RequestList.Where(r => r.Ok && r.OutputTokens >= MinDecodeTokens).Select(r => r.DecodeTps));
    internal double? DecodeBest => RequestList.Where(r => r.Ok && r.OutputTokens >= MinDecodeTokens).Max(r => r.DecodeTps);
    internal double? PrefillMedian => Median(RequestList.Where(r => r.Ok && (r.PromptTokens ?? 0) - (r.CachedTokens ?? 0) >= MinPrefillTokens)
        .Select(r => r.PrefillTps));
    internal double? TtftMedian => Median(RequestList.Where(r => r.Ok).Select(r => r.Ttft));
    internal double? DraftMedian => Median(RequestList.Where(r => r.Ok && r.OutputTokens >= MinDecodeTokens).Select(r => r.DraftAcceptance));
    internal int LargestContext => RequestList.Select(r => (r.PromptTokens ?? 0) + r.OutputTokens).DefaultIfEmpty().Max();
    internal double? PeakVramMib { get; init; }
    internal double? PeakRamMib { get; init; }
    internal double? PowerUnderLoad { get; init; }
    internal double? MaxTemperature { get; init; }

    // Text for the runs table.
    public string When => Started.ToString("yyyy-MM-dd HH:mm");
    public string Model => ModelName;
    public string System => SystemName;
    public string ContextText => Context is { } c ? $"{c / 1024}K" : "–";
    public string Thinking => ThinkingLevel.Length > 0 ? ThinkingLevel : "–";
    public string Duration => Running ? "running" : Length is { } l ? FormatSpan(l) : "–";
    public string RequestsText => Failed > 0 ? $"{Requests} (+{Failed})" : $"{Requests}";
    public string Decode => DecodeMedian is { } d ? $"{d:0.0}" : "–";
    public string Best => DecodeBest is { } d ? $"{d:0.0}" : "–";
    public string Prefill => PrefillMedian is { } p ? $"{p:N0}" : "–";
    public string Ttft => TtftMedian is { } t ? $"{t:0.00} s" : "–";
    public string Draft => DraftMedian is { } d ? $"{d:0}%" : "–";
    public string Vram => PeakVramMib is { } v ? $"{v / 1024:0.0} GB" : "–";
    public string Ram => PeakRamMib is { } r ? $"{r / 1024:0.0} GB" : "–";
    public string Power => PowerUnderLoad is { } w ? $"{w:0} W" : "–";

    internal static string FormatSpan(TimeSpan span) =>
        span.TotalHours >= 1 ? $"{(int)span.TotalHours}h {span.Minutes:00}m" : $"{span.Minutes}m {span.Seconds:00}s";

    internal static double? Median(IEnumerable<double?> values)
    {
        var list = values.Where(v => v.HasValue).Select(v => v!.Value).OrderBy(v => v).ToList();
        if (list.Count == 0)
            return null;
        return list.Count % 2 == 1 ? list[list.Count / 2] : (list[list.Count / 2 - 1] + list[list.Count / 2]) / 2;
    }
}

internal static class RunHistory
{
    private static readonly Dictionary<string, (DateTime Stamp, RunSummary Summary)> Cache = new(StringComparer.OrdinalIgnoreCase);

    internal static string Root => Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "InferenceLab", "Runs");

    // Every run folder, newest first. Folders whose files have not changed are not read again.
    internal static IReadOnlyList<RunSummary> LoadAll(IReadOnlyList<SystemProfile> systems)
    {
        if (!global::System.IO.Directory.Exists(Root))
            return [];
        var result = new List<RunSummary>();
        lock (Cache)
        {
            var seen = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            foreach (var directory in global::System.IO.Directory.GetDirectories(Root).OrderByDescending(d => Path.GetFileName(d), StringComparer.Ordinal))
            {
                seen.Add(directory);
                var stamp = Stamp(directory);
                if (!Cache.TryGetValue(directory, out var cached) || cached.Stamp != stamp)
                {
                    try
                    {
                        cached = (stamp, Load(directory, systems));
                    }
                    catch (Exception)
                    {
                        continue; // A folder that cannot be read is left out.
                    }
                    Cache[directory] = cached;
                }
                result.Add(cached.Summary);
            }
            foreach (var gone in Cache.Keys.Where(k => !seen.Contains(k)).ToList())
                Cache.Remove(gone);
        }
        return result;
    }

    private static DateTime Stamp(string directory) =>
        new[] { RunInfo.FileName, "requests.jsonl", "hardware.csv", "server.log" }
            .Select(f => Path.Combine(directory, f)).Where(File.Exists).Select(File.GetLastWriteTimeUtc).DefaultIfEmpty().Max();

    internal static RunSummary Load(string directory, IReadOnlyList<SystemProfile> systems)
    {
        var info = RunInfo.Read(directory);
        var folder = Path.GetFileName(directory);
        var started = info?.Started ?? (DateTime.TryParseExact(folder.Length >= 19 ? folder[..19] : "", "yyyyMMdd-HHmmss-fff",
            CultureInfo.InvariantCulture, DateTimeStyles.None, out var parsed) ? parsed : global::System.IO.Directory.GetCreationTime(directory));

        // Runs saved before run.json existed: the folder name ends with "<system id>-<profile id>".
        var rest = folder.Length > 20 ? folder[20..] : "";
        var profile = info != null ? Profile.All.FirstOrDefault(p => p.Id == info.ProfileId)
            : Profile.All.FirstOrDefault(p => rest.EndsWith("-" + p.Id, StringComparison.OrdinalIgnoreCase));
        var systemId = info?.SystemId ?? (profile != null && rest.Length > profile.Id.Length ? rest[..^(profile.Id.Length + 1)] : rest);

        var requests = ReadRequests(Path.Combine(directory, "requests.jsonl"));
        var hardware = ReadHardware(Path.Combine(directory, "hardware.csv"));

        var csvPath = Path.Combine(directory, "hardware.csv");
        var lastWrite = File.Exists(csvPath) ? File.GetLastWriteTime(csvPath) : (DateTime?)null;
        var running = info is { Stopped: null } && lastWrite is { } w && DateTime.Now - w < TimeSpan.FromSeconds(15);
        DateTime? end = info?.Stopped ?? (running ? DateTime.Now : hardware.LastTime ?? requests.Select(r => r.Started.AddSeconds(r.Seconds)).DefaultIfEmpty().Max());
        if (end == default(DateTime))
            end = null;

        return new RunSummary
        {
            Directory = directory,
            Started = started,
            ModelName = info?.Model ?? profile?.Title ?? rest,
            ProfileId = info?.ProfileId ?? profile?.Id ?? "",
            EngineName = info?.Engine ?? profile?.Engine ?? "",
            SystemName = systems.FirstOrDefault(s => s.Id == SystemProfile.CurrentId(systemId))?.Name ?? SystemProfile.WithoutPlace(info?.System ?? systemId),
            Context = info?.Context,
            ThinkingLevel = info?.Thinking ?? "",
            LoadSeconds = info?.Ready is { } ready ? (ready - info.Started).TotalSeconds : null,
            Length = end is { } e && e > started ? e - started : null,
            Running = running,
            RequestList = requests,
            PeakVramMib = hardware.PeakVram,
            PeakRamMib = hardware.PeakRam,
            PowerUnderLoad = hardware.PowerUnderLoad,
            MaxTemperature = hardware.MaxTemperature,
        };
    }

    private static IEnumerable<string> ReadLines(string path)
    {
        if (!File.Exists(path))
            yield break;
        using var reader = new StreamReader(new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete));
        while (reader.ReadLine() is { } line)
            yield return line;
    }

    private static List<RunRequest> ReadRequests(string path)
    {
        var list = new List<RunRequest>();
        foreach (var line in ReadLines(path))
        {
            if (string.IsNullOrWhiteSpace(line))
                continue;
            try
            {
                using var doc = JsonDocument.Parse(line);
                var r = doc.RootElement;
                list.Add(new RunRequest(Int(r, "id") ?? list.Count + 1,
                    r.TryGetProperty("started", out var s) && s.ValueKind == JsonValueKind.String && DateTimeOffset.TryParse(s.GetString(),
                        CultureInfo.InvariantCulture, DateTimeStyles.None, out var started) ? started.LocalDateTime : default,
                    Str(r, "path") ?? "", r.TryGetProperty("stream", out var st) && st.ValueKind == JsonValueKind.True, Int(r, "status") ?? 0,
                    Num(r, "seconds") ?? 0, Int(r, "promptTokens"), Int(r, "cachedTokens"), Num(r, "ttft"), Num(r, "prefillTps"),
                    Int(r, "thinkingTokens") ?? 0, Int(r, "answerTokens") ?? 0, Num(r, "decodeTps"), Num(r, "draftAcceptance"), Str(r, "finish")));
            }
            catch (JsonException) { } // A line cut short while the run was writing it.
        }
        return list;
    }

    private static string? Str(JsonElement e, string name) =>
        e.TryGetProperty(name, out var v) && v.ValueKind == JsonValueKind.String ? v.GetString() : null;

    private static double? Num(JsonElement e, string name) =>
        e.TryGetProperty(name, out var v) && v.ValueKind == JsonValueKind.Number ? v.GetDouble() : null;

    private static int? Int(JsonElement e, string name) => Num(e, name) is { } d ? (int)d : null;

    private sealed record HardwareTotals(double? PeakVram, double? PeakRam, double? PowerUnderLoad, double? MaxTemperature, DateTime? LastTime);

    private static HardwareTotals ReadHardware(string path)
    {
        double? peakVram = null, peakRam = null, maxTemp = null;
        double loadedPower = 0;
        var loadedCount = 0;
        DateTime? last = null;
        foreach (var line in ReadLines(path).Skip(1))
        {
            var parts = line.Split(',');
            if (parts.Length < 9)
                continue;
            double? V(int i) => double.TryParse(parts[i], NumberStyles.Float, CultureInfo.InvariantCulture, out var v) ? v : null;
            if (DateTime.TryParse(parts[0], CultureInfo.InvariantCulture, DateTimeStyles.None, out var time))
                last = time;
            if (V(1) is { } vram) peakVram = Math.Max(peakVram ?? 0, vram);
            if (V(7) is { } ram) peakRam = Math.Max(peakRam ?? 0, ram);
            if (V(5) is { } temp) maxTemp = Math.Max(maxTemp ?? 0, temp);
            // "Under load": the GPU is busy generating or reading a prompt, not idling between requests.
            if (V(3) is >= 50 && V(4) is { } watts)
            {
                loadedPower += watts;
                loadedCount++;
            }
        }
        return new HardwareTotals(peakVram, peakRam, loadedCount > 0 ? loadedPower / loadedCount : null, maxTemp, last);
    }

    // ---- CSV export ----

    internal static void ExportRuns(string path, IEnumerable<RunSummary> runs)
    {
        var csv = new StringBuilder();
        csv.AppendLine("run_folder,started,model,profile,engine,system,context,thinking,load_s,duration_min,requests,failed,length_stops," +
                       "prompt_tokens,cached_tokens,thinking_tokens,answer_tokens,decode_median_tps,decode_best_tps,prefill_median_tps," +
                       "ttft_median_s,draft_median_pct,largest_context,peak_vram_gb,peak_engine_ram_gb,power_under_load_w,max_gpu_temp_c");
        foreach (var r in runs)
            csv.AppendLine(Row(r.Folder, r.Started.ToString("yyyy-MM-dd HH:mm:ss", CultureInfo.InvariantCulture), r.ModelName, r.ProfileId,
                r.EngineName, r.SystemName, r.Context, r.ThinkingLevel, Round(r.LoadSeconds, 1), Round(r.Length?.TotalMinutes, 1), r.Requests,
                r.Failed, r.LengthStops, r.PromptTokens, r.CachedTokens, r.ThinkingTokens, r.AnswerTokens, Round(r.DecodeMedian, 2),
                Round(r.DecodeBest, 2), Round(r.PrefillMedian, 1), Round(r.TtftMedian, 3), Round(r.DraftMedian, 1), r.LargestContext,
                Round(r.PeakVramMib / 1024, 2), Round(r.PeakRamMib / 1024, 2), Round(r.PowerUnderLoad, 0), r.MaxTemperature));
        File.WriteAllText(path, csv.ToString(), new UTF8Encoding(true));
    }

    internal static void ExportRequests(string path, IEnumerable<RunSummary> runs)
    {
        var csv = new StringBuilder();
        csv.AppendLine("run_folder,model,system,context,thinking,request,started,path,stream,status,seconds,prompt_tokens,cached_tokens," +
                       "ttft_s,prefill_tps,thinking_tokens,answer_tokens,decode_tps,draft_acceptance_pct,finish");
        foreach (var run in runs)
            foreach (var q in run.RequestList)
                csv.AppendLine(Row(run.Folder, run.ModelName, run.SystemName, run.Context, run.ThinkingLevel, q.Id,
                    q.Started.ToString("yyyy-MM-dd HH:mm:ss", CultureInfo.InvariantCulture), q.Path, q.Stream, q.Status, q.Seconds,
                    q.PromptTokens, q.CachedTokens, q.Ttft, q.PrefillTps, q.ThinkingTokens, q.AnswerTokens, q.DecodeTps, q.DraftAcceptance, q.Finish));
        File.WriteAllText(path, csv.ToString(), new UTF8Encoding(true));
    }

    private static double? Round(double? value, int digits) => value is { } v ? Math.Round(v, digits) : null;

    private static string Row(params object?[] values) => string.Join(',', values.Select(Cell));

    private static string Cell(object? value)
    {
        var text = value switch
        {
            null => "",
            bool b => b ? "true" : "false",
            IFormattable f => f.ToString(null, CultureInfo.InvariantCulture),
            _ => value.ToString() ?? "",
        };
        return text.IndexOfAny([',', '"', '\n', '\r']) >= 0 ? "\"" + text.Replace("\"", "\"\"") + "\"" : text;
    }
}

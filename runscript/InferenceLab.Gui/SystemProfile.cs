using System.Diagnostics;
using System.IO;
using System.Text.Json;

namespace InferenceLab;

internal sealed record GpuInfo(string Name, int? VramMib)
{
    internal string DisplayLabel => VramMib is > 0
        ? $"{Name.Replace("NVIDIA GeForce ", "", StringComparison.OrdinalIgnoreCase)} · {Math.Round(VramMib.Value / 1024.0)} GB"
        : Name;

    internal static GpuInfo? Detect()
    {
        try
        {
            using var process = new Process
            {
                StartInfo = new ProcessStartInfo("nvidia-smi", "--query-gpu=name,memory.total --format=csv,noheader,nounits")
                {
                    UseShellExecute = false,
                    RedirectStandardOutput = true,
                    RedirectStandardError = true,
                    CreateNoWindow = true,
                },
            };
            if (!process.Start())
                return null;
            var output = process.StandardOutput.ReadToEnd();
            if (!process.WaitForExit(2000))
            {
                try { process.Kill(); } catch { }
                return null;
            }
            if (process.ExitCode != 0 || string.IsNullOrWhiteSpace(output))
                return null;

            var firstLine = output.Split(['\r', '\n'], StringSplitOptions.RemoveEmptyEntries).FirstOrDefault();
            if (string.IsNullOrWhiteSpace(firstLine))
                return null;

            var parts = firstLine.Split(',', 2);
            var name = parts[0].Trim();
            if (string.IsNullOrWhiteSpace(name))
                return null;

            int? vram = parts.Length > 1 && int.TryParse(parts[1].Trim(), out var mib) ? mib : null;
            return new GpuInfo(name, vram);
        }
        catch
        {
            return null;
        }
    }
}

internal sealed record InklingQ4Tuning
{
    public int FitTarget { get; init; } = 768;
    public string KvType64k { get; init; } = "q4_0";
    public string KvType128k { get; init; } = "q4_0";
    public int BatchSize { get; init; } = 512;
    public int UbatchSize { get; init; } = 128;
    // DSpark draft tokens per step (models\inkling-mainline\dspark-Inkling-2-Mini-Q8_0.gguf); 0 is plain decoding.
    // On the 4070 Ti SUPER, 3 gave code +51% and prose -17% (benchmarks\inkling-q4-speed-2026-12-01).
    public int DsparkDraft { get; init; }
    public string[] ExtraArgs { get; init; } = [];
}

internal sealed record InklingQ3Tuning
{
    public string KvDtype { get; init; } = "mxfp8";
    public string ExpertResidency { get; init; } = "host";
    public int PrefillChunk { get; init; } = 512;
    public int HostCacheMib { get; init; } = 512;
    public string Spec { get; init; } = "dspark";
    public string[] ExtraArgs { get; init; } = [];
}

internal sealed record QwenGyroTuning
{
    public int? PoolWorkers { get; init; }
    public string Kv { get; init; } = "k8v4";
    public int KvResident { get; init; } = 32768;
    public int Spec { get; init; } = 6;
    public string DraftConf { get; init; } = "0.70";
    public string[] ExtraArgs { get; init; } = [];
}

internal sealed record Bonsai25Tuning
{
    public int FitTarget { get; init; } = 768;
    public string KvType64k { get; init; } = "q8_0";
    public string KvType128k { get; init; } = "q4_0";
    // File names under models\bonsai-2.5. The 12 GB card uses the smaller PTQ1_0 weights and Q8_0 projector;
    // the 16 GB card uses the largest Q2_0 weights and the BF16 projector.
    public string Model { get; init; } = "Ternary-Bonsai-2.5-27B-PTQ1_0-mtp.gguf";
    public string Mmproj { get; init; } = "Ternary-Bonsai-2.5-27B-mmproj-Q8_0.gguf";
    public string[] ExtraArgs { get; init; } = [];
}

internal sealed record SystemProfile
{
    public string Id { get; init; } = "default";
    public string Name { get; init; } = "Default System";
    public string[] GpuMatch { get; init; } = [];
    public string Description { get; init; } = "";
    public InklingQ4Tuning InklingQ4 { get; init; } = new();
    public InklingQ3Tuning InklingQ3 { get; init; } = new();
    public QwenGyroTuning QwenGyro { get; init; } = new();
    public Bonsai25Tuning Bonsai25 { get; init; } = new();

    private sealed class SystemsConfigFile
    {
        public List<SystemProfile>? Systems { get; init; }
        public bool? RequestMonitor { get; init; }
    }

    // "requestMonitor": false in systems.json lets engines own port 8080 directly (no per-request statistics).
    internal static bool RequestMonitorEnabled { get; private set; } = true;

    private static readonly JsonSerializerOptions JsonOptions = new()
    {
        PropertyNameCaseInsensitive = true,
        ReadCommentHandling = JsonCommentHandling.Skip,
        AllowTrailingCommas = true,
    };

    internal static IReadOnlyList<SystemProfile> BuiltInDefaults { get; } =
    [
        new()
        {
            Id = "home-rtx3060",
            Name = "Home · RTX 3060 (12 GB)",
            GpuMatch = ["RTX 3060"],
            Description = "12 GB VRAM · 6-core Ryzen 5 3600 · 32 GB DDR4",
            InklingQ4 = new(),
            InklingQ3 = new(),
            QwenGyro = new() { PoolWorkers = null },
            Bonsai25 = new() { KvType64k = "q8_0", KvType128k = "q4_0" },
        },
        new()
        {
            Id = "office-rtx4070tis",
            Name = "Office · RTX 4070 Ti SUPER (16 GB)",
            GpuMatch = ["4070 Ti SUPER", "4070 Ti"],
            Description = "16 GB VRAM · i9-14900KF · 32 GB DDR5",
            InklingQ4 = new() { DsparkDraft = 3 },
            InklingQ3 = new(),
            QwenGyro = new() { PoolWorkers = 15 },
            Bonsai25 = new()
            {
                KvType64k = "q8_0", KvType128k = "q8_0",
                Model = "Ternary-Bonsai-2.5-27B-Q2_0-mtp.gguf", Mmproj = "Ternary-Bonsai-2.5-27B-mmproj-BF16.gguf",
            },
        },
    ];

    internal static (IReadOnlyList<SystemProfile> Systems, string? Warning) Load(string labDirectory)
    {
        var path = Path.Combine(labDirectory, "systems.json");
        if (!File.Exists(path))
            return (BuiltInDefaults, null);

        try
        {
            var json = File.ReadAllText(path);
            var parsed = JsonSerializer.Deserialize<SystemsConfigFile>(json, JsonOptions);
            RequestMonitorEnabled = parsed?.RequestMonitor ?? true;
            if (parsed?.Systems is { Count: > 0 } loaded)
                return (loaded, null);
            return (BuiltInDefaults, "systems.json had no entries; using built-in system profiles.");
        }
        catch (Exception ex)
        {
            return (BuiltInDefaults, $"Could not parse systems.json ({ex.Message}); using built-in system profiles.");
        }
    }

    internal static SystemProfile? MatchGpu(IReadOnlyList<SystemProfile> systems, GpuInfo? gpu)
    {
        if (gpu == null)
            return null;

        SystemProfile? best = null;
        var bestLength = -1;
        foreach (var system in systems)
        {
            foreach (var token in system.GpuMatch)
            {
                if (string.IsNullOrWhiteSpace(token))
                    continue;
                if (gpu.Name.Contains(token, StringComparison.OrdinalIgnoreCase) && token.Length > bestLength)
                {
                    best = system;
                    bestLength = token.Length;
                }
            }
        }
        return best;
    }
}

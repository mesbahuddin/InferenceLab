using System.IO;
using System.Text.Json;

namespace InferenceLab;

internal enum ThinkingLevel { Default, Off, Low, Medium, High, Max }

internal sealed record Profile(string Id, string Title, string Engine, string Description, string ModelId)
{
    internal bool HasBrowserChat => Id is "inkling-q4" or "caveling-q4" or "qwen4-35b" or "qwen-gyro" or "bonsai-2.5";
    internal bool SupportsThinkingOff => Id is "qwen4-35b" or "qwen-gyro" or "bonsai-2.5";
    // Max is the long-reasoning budget for hard coding. It exists only for Inkling and Caveling, whose other levels cap
    // thinking at 64-2048 tokens; Qwen and Bonsai already reach 8K+ at High.
    internal bool SupportsThinkingMax => Id is "inkling-q4" or "caveling-q4";
    internal const int InklingMaxThinkingBudget = 24576;
    // 256K only for Qwen4: only 10 of its 40 layers keep a KV cache, and it found all eight facts at ~240K tokens with
    // f16 and q8_0 KV (benchmarks\qwen4-longctx-2026-12-04). The other models' KV would not fit.
    internal bool Supports256k => Id == "qwen4-35b";
    // Injected when thinking hits its budget (launcher or per-request), so the model writes its answer or tool call
    // instead of ending the turn empty. Without it, Inkling stopped silently after 8K tokens of drafting in its thinking.
    private const string BudgetMessage = "I have finished planning. Now I will write the complete response and tool calls.";

    internal static IReadOnlyList<Profile> All { get; } =
    [
        new("inkling-q4", "Inkling 2 Mini · Q4", "Unsloth CUDA", "Balanced for prose and code", "Inkling-2-Mini-UD-Q4_K_XL"),
        // Caveling is Inkling 2 Mini with only its attention layers retrained to think less (about 40% fewer output
        // tokens at the same accuracy, per caveman-so). It replaced the NInfer Q3 profile on 2026-12-01.
        new("caveling-q4", "Caveling 2 Mini · Q4", "Unsloth CUDA", "Inkling that thinks less: faster finished answers", "Caveling-2-Mini-Q4_K_M"),
        // Qwen4-35B-A3B (3B active, n-gram "engram" table read from the SSD on demand). Added 2026-12-04; the fastest
        // setup measured was Unsloth's llama.cpp with the automatic MoE expert cache (benchmarks\qwen4-2026-12-04).
        new("qwen4-35b", "Qwen4 35B-A3B · IQ4_XS", "Unsloth CUDA + MoE cache", "Agentic coding, tools and images", "qwen4-35b-a3b"),
        new("qwen-gyro", "Qwen 3.8 Flash-Next · Gyro-S", "Strata + DFlash2", "General work and long documents", "qwen3.8-flash-next-gyro-gyro-s"),
        new("bonsai-2.5", "Ternary Bonsai 2.5 · 27B", "PrismML CUDA + MTP", "Agents, tool calling and image input", "bonsai-2.5-27b"),
    ];

    // A request the launcher sends after load, before it reports Ready, or null for none. Qwen4's engine sets up each
    // expert the first time it is used; a short prompt with a 256-token answer reaches full speed in about 9 s.
    internal (string Prompt, int MaxTokens)? WarmUp(SystemProfile system) =>
        Id == "qwen4-35b" && system.Qwen4.WarmUpTokens > 0
            ? ("Write a Python function that parses a CSV line with quoted fields, with a docstring and three tests.", system.Qwen4.WarmUpTokens)
            : null;

    internal EngineLaunch Prepare(string lab, SystemProfile system, int context, ThinkingLevel thinking, string runDirectory, int port)
    {
        if (context is not (65536 or 131072) && !(context == 262144 && Supports256k))
            throw new ArgumentOutOfRangeException(nameof(context), "256K context is only for Qwen4.");
        if (thinking == ThinkingLevel.Off && !SupportsThinkingOff)
            throw new ArgumentException("This Inkling profile requires a thinking budget. Select Low for a short budget.", nameof(thinking));
        if (thinking == ThinkingLevel.Max && !SupportsThinkingMax)
            throw new ArgumentException("Max thinking is only for the Inkling profiles. Use High for this model.", nameof(thinking));

        var invariant = System.Globalization.CultureInfo.InvariantCulture;
        var models = Path.Combine(lab, "models");
        var engines = Path.Combine(lab, "engines");
        var size = context.ToString(invariant);
        var address = new[] { "--host", "127.0.0.1", "--port", port.ToString() };
        var effort = thinking switch
        {
            ThinkingLevel.Default => null,
            ThinkingLevel.Off => "none",
            ThinkingLevel.Low => "low",
            ThinkingLevel.Medium => "medium",
            ThinkingLevel.High or ThinkingLevel.Max => "high",
            _ => throw new ArgumentOutOfRangeException(nameof(thinking)),
        };
        var budget = thinking switch
        {
            ThinkingLevel.Medium => "512",
            ThinkingLevel.High => "2048",
            ThinkingLevel.Max => InklingMaxThinkingBudget.ToString(invariant),
            _ => "64",
        };

        if (Id is "inkling-q4" or "caveling-q4")
        {
            var caveling = Id == "caveling-q4";
            var t = caveling ? system.Caveling : system.InklingQ4;
            var folder = caveling ? "caveling" : "inkling-mainline";
            var exe = ResolveEngineFile(engines, Path.Combine("unsloth-b12827-mix-034de92", "llama-server.exe"), "unsloth-*", "llama-server.exe");
            var model = RequiredFile(Path.Combine(models, folder, caveling ? "Caveling-2-Mini-Q4_K_M.gguf" : "Inkling-2-Mini-UD-Q4_K_XL.gguf"));
            var kvType = context >= 131072 ? t.KvType128k : t.KvType64k;
            string[] reasoning = effort == null ? [] : ["--reasoning", "on", "--reasoning-effort", effort];
            string[] spec = t.DsparkDraft <= 0 ? ["--spec-type", "none"] :
            [
                "--spec-type", "draft-dspark",
                "--model-draft", RequiredFile(Path.Combine(models, folder, caveling ? "dspark-Caveling-2-Mini-Q8_0.gguf" : "dspark-Inkling-2-Mini-Q8_0.gguf")),
                "--n-gpu-layers-draft", "99", "--spec-draft-n-max", t.DsparkDraft.ToString(invariant),
            ];
            return new(exe, Path.GetDirectoryName(exe)!, [
                "--model", model, "--alias", ModelId, "--ctx-size", size, "--parallel", "1",
                "--fit", "on", "--fit-target", t.FitTarget.ToString(invariant),
                "--flash-attn", "on", "--cache-type-k", kvType, "--cache-type-v", kvType,
                "--ubatch-size", t.UbatchSize.ToString(invariant), "--batch-size", t.BatchSize.ToString(invariant),
                "--cache-ram", "0", "--jinja",
                "--reasoning-budget", budget, "--reasoning-budget-message", BudgetMessage, ..reasoning, ..spec, "--no-reasoning-preserve",
                ..t.ExtraArgs, ..address
            ]);
        }

        if (Id == "qwen4-35b")
        {
            var t = system.Qwen4;
            var exe = ResolveEngineFile(engines, Path.Combine("unsloth-b12966-mix-e49c75f", "llama-server.exe"), "unsloth-b129*", "llama-server.exe");
            var folder = Path.Combine(models, "qwen4");
            // The first shard of a split GGUF; llama.cpp opens the engram shard (00002) beside it on its own.
            var model = RequiredFile(Path.Combine(folder, t.Quant, $"Qwen4-35B-A3B-{t.Quant}-00001-of-00002.gguf"));
            var kvType = context >= 262144 ? t.KvType256k : context >= 131072 ? t.KvType128k : t.KvType64k;
            // Qwen's levels are xhigh, high (the template default), low and off.
            string[] reasoning = thinking switch
            {
                ThinkingLevel.Default => [],
                ThinkingLevel.Off => ["--reasoning", "off"],
                ThinkingLevel.Low => ["--reasoning", "on", "--reasoning-effort", "low"],
                ThinkingLevel.Medium => ["--reasoning", "on", "--reasoning-effort", "high"],
                ThinkingLevel.High => ["--reasoning", "on", "--reasoning-effort", "xhigh"],
                _ => throw new ArgumentOutOfRangeException(nameof(thinking)),
            };
            // Model card sampling: thinking 1.0 / 0.95 / 20 / 0; non-thinking 0.7 / 0.8 / 20 / 0 with presence penalty 1.5.
            string[] sampling = thinking == ThinkingLevel.Off
                ? ["--temp", "0.7", "--top-p", "0.8", "--top-k", "20", "--min-p", "0", "--presence-penalty", "1.5"]
                : ["--temp", "1.0", "--top-p", "0.95", "--top-k", "20", "--min-p", "0"];
            string[] moe = string.IsNullOrWhiteSpace(t.MoeCacheMib) ? [] : ["--moe-cache-mib", t.MoeCacheMib];
            string[] spec = t.MtpDraft <= 0 ? ["--spec-type", "none"] : ["--spec-type", "draft-mtp", "--spec-draft-n-max", t.MtpDraft.ToString(invariant)];
            string[] vision = string.IsNullOrWhiteSpace(t.Mmproj) ? [] : ["--mmproj", RequiredFile(Path.Combine(folder, t.Mmproj))];
            // No -ot for the engram: any tensor override makes --fit abort, which overflowed VRAM (13 tok/s). The engram
            // is over 4 GiB, so --lazy-mode auto already reads it from the SSD on demand.
            return new(exe, Path.GetDirectoryName(exe)!, [
                "--model", model, ..vision, "--alias", ModelId, "--ctx-size", size, "--parallel", "1",
                "--fit", "on", "--fit-target", t.FitTarget.ToString(invariant), ..moe,
                "--flash-attn", "on", "--cache-type-k", kvType, "--cache-type-v", kvType,
                "--cache-ram", "0", "--jinja", ..sampling, ..reasoning, ..spec, "--no-reasoning-preserve", ..t.ExtraArgs, ..address
            ]);
        }

        if (Id == "bonsai-2.5")
        {
            var t = system.Bonsai25;
            var exe = ResolveEngineFile(engines, Path.Combine("prism-b12232-f702476", "llama-server.exe"), "prism-*", "llama-server.exe");
            var model = RequiredFile(Path.Combine(models, "bonsai-2.5", t.Model));
            var mmproj = RequiredFile(Path.Combine(models, "bonsai-2.5", t.Mmproj));
            // The model supports xhigh (its default) and medium effort only; the card says low behaves like xhigh.
            const string budgetMsg = BudgetMessage;
            string[] reasoning = thinking switch
            {
                ThinkingLevel.Default => ["--reasoning-budget", "8192", "--reasoning-budget-message", budgetMsg, "--reasoning-max-tokens-floor", "8192"],
                ThinkingLevel.Off => ["--reasoning", "off"],
                ThinkingLevel.Low => ["--reasoning", "on", "--reasoning-effort", "medium", "--reasoning-budget", "256", "--reasoning-budget-message", budgetMsg, "--reasoning-max-tokens-floor", "1024"],
                ThinkingLevel.Medium => ["--reasoning", "on", "--reasoning-effort", "medium", "--reasoning-budget", "4096", "--reasoning-budget-message", budgetMsg, "--reasoning-max-tokens-floor", "4096"],
                ThinkingLevel.High => ["--reasoning", "on", "--reasoning-effort", "xhigh", "--reasoning-budget", "8192", "--reasoning-budget-message", budgetMsg, "--reasoning-max-tokens-floor", "8192"],
                _ => throw new ArgumentOutOfRangeException(nameof(thinking)),
            };
            var kvType = context >= 131072 ? t.KvType128k : t.KvType64k;
            return new(exe, Path.GetDirectoryName(exe)!, [
                "--model", model, "--mmproj", mmproj, "--alias", ModelId, "--ctx-size", size, "--parallel", "1",
                "--fit", "on", "--fit-target", t.FitTarget.ToString(invariant),
                "--flash-attn", "on", "--cache-type-k", kvType, "--cache-type-v", kvType,
                "--cache-ram", "0", "--jinja",
                "--temp", "1.0", "--top-p", "0.95", "--top-k", "20", "--min-p", "0",
                "--spec-type", "draft-mtp", "--spec-draft-n-min", "0", "--spec-draft-n-max", "3", "--spec-draft-p-min", "0",
                ..reasoning, "--no-reasoning-preserve", ..t.ExtraArgs, ..address
            ]);
        }

        var g = system.QwenGyro;
        var local = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
        var components = Path.Combine(local, "Strata", "components");
        var (installed, server, strata) = ResolveStrata(local, components);
        var python = RequiredFile(Path.Combine(installed, "python", "python.exe"));
        var gyro = RequiredFile(Path.Combine(models, "gyro-Gyro-S", "Qwen3.8-Flash-Next-Gyro-S-TQ1_0.gguf"));
        var pack = Path.Combine(lab, "packs", "gyro-gyro-s");
        var tokenizer = Path.Combine(pack, "tokenizer");
        if (!Directory.Exists(tokenizer))
            throw new DirectoryNotFoundException($"Missing Strata tokenizer folder\n{tokenizer}");
        var expertProfile = RequiredFile(Path.Combine(installed, "data", "expert-profile.bin"));
        RequiredFile(Path.Combine(lab, "dflash2", "qwen3.8-flash-next-dflash2.q4_0-selq4.pack"));

        string[] poolArgs = g.PoolWorkers is > 0 ? ["--pool-workers", g.PoolWorkers.Value.ToString(invariant)] : [];
        string[] baseline = [
            "--pack", pack, "--native", gyro, "--ple-gguf", gyro, "--expert-profile", expertProfile,
            "--expert-cache", "auto", "--prefill", "auto", "--max-context", size, "--kv", g.Kv,
            "--resident-experts", ..poolArgs, "--prompt-cache-spread", ..g.ExtraArgs
        ];
        var config = Path.Combine(runDirectory, "strata.json");
        File.WriteAllText(config, JsonSerializer.Serialize(new
        {
            exe = strata, args = baseline, args_written = baseline, args_derived = baseline, cwd = installed,
            tokenizer, model_name = ModelId, lib_dirs = Array.Empty<string>(), gpu = 0, gpus_asked = true,
            parallel = 1, port, host = "127.0.0.1", drafting = "dflash2", open_browser = false,
            reasoning_effort = effort,
            log = Path.Combine(runDirectory, "engine.log"),
            user_args = new[] { "--spec", g.Spec.ToString(invariant), "--draft-conf", g.DraftConf, "--kv-resident", g.KvResident.ToString(invariant) },
        }, new JsonSerializerOptions { WriteIndented = true }));

        return new(python, installed, [
            "-u", server, "--engine", "strata", "--config", config, "--parallel", "1",
            "--shutdown-timeout", "3", ..address
        ]);
    }

    // Prefers Strata 0.1.70, whose control component bundles Python. Falls back to 0.1.67, which used the
    // desktop app's control folder for Python and data, so a PC that hasn't updated Strata yet still starts.
    private static (string Installed, string Server, string Strata) ResolveStrata(string local, string components)
    {
        foreach (var version in new[] { "0.1.70", "0.1.67" })
        {
            var control = Path.Combine(components, "control", version);
            var server = Path.Combine(control, "serve", "server.py");
            var strata = Path.Combine(components, "engine", $"{version}-windows-x86_64-cuda-cuda13", "strata.exe");
            if (!File.Exists(server) || !File.Exists(strata))
                continue;
            var installed = File.Exists(Path.Combine(control, "python", "python.exe"))
                ? control
                : Path.Combine(local, "Programs", "Strata", "control");
            return (installed, server, strata);
        }

        var preferred = Path.Combine(components, "control", "0.1.70");
        return (preferred, RequiredFile(Path.Combine(preferred, "serve", "server.py")),
            RequiredFile(Path.Combine(components, "engine", "0.1.70-windows-x86_64-cuda-cuda13", "strata.exe")));
    }

    private static string ResolveEngineFile(string enginesRoot, string preferredRelativePath, string dirPattern, string exeName)
    {
        var preferred = Path.Combine(enginesRoot, preferredRelativePath);
        if (File.Exists(preferred))
            return preferred;

        if (Directory.Exists(enginesRoot))
        {
            var match = Directory.EnumerateDirectories(enginesRoot, dirPattern)
                .OrderByDescending(d => d, StringComparer.OrdinalIgnoreCase)
                .SelectMany(d => Directory.EnumerateFiles(d, exeName, SearchOption.AllDirectories))
                .FirstOrDefault();
            if (match != null)
                return match;
        }

        return RequiredFile(preferred);
    }

    private static string RequiredFile(string path)
    {
        if (!File.Exists(path))
            throw new FileNotFoundException($"Required file is missing\n{path}", path);
        return path;
    }
}

internal sealed record EngineLaunch(string Executable, string WorkingDirectory, IReadOnlyList<string> Arguments);

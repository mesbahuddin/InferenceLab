using System.IO;
using System.Text.Json;

namespace InferenceLab;

internal enum ThinkingLevel { Default, Off, Low, Medium, High, Max }

internal sealed record Profile(string Id, string Title, string Engine, string Description, string ModelId)
{
    // Qwen4 has two profiles: UD-IQ4_XS (Strata or llama.cpp) and GSQ-RCO IQ3_XXS (Strata only).
    internal bool IsQwen4 => Id is "qwen4-35b" or "qwen4-35b-gsq";
    internal bool IsQwen4Gsq => Id == "qwen4-35b-gsq";
    // Inkling has two profiles: plain, and with Hugging Face's Pi harness adapter (a LoRA trained inside Pi).
    internal bool IsInkling => Id is "inkling-q4" or "inkling-q4-pi";
    internal bool IsInklingPi => Id == "inkling-q4-pi";
    internal bool HasBrowserChat => IsQwen4 || IsInkling || Id == "qwen-gyro";
    internal bool SupportsThinkingOff => IsQwen4 || Id is "qwen-gyro";
    // Max is the long-reasoning budget for hard coding. It exists only for Inkling, whose other levels cap thinking at
    // 64-2048 tokens; Qwen already reaches 8K+ at High.
    internal bool SupportsThinkingMax => IsInkling;
    internal const int InklingMaxThinkingBudget = 24576;
    // 256K only for Qwen4: only 10 of its 40 layers keep a KV cache, and it found all eight facts at ~240K tokens with
    // f16 and q8_0 KV (benchmarks\qwen4-longctx-2026-12-04). The other models' KV would not fit.
    internal bool Supports256k => IsQwen4;
    // Injected when thinking hits its budget (launcher or per-request), so the model writes its answer or tool call
    // instead of ending the turn empty. Without it, Inkling stopped silently after 8K tokens of drafting in its thinking.
    private const string BudgetMessage = "I have finished planning. Now I will write the complete response and tool calls.";

    internal static IReadOnlyList<Profile> All { get; } =
    [
        new("inkling-q4", "Inkling 2 Mini · Q4", "Unsloth CUDA", "Balanced for prose and code", "Inkling-2-Mini-UD-Q4_K_XL"),
        // harness-hub/Inkling-2-Mini-pi-adapted (GGUF rev 610e917, lora-F16, 26.75 MB, added 2026-12-10): ~40% fewer output
        // tokens and fewer tool calls in Pi at effort high, per its card (vLLM, BF16 base; not re-tested on a Q4 base).
        // Same model id, so Pi's providers work unchanged.
        new("inkling-q4-pi", "Inkling 2 Mini · Q4 · Pi adapter", "Unsloth CUDA", "For the Pi coding agent: shorter, fewer tool calls", "Inkling-2-Mini-UD-Q4_K_XL"),
        // Qwen4-35B-A3B (3B active, n-gram "engram" table read from the SSD on demand). Added 2026-12-04 on Unsloth's
        // llama.cpp; on Strata + MTP since 2026-12-05 (systems.json "engine" can switch a system back to "llama").
        new("qwen4-35b", "Qwen4 35B-A3B · IQ4_XS", StrataQwen4Engine, "Agentic coding, tools and images", "qwen4-35b-a3b"),
        // GSQ-RCO IQ3_XXS (8 Dec part 1), added 2026-12-08: writes ~220 tok/s against ~185 for IQ4_XS (more experts fit
        // on the GPU), but scored 38/50 through Pi against 40-44 and wrote more tokens (benchmarks\qwen4-strata-0.2.29-2026-12-08).
        // Same model id, so Pi's providers work unchanged.
        new("qwen4-35b-gsq", "Qwen4 35B-A3B · GSQ IQ3_XXS", StrataQwen4Engine, "Faster writing, slightly less accurate", "qwen4-35b-a3b"),
        new("qwen-gyro", "Qwen 3.8 Flash-Next · Gyro-S", "Strata + DFlash2", "General work and long documents", "qwen3.8-flash-next-gyro-gyro-s"),
    ];

    private const string StrataQwen4Engine = "Strata + MTP";
    private const string LlamaQwen4Engine = "Unsloth CUDA + MoE cache";

    // The engine this profile runs on this system (Qwen4's depends on systems.json).
    internal string EngineFor(SystemProfile system) =>
        Id == "qwen4-35b" ? (system.Qwen4.UsesStrata ? StrataQwen4Engine : LlamaQwen4Engine) : Engine;

    internal bool UsesStrata(SystemProfile system) => Id == "qwen-gyro" || IsQwen4Gsq || (Id == "qwen4-35b" && system.Qwen4.UsesStrata);

    // A request the launcher sends after load, before it reports Ready, or null for none. Qwen4's llama.cpp engine sets
    // up each expert the first time it is used; a short prompt with a 256-token answer reaches full speed in about 9 s.
    // Strata runs at full speed from the first request.
    internal (string Prompt, int MaxTokens)? WarmUp(SystemProfile system) =>
        Id == "qwen4-35b" && !system.Qwen4.UsesStrata && system.Qwen4.WarmUpTokens > 0
            ? ("Write a Python function that parses a CSV line with quoted fields, with a docstring and three tests.", system.Qwen4.WarmUpTokens)
            : null;

    internal EngineLaunch Prepare(string lab, SystemProfile system, int context, ThinkingLevel thinking, string runDirectory, int port)
    {
        if (context is not (65536 or 131072) && !(context == 262144 && Supports256k))
            throw new ArgumentOutOfRangeException(nameof(context), "256K context is only for Qwen4.");
        if (thinking == ThinkingLevel.Off && !SupportsThinkingOff)
            throw new ArgumentException("Inkling requires a thinking budget. Select Low for a short budget.", nameof(thinking));
        if (thinking == ThinkingLevel.Max && !SupportsThinkingMax)
            throw new ArgumentException("Max thinking is only for Inkling. Use High for this model.", nameof(thinking));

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

        if (IsInkling)
        {
            var t = system.InklingQ4;
            const string folder = "inkling-mainline";
            var exe = ResolveEngineFile(engines, Path.Combine("unsloth-b12827-mix-034de92", "llama-server.exe"), "unsloth-*", "llama-server.exe");
            var model = RequiredFile(Path.Combine(models, folder, "Inkling-2-Mini-UD-Q4_K_XL.gguf"));
            var kvType = context >= 131072 ? t.KvType128k : t.KvType64k;
            string[] reasoning = effort == null ? [] : ["--reasoning", "on", "--reasoning-effort", effort];
            string[] lora = IsInklingPi ? ["--lora", RequiredFile(Path.Combine(models, folder, "Inkling-2-Mini-pi-adapted-lora-F16.gguf"))] : [];
            string[] spec = t.DsparkDraft <= 0 ? ["--spec-type", "none"] :
            [
                "--spec-type", "draft-dspark",
                "--model-draft", RequiredFile(Path.Combine(models, folder, "dspark-Inkling-2-Mini-Q8_0.gguf")),
                "--n-gpu-layers-draft", "99", "--spec-draft-n-max", t.DsparkDraft.ToString(invariant),
            ];
            return new(exe, Path.GetDirectoryName(exe)!, [
                "--model", model, ..lora, "--alias", ModelId, "--ctx-size", size, "--parallel", "1",
                "--fit", "on", "--fit-target", t.FitTarget.ToString(invariant),
                "--flash-attn", "on", "--cache-type-k", kvType, "--cache-type-v", kvType,
                "--ubatch-size", t.UbatchSize.ToString(invariant), "--batch-size", t.BatchSize.ToString(invariant),
                "--cache-ram", "0", "--jinja",
                "--reasoning-budget", budget, "--reasoning-budget-message", BudgetMessage, ..reasoning, ..spec, "--no-reasoning-preserve",
                ..t.ExtraArgs, ..address
            ]);
        }

        if (IsQwen4Gsq || (Id == "qwen4-35b" && system.Qwen4.UsesStrata))
            return PrepareQwen4Strata(lab, system, context, thinking, runDirectory, address);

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

    // Qwen4 on Strata outside the Strata app, as in benchmarks\qwen4-strata-0.2.29-2026-12-08: the 0.2.29 server
    // (engines\strata-terminal-0.2.29, from the v0.2.29 source) on the Strata app's bundled Python, engine 0.1.77's
    // strata.exe (qwen4exp) on the files strata_prep.py / gsq_prep.py made from our GGUFs (models\qwen4\strata). The
    // engine flags are the measured ones; the server adds --mtp/--spec from the qwen4_mtp keys and --vision from the
    // vision section. Until 2026-12-08 this was the 0.2.26 server with engine 0.1.74 (same speed with MTP).
    private EngineLaunch PrepareQwen4Strata(string lab, SystemProfile system, int context, ThinkingLevel thinking,
        string runDirectory, string[] address)
    {
        var t = system.Qwen4;
        var invariant = System.Globalization.CultureInfo.InvariantCulture;
        var engines = Path.Combine(lab, "engines");
        var q = Path.Combine(lab, "models", "qwen4");
        var prepared = Path.Combine(q, "strata");
        var local = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
        var python = ResolveStrataPython(local, Path.Combine(local, "Strata", "components"));
        // Falls back to the 0.2.26 server on a PC that hasn't installed 0.2.29 yet (the RTX 3060 one).
        var terminal = new[] { "strata-terminal-0.2.29", "strata-terminal-0.2.26" }
            .Select(d => Path.Combine(engines, d))
            .FirstOrDefault(d => File.Exists(Path.Combine(d, "serve", "server.py"))) ?? Path.Combine(engines, "strata-terminal-0.2.29");
        var server = RequiredFile(Path.Combine(terminal, "serve", "server.py"));
        var strata = ResolveEngineFile(engines, Path.Combine("strata-q4-lite-0.1.77-cuda13", "strata.exe"), "strata-q4-lite-*", "strata.exe");
        // The trunk and expert pack: GSQ's own for the GSQ profile; the PLE/engram table (part 2) is the same in both.
        var weights = IsQwen4Gsq ? t.GsqWeights : t.Quant;
        var trunk = RequiredFile(Path.Combine(prepared, $"trunk40-{weights}.gguf"));
        var pack = Path.Combine(prepared, $"pack-{weights}");
        var tokenizer = Path.Combine(pack, "tokenizer");
        if (!Directory.Exists(tokenizer))
            throw new DirectoryNotFoundException(IsQwen4Gsq
                ? $"Missing the Strata pack for Qwen4 GSQ (run benchmarks\\qwen4-strata-0.2.29-2026-12-08\\gsq_prep.py)\n{tokenizer}"
                : $"Missing the Strata pack for Qwen4 (run strata_prep.py prep)\n{tokenizer}");
        var profile = RequiredFile(Path.Combine(prepared, "expert-profile-40x256.bin"));
        var ple = RequiredFile(Path.Combine(q, t.Quant, $"Qwen4-35B-A3B-{t.Quant}-00002-of-00002.gguf"));
        string[] args = [
            "--pack", pack, "--native", trunk, "--native-dense-gguf", trunk, "--ple-gguf", ple, "--expert-profile", profile,
            "--expert-cache", "auto", "--prefill", "4096", "--vram-reserve-mib", "512", "--kv", t.StrataKv, "--spec", "2",
            "--max-context", context.ToString(invariant), ..t.StrataExtraArgs
        ];
        // Qwen4's levels: off, low, high (the template default), xhigh.
        var effort = thinking switch
        {
            ThinkingLevel.Off => "off",
            ThinkingLevel.Low => "low",
            ThinkingLevel.High => "xhigh",
            _ => "high",
        };
        var config = new Dictionary<string, object?>
        {
            ["exe"] = strata, ["args"] = args, ["cwd"] = terminal, ["tokenizer"] = tokenizer,
            ["model_name"] = $"qwen4-35b-a3b-{weights.ToLowerInvariant()}", ["arch"] = "qwen4exp_q4_lite",
            ["log"] = Path.Combine(runDirectory, "engine.log"), ["lib_dirs"] = Array.Empty<string>(), ["parallel"] = 1,
            ["host"] = "127.0.0.1", ["open_browser"] = false, ["drafting"] = "off",
            ["effort"] = effort, ["thinking"] = effort == "off" ? "off" : "on",
        };
        // 0.2.29 asks the engine to keep a fifth of the RAM free on Windows (7 GiB on 32 GB). The UD-IQ4_XS expert arena
        // (16.25 GiB) then doesn't fit and the engine reads experts from the files: long replies fell from ~210 to 92 tok/s.
        // StrataRamKeepGib 0 turns that off; null leaves the server's rule.
        if (t.StrataRamKeepGib is { } keep)
            config["env"] = new Dictionary<string, string> { ["STRATA_RAM_KEEP_GIB"] = keep.ToString(invariant) };
        if (t.StrataMtp)
        {
            // GSQ has no MTP layer of its own; it uses UD-IQ4_XS's drafter (benchmarks\qwen4-strata-0.2.29-2026-12-08).
            var drafter = Path.Combine(prepared, string.IsNullOrWhiteSpace(t.StrataMtpDrafter) ? $"mtp-rt-{t.Quant}" : t.StrataMtpDrafter);
            RequiredFile(Path.Combine(drafter, "dense.bin"));
            config["qwen4_mtp"] = drafter;
            config["qwen4_mtp_mode"] = "on";
            config["qwen4_mtp_spec"] = 3;
        }
        if (t.StrataVision && !string.IsNullOrWhiteSpace(t.Mmproj))
        {
            var reader = Path.Combine(Path.GetDirectoryName(strata)!, "strata-vision.exe");
            config["vision"] = new Dictionary<string, object?>
            {
                ["exe"] = RequiredFile(reader), ["mmproj"] = RequiredFile(Path.Combine(q, t.Mmproj)), ["model"] = trunk, ["gpu"] = false,
            };
        }
        var path = Path.Combine(runDirectory, "strata.json");
        File.WriteAllText(path, JsonSerializer.Serialize(config, new JsonSerializerOptions { WriteIndented = true }));
        return new(python, terminal, ["-u", server, "--engine", "strata", "--config", path, "--parallel", "1", "--shutdown-timeout", "3", ..address]);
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

    // Qwen4 on Strata uses its own v0.2.29 server and 0.1.77 engine, so it only needs Strata's bundled Python
    // and should not require the 0.1.70 Gyro-S engine binary to be installed.
    private static string ResolveStrataPython(string local, string components)
    {
        foreach (var candidate in new[]
        {
            Path.Combine(components, "control", "0.1.70", "python", "python.exe"),
            Path.Combine(components, "control", "0.1.67", "python", "python.exe"),
            Path.Combine(local, "Programs", "Strata", "control", "python", "python.exe"),
        })
        {
            if (File.Exists(candidate))
                return candidate;
        }
        return RequiredFile(Path.Combine(components, "control", "0.1.70", "python", "python.exe"));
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

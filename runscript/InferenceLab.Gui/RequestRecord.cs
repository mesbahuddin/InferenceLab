using System.Diagnostics;
using System.Text.Json;

namespace InferenceLab;

// One generation request seen by the pass-through. Mutated only under RequestMonitor's lock.
internal sealed class RequestRecord
{
    private static readonly double TicksPerSecond = Stopwatch.Frequency;
    private readonly Queue<long> recentTokens = new();
    private double? thinkingShare;
    private bool usageSeen;

    internal int Id { get; init; }
    internal string Path { get; init; } = "";
    internal bool Tracked { get; init; }
    internal DateTime Started { get; } = DateTime.Now;
    internal long StartTicks { get; set; } = Stopwatch.GetTimestamp();
    internal string? Model { get; set; }
    internal bool Stream { get; set; }
    internal int Status { get; set; }
    internal bool Done { get; set; }

    internal long FirstTokenTicks { get; private set; }
    internal long FirstAnswerTicks { get; private set; }
    internal long LastTokenTicks { get; private set; }
    internal long EndTicks { get; set; }
    internal int ThinkingChunks { get; private set; }
    internal int AnswerChunks { get; private set; }

    internal int? PromptTokens { get; private set; }
    internal int? CachedTokens { get; private set; }
    internal int? CompletionTokens { get; private set; }
    internal int? ReasoningTokens { get; private set; }
    internal double? EnginePrefillTps { get; private set; }
    internal double? EngineDecodeTps { get; private set; }
    internal int? DraftOffered { get; private set; }
    internal int? DraftAccepted { get; private set; }
    internal string? FinishReason { get; private set; }
    internal int? PromptTotal { get; private set; }
    internal int? PromptDone { get; private set; }

    internal void Token(bool thinking, long now)
    {
        if (FirstTokenTicks == 0)
            FirstTokenTicks = now;
        if (!thinking && FirstAnswerTicks == 0)
            FirstAnswerTicks = now;
        LastTokenTicks = now;
        if (thinking)
            ThinkingChunks++;
        else
            AnswerChunks++;
        recentTokens.Enqueue(now);
    }

    // Reads one streamed event or a whole JSON response: OpenAI chat or completions, or llama.cpp's /completion.
    internal void Apply(JsonElement root, long now, bool whole)
    {
        if (root.ValueKind != JsonValueKind.Object)
            return;
        if (root.TryGetProperty("model", out var model) && model.ValueKind == JsonValueKind.String)
            Model = model.GetString(); // The engine's name for the model beats what the client asked for.
        if (root.TryGetProperty("type", out var type) && type.ValueKind == JsonValueKind.String && ApplyTyped(type.GetString()!, root, now))
            return;
        if (root.TryGetProperty("choices", out var choices) && choices.ValueKind == JsonValueKind.Array)
        {
            foreach (var choice in choices.EnumerateArray())
            {
                if (choice.TryGetProperty("finish_reason", out var finish) && finish.ValueKind == JsonValueKind.String)
                    FinishReason = finish.GetString();
                if (whole)
                {
                    // A whole response has no per-token timing; split its token count by the length of each part.
                    if (choice.TryGetProperty("message", out var message))
                    {
                        var thought = Length(message, "reasoning_content") + Length(message, "reasoning");
                        var said = Length(message, "content");
                        if (thought + said > 0)
                            thinkingShare = thought / (double)(thought + said);
                    }
                    continue;
                }
                var delta = choice.TryGetProperty("delta", out var d) ? d : choice;
                if (HasText(delta, "reasoning_content") || HasText(delta, "reasoning"))
                    Token(true, now);
                if (HasText(delta, "content") || HasText(delta, "text") ||
                    (delta.TryGetProperty("tool_calls", out var tools) && tools.ValueKind == JsonValueKind.Array && tools.GetArrayLength() > 0))
                    Token(false, now);
            }
        }
        else if (!whole && HasText(root, "content"))
            Token(false, now);

        if (root.TryGetProperty("stop_type", out var stopType) && stopType.ValueKind == JsonValueKind.String)
            FinishReason ??= stopType.GetString();
        if (root.TryGetProperty("usage", out var usage) && usage.ValueKind == JsonValueKind.Object)
        {
            usageSeen = true;
            PromptTokens = Int(usage, "prompt_tokens") ?? PromptTokens;
            CompletionTokens = Int(usage, "completion_tokens") ?? CompletionTokens;
            if (usage.TryGetProperty("prompt_tokens_details", out var pd) && pd.ValueKind == JsonValueKind.Object)
                CachedTokens = Int(pd, "cached_tokens") ?? CachedTokens;
            if (usage.TryGetProperty("completion_tokens_details", out var cd) && cd.ValueKind == JsonValueKind.Object)
                ReasoningTokens = Int(cd, "reasoning_tokens") ?? ReasoningTokens;
        }
        // llama-server sends timings with the last chunk, or with every chunk when the client asks for
        // timings_per_token (its web UI does): the latest values win, and a usage block wins over them.
        if (root.TryGetProperty("timings", out var timings) && timings.ValueKind == JsonValueKind.Object)
        {
            if (Double(timings, "prompt_per_second") is > 0 and var prefill)
                EnginePrefillTps = prefill;
            if (Double(timings, "predicted_per_second") is > 0 and var decode)
                EngineDecodeTps = decode;
            DraftOffered = Int(timings, "draft_n") ?? DraftOffered;
            DraftAccepted = Int(timings, "draft_n_accepted") ?? DraftAccepted;
            if (!usageSeen)
            {
                CachedTokens = Int(timings, "cache_n") ?? CachedTokens;
                if (Int(timings, "prompt_n") is { } processed)
                    PromptTokens = processed + (CachedTokens ?? 0);
                CompletionTokens = Int(timings, "predicted_n") ?? CompletionTokens;
            }
        }
        if (root.TryGetProperty("prompt_progress", out var progress) && progress.ValueKind == JsonValueKind.Object &&
            Int(progress, "total") is > 0 and var promptTotal)
        {
            PromptTotal = promptTotal;
            PromptDone = (Int(progress, "processed") ?? 0) + (Int(progress, "cache") ?? 0);
        }
    }

    // Anthropic /v1/messages events and OpenAI /v1/responses events name themselves with "type".
    private bool ApplyTyped(string type, JsonElement root, long now)
    {
        switch (type)
        {
            case "message_start" when root.TryGetProperty("message", out var message):
                Apply(message, now, true);
                return true;
            case "message":
                if (root.TryGetProperty("usage", out var u))
                {
                    PromptTokens = (Int(u, "input_tokens") ?? 0) + (Int(u, "cache_read_input_tokens") ?? 0);
                    if (Int(u, "cache_read_input_tokens") is > 0 and var cached)
                        CachedTokens = cached;
                    CompletionTokens = Int(u, "output_tokens") ?? CompletionTokens;
                }
                if (root.TryGetProperty("stop_reason", out var stop) && stop.ValueKind == JsonValueKind.String)
                    FinishReason = stop.GetString();
                return true;
            case "content_block_delta" when root.TryGetProperty("delta", out var delta):
                var kind = delta.TryGetProperty("type", out var k) && k.ValueKind == JsonValueKind.String ? k.GetString() : null;
                if (kind is "thinking_delta")
                    Token(true, now);
                else if (kind is "text_delta" or "input_json_delta")
                    Token(false, now);
                return true;
            case "message_delta":
                if (root.TryGetProperty("usage", out var mu))
                    CompletionTokens = Int(mu, "output_tokens") ?? CompletionTokens;
                if (root.TryGetProperty("delta", out var md) && md.TryGetProperty("stop_reason", out var sr) && sr.ValueKind == JsonValueKind.String)
                    FinishReason = sr.GetString();
                return true;
            case "response.completed" or "response.incomplete" when root.TryGetProperty("response", out var response):
                if (response.TryGetProperty("usage", out var ru) && ru.ValueKind == JsonValueKind.Object)
                {
                    PromptTokens = Int(ru, "input_tokens") ?? PromptTokens;
                    CompletionTokens = Int(ru, "output_tokens") ?? CompletionTokens;
                    if (ru.TryGetProperty("output_tokens_details", out var od))
                        ReasoningTokens = Int(od, "reasoning_tokens") ?? ReasoningTokens;
                }
                FinishReason = type == "response.completed" ? "stop" : "length";
                return true;
            case not null when type.StartsWith("response.", StringComparison.Ordinal):
                if (type.EndsWith(".delta", StringComparison.Ordinal))
                    Token(type.Contains("reasoning", StringComparison.Ordinal), now);
                return true;
            default:
                return false;
        }
    }

    internal void Abort() => FinishReason ??= "aborted";

    internal double LiveRate(long now)
    {
        var window = (long)(3 * TicksPerSecond);
        while (recentTokens.Count > 0 && now - recentTokens.Peek() > window)
            recentTokens.Dequeue();
        if (recentTokens.Count < 2)
            return 0;
        var span = Math.Max(now - recentTokens.Peek(), (long)(0.5 * TicksPerSecond));
        return recentTokens.Count / (span / TicksPerSecond);
    }

    internal RequestView View(long now)
    {
        var tokens = CompletionTokens ?? ThinkingChunks + AnswerChunks;
        var thinking = ReasoningTokens ?? (thinkingShare is { } share ? (int)Math.Round(tokens * share) : ThinkingChunks);
        double? ttft = FirstTokenTicks > 0 ? (FirstTokenTicks - StartTicks) / TicksPerSecond : null;
        double? decode = EngineDecodeTps;
        if (decode == null && FirstTokenTicks > 0 && LastTokenTicks > FirstTokenTicks && tokens > 1)
            decode = (tokens - 1) / ((LastTokenTicks - FirstTokenTicks) / TicksPerSecond);
        if (decode == null && Done && !Stream && EndTicks > StartTicks && tokens > 0)
            decode = tokens / ((EndTicks - StartTicks) / TicksPerSecond); // whole response: includes prompt reading
        double? prefill = EnginePrefillTps;
        if (prefill == null && ttft is > 0 && PromptTokens is { } prompt)
            prefill = (prompt - (CachedTokens ?? 0)) / ttft.Value;
        var phase = Done ? "Done"
            : FirstTokenTicks == 0 ? PromptTotal is { } total ? $"Reading prompt {PromptDone ?? 0:N0} / {total:N0}" : "Reading prompt"
            : FirstAnswerTicks == 0 ? "Thinking" : "Answering";
        return new RequestView(Id, Started, Path, Model, Stream, Status, phase, Done,
            ((Done ? EndTicks : now) - StartTicks) / TicksPerSecond, PromptTokens, CachedTokens, ttft, prefill,
            thinking, Math.Max(0, tokens - thinking), tokens, decode, Done ? 0 : LiveRate(now),
            DraftOffered is > 0 && DraftAccepted is { } acc ? 100.0 * acc / DraftOffered.Value : null, FinishReason);
    }

    private static bool HasText(JsonElement e, string name) =>
        e.TryGetProperty(name, out var v) && v.ValueKind == JsonValueKind.String && v.GetString()!.Length > 0;

    private static int Length(JsonElement e, string name) =>
        e.TryGetProperty(name, out var v) && v.ValueKind == JsonValueKind.String ? v.GetString()!.Length : 0;

    private static int? Int(JsonElement e, string name) =>
        e.TryGetProperty(name, out var v) && v.ValueKind == JsonValueKind.Number && v.TryGetInt32(out var i) ? i : null;

    private static double? Double(JsonElement e, string name) =>
        e.TryGetProperty(name, out var v) && v.ValueKind == JsonValueKind.Number ? v.GetDouble() : null;
}

internal sealed record RequestView(int Id, DateTime Started, string Path, string? Model, bool Stream, int Status, string Phase,
    bool Done, double Seconds, int? PromptTokens, int? CachedTokens, double? TimeToFirstToken, double? PrefillTps,
    int ThinkingTokens, int AnswerTokens, int OutputTokens, double? DecodeTps, double LiveTps, double? DraftAcceptance,
    string? FinishReason)
{
    // Text for the history table.
    public string Time => Started.ToString("HH:mm:ss");
    public string Prompt => PromptTokens is { } p ? CachedTokens is > 0 ? $"{p:N0} ({CachedTokens:N0} cached)" : $"{p:N0}" : "–";
    public string Ttft => TimeToFirstToken is { } t ? $"{t:0.0} s" : "–";
    public string Prefill => PrefillTps is { } p ? $"{p:N0}" : "–";
    public string Thinking => $"{ThinkingTokens:N0}";
    public string Answer => $"{AnswerTokens:N0}";
    public string Decode => DecodeTps is { } d ? $"{d:0.0}" : "–";
    public string Draft => DraftAcceptance is { } a ? $"{a:0}%" : "–";
    public string Total => $"{Seconds:0.0} s";
    public string Finish => Status is >= 400 ? $"HTTP {Status}" : FinishReason ?? (Done ? "–" : Phase);
}

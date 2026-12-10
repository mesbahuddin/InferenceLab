using System.Globalization;
using System.Net.Http;
using System.Text.Json;

namespace InferenceLab;

internal sealed record EngineDetails(string Title, IReadOnlyList<(string Label, string Value, string Note)> Items, DateTime Time);

// Polls the engine's own statistics endpoint on its internal port every two seconds, for the Monitor's engine line:
// llama-server /slots (KV cache use) and Strata /metrics
// (expert cache hit rate, PCIe and disk traffic, DFlash2). These requests go straight to the engine, never through
// the 8080 pass-through, so they never appear as requests.
internal sealed class EngineStats : IDisposable
{
    private enum Kind { Llama, Strata }

    private static readonly HttpClient Http = new(new SocketsHttpHandler { UseProxy = false }) { Timeout = TimeSpan.FromSeconds(2) };
    private readonly Kind kind;
    private readonly string baseUrl;
    private readonly Timer timer;
    private readonly CancellationTokenSource stopping = new();
    private int polling;
    private EngineDetails? latest;

    private EngineStats(Kind kind, int port)
    {
        this.kind = kind;
        baseUrl = $"http://127.0.0.1:{port}";
        timer = new Timer(_ => _ = PollAsync(), null, TimeSpan.FromSeconds(1), TimeSpan.FromSeconds(2));
    }

    internal static EngineStats? Start(Profile profile, SystemProfile system, int enginePort) => profile.Id switch
    {
        "qwen4-35b" when system.Qwen4.UsesStrata => new EngineStats(Kind.Strata, enginePort),
        "inkling-q4" or "inkling-q4-pi" or "qwen4-35b" => new EngineStats(Kind.Llama, enginePort),
        "qwen-gyro" or "qwen4-35b-gsq" => new EngineStats(Kind.Strata, enginePort),
        _ => null,
    };

    internal EngineDetails? Latest => Volatile.Read(ref latest);

    private async Task PollAsync()
    {
        if (Interlocked.Exchange(ref polling, 1) == 1)
            return;
        try
        {
            var details = kind switch
            {
                Kind.Llama => await LlamaAsync().ConfigureAwait(false),
                _ => await StrataAsync().ConfigureAwait(false),
            };
            if (details != null)
                Volatile.Write(ref latest, details);
        }
        catch (Exception) { } // Loading, stopping or busy: keep the last reading.
        finally
        {
            Volatile.Write(ref polling, 0);
        }
    }

    private async Task<JsonDocument> GetJsonAsync(string path)
    {
        using var response = await Http.GetAsync(baseUrl + path, stopping.Token).ConfigureAwait(false);
        response.EnsureSuccessStatusCode();
        await using var stream = await response.Content.ReadAsStreamAsync(stopping.Token).ConfigureAwait(false);
        return await JsonDocument.ParseAsync(stream, cancellationToken: stopping.Token).ConfigureAwait(false);
    }

    // llama-server: one slot; its tokens are what the KV cache holds (prompt plus generated so far).
    private async Task<EngineDetails?> LlamaAsync()
    {
        using var doc = await GetJsonAsync("/slots").ConfigureAwait(false);
        if (doc.RootElement.ValueKind != JsonValueKind.Array || doc.RootElement.GetArrayLength() == 0)
            return null;
        var slot = doc.RootElement[0];
        var context = Num(slot, "n_ctx") ?? 0;
        var prompt = Num(slot, "n_prompt_tokens") ?? 0;
        var cached = Num(slot, "n_prompt_tokens_cache");
        var busy = slot.TryGetProperty("is_processing", out var p) && p.ValueKind == JsonValueKind.True;
        double decoded = 0;
        if (slot.TryGetProperty("next_token", out var next) && next.ValueKind == JsonValueKind.Array && next.GetArrayLength() > 0)
            decoded = Num(next[0], "n_decoded") ?? 0;
        var held = prompt + decoded;
        var items = new List<(string, string, string)>
        {
            ("KV cache in use", context > 0 ? $"{held:N0} / {context:N0}" : $"{held:N0}",
                context > 0 ? $"tokens · {100 * held / context:0.0}% of context" : "tokens"),
            ("Slot", busy ? "busy" : "idle", busy ? $"{decoded:N0} generated so far" : "last chat kept for reuse"),
        };
        if (cached is { } c && prompt > 0)
            items.Add(("Last prompt from cache", $"{c:N0}", "tokens not re-read"));
        var draft = slot.TryGetProperty("params", out var parameters) && parameters.TryGetProperty("speculative.types", out var types) &&
                    types.ValueKind == JsonValueKind.String ? types.GetString() : null;
        if (!string.IsNullOrEmpty(draft))
            items.Add(("Speculative", draft.Replace("none,", "").Replace("draft-", ""), "acceptance: see requests"));
        return new EngineDetails("llama-server", items, DateTime.Now);
    }

    // Strata: the last request's expert cache hit rate, PCIe share and disk reads, the cache size, and DFlash2 totals.
    private async Task<EngineDetails?> StrataAsync()
    {
        using var doc = await GetJsonAsync("/metrics").ConfigureAwait(false);
        var root = doc.RootElement;
        var items = new List<(string, string, string)>();
        JsonElement? lastRequest = null;
        if (root.TryGetProperty("requests", out var requests) && requests.ValueKind == JsonValueKind.Array && requests.GetArrayLength() > 0)
            lastRequest = requests[requests.GetArrayLength() - 1];
        if (lastRequest is { } r && Num(r, "hit_rate") is { } hit)
            items.Add(("Expert cache hit rate", $"{hit * 100:0.0}%", "last request"));
        if (root.TryGetProperty("engine", out var engine) && Num(engine, "expert_slots") is { } slots && Num(engine, "experts") is { } experts)
            items.Add(("Experts cached on GPU", $"{slots:N0} / {experts:N0}", Num(engine, "expert_cache_mib") is { } mib ? $"{mib / 1024:0.0} GB cache" : ""));
        if (lastRequest is { } q)
        {
            if (Num(q, "pcie_share") is { } pcie)
                items.Add(("PCIe share", $"{pcie * 100:0}%", "of last request's time"));
            if (Num(q, "file_mb") is { } fileMb)
                items.Add(("Read from disk", $"{fileMb / 1024:0.0} GB", $"last request · {Num(q, "file_blobs") ?? 0:N0} file reads"));
        }
        if (root.TryGetProperty("totals", out var totals) && Num(totals, "drafts_offered") is { } offered && offered > 0 &&
            Num(totals, "drafts_accepted") is { } taken)
            items.Add(("DFlash2 accepted", $"{100 * taken / offered:0}%", $"{taken:N0} of {offered:N0} since load"));
        return items.Count > 0 ? new EngineDetails("Strata", items, DateTime.Now) : null;
    }

    private static double? Num(JsonElement e, string name) =>
        e.ValueKind == JsonValueKind.Object && e.TryGetProperty(name, out var v) && v.ValueKind == JsonValueKind.Number ? v.GetDouble() : null;

    public void Dispose()
    {
        timer.Dispose();
        stopping.Cancel();
    }
}

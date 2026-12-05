using System.Diagnostics;
using System.IO;
using System.Net;
using System.Net.Http;
using System.Net.NetworkInformation;
using System.Text.Json;

namespace InferenceLab;

internal sealed class EngineSession : IDisposable
{
    private static readonly HttpClient Http = new(new SocketsHttpHandler { UseProxy = false })
    {
        Timeout = TimeSpan.FromSeconds(3),
    };

    private readonly EngineProcess engine;
    private readonly Profile profile;
    private readonly int enginePort;
    // Strata's server lists the model before its engine has loaded; /health says "loaded".
    private readonly bool strata;

    // Per-request statistics (null when "requestMonitor" is off) and hardware sampling for the Monitor window.
    internal RequestMonitor? Requests { get; }
    internal HardwareMonitor Hardware { get; }
    // The engine's own statistics (KV cache, expert cache, drafting), polled on its internal port.
    internal EngineStats? EngineStats { get; }

    private EngineSession(EngineProcess engine, Profile profile, SystemProfile system, int enginePort, RequestMonitor? requests, string runDirectory)
    {
        this.engine = engine;
        this.profile = profile;
        this.enginePort = enginePort;
        strata = profile.UsesStrata(system);
        Requests = requests;
        Hardware = new HardwareMonitor(engine, Path.Combine(runDirectory, "hardware.csv"));
        EngineStats = EngineStats.Start(profile, system, enginePort);
    }

    internal static string CreateRunDirectory(Profile profile, SystemProfile system)
    {
        var local = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
        var directory = Path.Combine(local, "InferenceLab", "Runs", $"{DateTime.Now:yyyyMMdd-HHmmss-fff}-{system.Id}-{profile.Id}");
        Directory.CreateDirectory(directory);
        return directory;
    }

    internal static EngineSession Start(string labDirectory, SystemProfile system, Profile profile, int context,
        ThinkingLevel thinking, string runDirectory)
    {
        var monitored = SystemProfile.RequestMonitorEnabled;
        var enginePort = monitored ? RequestMonitor.EnginePort : RequestMonitor.PublicPort;
        foreach (var port in monitored ? new[] { RequestMonitor.PublicPort, enginePort } : new[] { enginePort })
            if (IsPortListening(port))
                throw new InvalidOperationException($"Port {port} is already in use. Close the server using it before starting a model.");

        var launch = profile.Prepare(labDirectory, system, context, thinking, runDirectory, enginePort);
        // Clients reach 8080 at once; until the engine listens they get a clear 503 instead of a refused connection.
        var requests = monitored ? RequestMonitor.Start(runDirectory) : null;
        try
        {
            return new(EngineProcess.Start(launch, Path.Combine(runDirectory, "server.log")), profile, system, enginePort, requests, runDirectory);
        }
        catch
        {
            requests?.Dispose();
            throw;
        }
    }

    internal async Task WaitForReadyAsync(CancellationToken cancellation)
    {
        var elapsed = Stopwatch.StartNew();
        while (elapsed.Elapsed < TimeSpan.FromMinutes(3))
        {
            cancellation.ThrowIfCancellationRequested();
            if (engine.Process.HasExited)
                throw new InvalidOperationException($"The engine exited during startup (code {engine.Process.ExitCode}).");

            try
            {
                using var response = await Http.GetAsync($"http://127.0.0.1:{enginePort}/v1/models", cancellation).ConfigureAwait(false);
                if (response.IsSuccessStatusCode)
                {
                    using var stream = await response.Content.ReadAsStreamAsync(cancellation).ConfigureAwait(false);
                    using var models = await JsonDocument.ParseAsync(stream, cancellationToken: cancellation).ConfigureAwait(false);
                    if (models.RootElement.TryGetProperty("data", out var data) && data.ValueKind == JsonValueKind.Array &&
                        data.EnumerateArray().Any(HasExpectedModel) && (!strata || await StrataLoadedAsync(cancellation).ConfigureAwait(false)))
                        return;
                }
            }
            catch (HttpRequestException) { }
            catch (TaskCanceledException) when (!cancellation.IsCancellationRequested) { }
            catch (JsonException) { }
            await Task.Delay(850, cancellation).ConfigureAwait(false);
        }
        throw new TimeoutException("The engine did not become ready within three minutes.");
    }

    // One request straight to the engine port (never through the 8080 pass-through, so it is not listed as a request)
    // to page the model in from the SSD before the first real request. Best effort: a failure only means a slower start.
    internal async Task WarmUpAsync(string prompt, int maxTokens, CancellationToken cancellation)
    {
        var body = JsonSerializer.Serialize(new
        {
            model = profile.ModelId,
            messages = new[] { new { role = "user", content = prompt } },
            max_tokens = maxTokens,
            stream = false,
        });
        try
        {
            using var timeout = CancellationTokenSource.CreateLinkedTokenSource(cancellation);
            timeout.CancelAfter(TimeSpan.FromMinutes(3));
            using var content = new StringContent(body, System.Text.Encoding.UTF8, "application/json");
            using var request = new HttpRequestMessage(HttpMethod.Post, $"http://127.0.0.1:{enginePort}/v1/chat/completions") { Content = content };
            using var response = await WarmUpHttp.SendAsync(request, timeout.Token).ConfigureAwait(false);
        }
        catch (Exception) when (!cancellation.IsCancellationRequested) { }
    }

    private static readonly HttpClient WarmUpHttp = new(new SocketsHttpHandler { UseProxy = false }) { Timeout = Timeout.InfiniteTimeSpan };

    private async Task<bool> StrataLoadedAsync(CancellationToken cancellation)
    {
        using var response = await Http.GetAsync($"http://127.0.0.1:{enginePort}/health", cancellation).ConfigureAwait(false);
        if (!response.IsSuccessStatusCode)
            return false;
        using var stream = await response.Content.ReadAsStreamAsync(cancellation).ConfigureAwait(false);
        using var health = await JsonDocument.ParseAsync(stream, cancellationToken: cancellation).ConfigureAwait(false);
        // A server without the field (older Strata) is taken as loaded, as before.
        return !health.RootElement.TryGetProperty("loaded", out var loaded) || loaded.ValueKind != JsonValueKind.False;
    }

    private bool HasExpectedModel(JsonElement entry) =>
        entry.ValueKind == JsonValueKind.Object && entry.TryGetProperty("id", out var id) && id.ValueKind == JsonValueKind.String &&
        id.GetString()!.Contains(profile.ModelId, StringComparison.OrdinalIgnoreCase);

    internal Task WaitForExitAsync(CancellationToken cancellation) =>
        engine.Process.WaitForExitAsync(cancellation);

    internal async Task StopAsync()
    {
        EngineStats?.Dispose();
        Hardware.Dispose();
        Requests?.Dispose();
        await Task.Run(() => engine.StopAsync()).ConfigureAwait(false);
        var elapsed = Stopwatch.StartNew();
        foreach (var port in new[] { RequestMonitor.PublicPort, enginePort }.Distinct())
            while (IsPortListening(port))
            {
                if (elapsed.Elapsed >= TimeSpan.FromSeconds(3))
                    throw new InvalidOperationException($"The engine exited, but port {port} is still in use.");
                await Task.Delay(100).ConfigureAwait(false);
            }
    }

    // A connection in TIME_WAIT does not occupy the listener. Only inspect live listeners.
    private static bool IsPortListening(int port) => IPGlobalProperties.GetIPGlobalProperties().GetActiveTcpListeners().Any(endpoint =>
        endpoint.Port == port && (endpoint.Address.Equals(IPAddress.Loopback) || endpoint.Address.Equals(IPAddress.Any) ||
                                  endpoint.Address.Equals(IPAddress.IPv6Any)));

    public void Dispose()
    {
        EngineStats?.Dispose();
        Hardware.Dispose();
        Requests?.Dispose();
        engine.Dispose();
    }
}

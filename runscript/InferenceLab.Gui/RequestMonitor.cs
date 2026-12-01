using System.Collections.Concurrent;
using System.Diagnostics;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Text;
using System.Text.Json;

namespace InferenceLab;

// Listens on the public API port and copies every byte to and from the engine on its internal port, unchanged.
// While copying it follows the HTTP framing to time each generation request. Observation never blocks or alters
// the copy: if anything about a connection is unexpected, that connection is simply no longer observed.
internal sealed class RequestMonitor : IDisposable
{
    internal const int PublicPort = 8080;
    internal const int EnginePort = 18181;
    private const int HistorySize = 50;
    private const int MaxBody = 32 * 1024 * 1024;
    private static readonly string[] TrackedPaths =
        ["/chat/completions", "/v1/completions", "/completion", "/completions", "/v1/messages", "/v1/responses"];

    private readonly TcpListener listener;
    private readonly string? logPath;
    private readonly CancellationTokenSource stopping = new();
    private readonly ConcurrentDictionary<Socket, byte> sockets = new();
    private readonly object gate = new();
    private readonly List<RequestRecord> active = [];
    private readonly LinkedList<RequestRecord> recent = new();
    private int nextId;
    private int requests, failed, largestPrompt;
    private long promptTokens, outputTokens;
    private double decodeSum;
    private int decodeCount;
    private double? bestDecode;

    private RequestMonitor(string? runDirectory)
    {
        logPath = runDirectory == null ? null : Path.Combine(runDirectory, "requests.jsonl");
        listener = new TcpListener(IPAddress.Loopback, PublicPort) { ExclusiveAddressUse = true };
        listener.Start(64);
        _ = AcceptLoopAsync();
    }

    internal static RequestMonitor Start(string? runDirectory) => new(runDirectory);

    internal MonitorSnapshot Snapshot()
    {
        var now = Stopwatch.GetTimestamp();
        lock (gate)
        {
            return new MonitorSnapshot(
                active.Select(r => r.View(now)).ToList(),
                recent.Select(r => r.View(now)).ToList(),
                new SessionStats(requests, failed, promptTokens, outputTokens,
                    decodeCount > 0 ? decodeSum / decodeCount : null, bestDecode, largestPrompt));
        }
    }

    private async Task AcceptLoopAsync()
    {
        while (!stopping.IsCancellationRequested)
        {
            Socket client;
            try
            {
                client = await listener.AcceptSocketAsync(stopping.Token).ConfigureAwait(false);
            }
            catch (Exception) when (stopping.IsCancellationRequested)
            {
                return;
            }
            catch (SocketException)
            {
                continue;
            }
            _ = Task.Run(() => HandleAsync(client));
        }
    }

    private async Task HandleAsync(Socket client)
    {
        client.NoDelay = true;
        sockets[client] = 0;
        var engine = new Socket(AddressFamily.InterNetwork, SocketType.Stream, ProtocolType.Tcp) { NoDelay = true };
        sockets[engine] = 0;
        var sniffer = new ConnectionSniffer(this);
        try
        {
            try
            {
                await engine.ConnectAsync(new IPEndPoint(IPAddress.Loopback, EnginePort), stopping.Token).ConfigureAwait(false);
            }
            catch (SocketException)
            {
                await SendUnavailableAsync(client).ConfigureAwait(false);
                return;
            }

            var upstream = PumpAsync(client, engine, sniffer.Request);
            var downstream = PumpAsync(engine, client, sniffer.Response);
            // When either side fails outright, close both so the other copy ends too.
            if (await Task.WhenAny(upstream, downstream).ConfigureAwait(false) is { IsFaulted: true })
                CloseBoth(client, engine);
            await Task.WhenAll(upstream.ContinueWith(_ => { }), downstream.ContinueWith(_ => { })).ConfigureAwait(false);
        }
        catch (Exception) { }
        finally
        {
            sniffer.Closed();
            CloseBoth(client, engine);
            sockets.TryRemove(client, out _);
            sockets.TryRemove(engine, out _);
        }
    }

    private async Task PumpAsync(Socket from, Socket to, Action<byte[], int, int> observe)
    {
        var buffer = new byte[64 * 1024];
        while (true)
        {
            var read = await from.ReceiveAsync(buffer, SocketFlags.None, stopping.Token).ConfigureAwait(false);
            if (read == 0)
            {
                try { to.Shutdown(SocketShutdown.Send); } catch (Exception) { }
                return;
            }
            var sent = 0;
            while (sent < read)
                sent += await to.SendAsync(buffer.AsMemory(sent, read - sent), SocketFlags.None, stopping.Token).ConfigureAwait(false);
            observe(buffer, 0, read);
        }
    }

    private static async Task SendUnavailableAsync(Socket client)
    {
        const string body = "{\"error\":{\"message\":\"InferenceLab: no model is running yet. Start one in the launcher.\",\"type\":\"unavailable\"}}";
        var response = Encoding.ASCII.GetBytes(
            $"HTTP/1.1 503 Service Unavailable\r\nContent-Type: application/json\r\nContent-Length: {body.Length}\r\nConnection: close\r\n\r\n{body}");
        try
        {
            await client.SendAsync(response, SocketFlags.None).ConfigureAwait(false);
            client.Shutdown(SocketShutdown.Send);
            var drain = new byte[4096];
            using var timeout = new CancellationTokenSource(TimeSpan.FromSeconds(1));
            while (await client.ReceiveAsync(drain, SocketFlags.None, timeout.Token).ConfigureAwait(false) > 0) { }
        }
        catch (Exception) { }
    }

    private static void CloseBoth(Socket a, Socket b)
    {
        a.Dispose();
        b.Dispose();
    }

    private RequestRecord Begin(string path)
    {
        lock (gate)
            return new RequestRecord { Id = ++nextId, Path = path, Tracked = true };
    }

    private void Activate(RequestRecord record)
    {
        lock (gate)
        {
            record.StartTicks = Stopwatch.GetTimestamp();
            active.Add(record);
        }
    }

    private void Update(Action action)
    {
        lock (gate)
            action();
    }

    private void Complete(RequestRecord record, bool aborted)
    {
        RequestView view;
        lock (gate)
        {
            if (record.Done)
                return;
            if (aborted)
                record.Abort();
            record.Done = true;
            record.EndTicks = Stopwatch.GetTimestamp();
            active.Remove(record);
            recent.AddFirst(record);
            while (recent.Count > HistorySize)
                recent.RemoveLast();
            view = record.View(record.EndTicks);
            if (record.Status is >= 200 and < 300 && view.OutputTokens > 0 && !aborted)
            {
                requests++;
                outputTokens += view.OutputTokens;
                if (view.PromptTokens is { } prompt)
                {
                    promptTokens += Math.Max(0, prompt - (view.CachedTokens ?? 0));
                    largestPrompt = Math.Max(largestPrompt, prompt + view.OutputTokens);
                }
                if (view.DecodeTps is { } decode && view.Stream | record.EngineDecodeTps != null)
                {
                    decodeSum += decode;
                    decodeCount++;
                    bestDecode = Math.Max(bestDecode ?? 0, decode);
                }
            }
            else
                failed++;
        }
        Log(view);
    }

    private void Log(RequestView view)
    {
        if (logPath == null)
            return;
        var line = JsonSerializer.Serialize(new
        {
            id = view.Id, started = view.Started.ToString("O"), path = view.Path, model = view.Model, stream = view.Stream,
            status = view.Status, seconds = Math.Round(view.Seconds, 3), promptTokens = view.PromptTokens,
            cachedTokens = view.CachedTokens, ttft = view.TimeToFirstToken is { } t ? Math.Round(t, 3) : (double?)null,
            prefillTps = view.PrefillTps is { } p ? Math.Round(p, 1) : (double?)null, thinkingTokens = view.ThinkingTokens,
            answerTokens = view.AnswerTokens, decodeTps = view.DecodeTps is { } d ? Math.Round(d, 2) : (double?)null,
            draftAcceptance = view.DraftAcceptance is { } a ? Math.Round(a, 1) : (double?)null, finish = view.FinishReason,
        });
        try
        {
            lock (logPath)
                File.AppendAllText(logPath, line + "\n");
        }
        catch (IOException) { }
    }

    public void Dispose()
    {
        stopping.Cancel();
        listener.Stop();
        foreach (var socket in sockets.Keys)
            socket.Dispose();
        lock (gate)
            foreach (var record in active.ToList())
                Complete(record, true);
    }

    // Matches requests to responses in order (HTTP/1.1 answers in order on one connection) and reads each response.
    private sealed class ConnectionSniffer
    {
        private readonly RequestMonitor monitor;
        private readonly HttpStreamParser requestParser;
        private readonly HttpStreamParser responseParser;
        private readonly Queue<(string Method, RequestRecord? Record)> pending = new();
        private bool broken;

        // Request being received.
        private string requestMethod = "";
        private RequestRecord? incoming;
        private MemoryStream? requestBody;

        // Response being sent back.
        private string responseMethod = "";
        private RequestRecord? outgoing;
        private bool eventStream;
        private MemoryStream? responseBody;
        private readonly Decoder decoder = Encoding.UTF8.GetDecoder();
        private readonly StringBuilder lineText = new();
        private char[] chars = new char[16 * 1024];

        internal ConnectionSniffer(RequestMonitor monitor)
        {
            this.monitor = monitor;
            requestParser = new HttpStreamParser(false, OnRequestHead, OnRequestBody, OnRequestEnd);
            responseParser = new HttpStreamParser(true, OnResponseHead, OnResponseBody, OnResponseEnd)
            {
                NoBody = _ => responseMethod == "HEAD",
            };
        }

        internal void Request(byte[] buffer, int offset, int count) => Feed(requestParser, buffer, offset, count);

        internal void Response(byte[] buffer, int offset, int count) => Feed(responseParser, buffer, offset, count);

        private void Feed(HttpStreamParser parser, byte[] buffer, int offset, int count)
        {
            lock (this)
            {
                if (broken)
                    return;
                try
                {
                    parser.Feed(buffer, offset, count);
                }
                catch (Exception)
                {
                    StopObserving();
                }
            }
        }

        internal void Closed()
        {
            lock (this)
            {
                if (!broken)
                {
                    try { responseParser.Close(); } catch (Exception) { }
                }
                StopObserving();
            }
        }

        // Anything still open on this connection did not finish normally.
        private void StopObserving()
        {
            broken = true;
            if (outgoing != null)
                monitor.Complete(outgoing, true);
            outgoing = null;
            foreach (var (_, record) in pending)
                if (record != null)
                    monitor.Complete(record, true);
            pending.Clear();
            incoming = null;
        }

        private void OnRequestHead(HttpHead head)
        {
            requestMethod = head.Method;
            var path = head.Target.Split('?', 2)[0];
            incoming = null;
            requestBody = null;
            if (requestMethod == "POST" && TrackedPaths.Any(p => path.EndsWith(p, StringComparison.OrdinalIgnoreCase)))
            {
                incoming = monitor.Begin(path);
                requestBody = new MemoryStream();
            }
        }

        private void OnRequestBody(byte[] buffer, int offset, int count)
        {
            if (requestBody == null)
                return;
            if (requestBody.Length + count > MaxBody)
                requestBody = null; // Too big to read; the request is still timed.
            else
                requestBody.Write(buffer, offset, count);
        }

        private void OnRequestEnd()
        {
            if (incoming != null)
            {
                if (requestBody is { Length: > 0 })
                {
                    try
                    {
                        using var json = JsonDocument.Parse(requestBody.GetBuffer().AsMemory(0, (int)requestBody.Length));
                        var root = json.RootElement;
                        if (root.TryGetProperty("model", out var model) && model.ValueKind == JsonValueKind.String)
                            incoming.Model = model.GetString();
                        incoming.Stream = root.TryGetProperty("stream", out var stream) && stream.ValueKind == JsonValueKind.True;
                    }
                    catch (JsonException) { }
                }
                monitor.Activate(incoming);
            }
            pending.Enqueue((requestMethod, incoming));
            incoming = null;
            requestBody = null;
        }

        private void OnResponseHead(HttpHead head)
        {
            if (head.Status is >= 100 and < 200)
                return;
            if (pending.Count == 0)
                throw new InvalidDataException("A response arrived with no request waiting.");
            (responseMethod, outgoing) = pending.Dequeue();
            eventStream = head.Header("Content-Type")?.Contains("text/event-stream", StringComparison.OrdinalIgnoreCase) == true;
            responseBody = outgoing != null && !eventStream ? new MemoryStream() : null;
            decoder.Reset();
            lineText.Clear();
            if (outgoing is { } record)
                monitor.Update(() =>
                {
                    record.Status = head.Status;
                    record.Stream |= eventStream;
                });
        }

        private void OnResponseBody(byte[] buffer, int offset, int count)
        {
            if (outgoing == null)
                return;
            if (!eventStream)
            {
                if (responseBody != null && responseBody.Length + count <= MaxBody)
                    responseBody.Write(buffer, offset, count);
                else
                    responseBody = null;
                return;
            }

            var now = Stopwatch.GetTimestamp();
            if (chars.Length < count)
                chars = new char[count];
            var decoded = decoder.GetChars(buffer, offset, count, chars, 0);
            for (var i = 0; i < decoded; i++)
            {
                var c = chars[i];
                if (c != '\n')
                {
                    lineText.Append(c);
                    continue;
                }
                var line = lineText.ToString().TrimEnd('\r');
                lineText.Clear();
                if (!line.StartsWith("data:", StringComparison.Ordinal))
                    continue;
                var data = line.AsMemory(5).Trim();
                if (data.Length == 0 || data.Span.SequenceEqual("[DONE]".AsSpan()))
                    continue;
                ApplyJson(Encoding.UTF8.GetBytes(data.ToArray()), now, false);
            }
            if (lineText.Length > MaxBody / 4)
                throw new InvalidDataException("Event line too long to observe.");
        }

        private void OnResponseEnd()
        {
            if (outgoing == null)
                return;
            if (responseBody is { Length: > 0 })
                ApplyJson(responseBody.ToArray(), Stopwatch.GetTimestamp(), true);
            monitor.Complete(outgoing, false);
            outgoing = null;
            responseBody = null;
        }

        private void ApplyJson(byte[] json, long now, bool whole)
        {
            var record = outgoing!;
            try
            {
                using var document = JsonDocument.Parse(json);
                var root = document.RootElement;
                monitor.Update(() => record.Apply(root, now, whole));
            }
            catch (JsonException) { } // Not JSON (an error page, a keep-alive comment): nothing to read.
        }
    }
}

internal sealed record SessionStats(int Requests, int Failed, long PromptTokens, long OutputTokens, double? AverageDecode,
    double? BestDecode, int LargestContext);

internal sealed record MonitorSnapshot(IReadOnlyList<RequestView> Active, IReadOnlyList<RequestView> Recent, SessionStats Stats);

using System.IO;
using System.Text;

namespace InferenceLab;

internal sealed record HttpHead(string StartLine, IReadOnlyDictionary<string, string> Headers)
{
    internal string Method => StartLine.Split(' ', 3)[0];
    internal string Target => StartLine.Split(' ', 3) is { Length: > 1 } parts ? parts[1] : "";
    internal int Status => StartLine.Split(' ', 3) is { Length: > 1 } parts && int.TryParse(parts[1], out var code) ? code : 0;
    internal string? Header(string name) => Headers.TryGetValue(name, out var value) ? value : null;
}

// Follows HTTP/1.1 message boundaries in a byte stream that is being copied elsewhere, so the pass-through can
// observe requests and responses without changing them. It only reads; any surprise throws and the caller stops
// observing that connection while the copy carries on.
internal sealed class HttpStreamParser(bool isResponse, Action<HttpHead> onHead, Action<byte[], int, int> onBody, Action onEnd)
{
    private enum State { Head, Length, ChunkSize, ChunkData, ChunkDataEnd, Trailer, UntilClose }

    private const int MaxHead = 64 * 1024;
    private readonly List<byte> line = new();
    private State state = State.Head;
    private long remaining;
    private Func<HttpHead, bool>? noBody;

    // Responses to HEAD requests and 1xx/204/304 carry no body even when they announce a length.
    internal Func<HttpHead, bool> NoBody { set => noBody = value; }

    internal void Feed(byte[] buffer, int offset, int count)
    {
        var i = offset;
        var end = offset + count;
        while (i < end)
        {
            switch (state)
            {
                case State.Head:
                    i = ReadHead(buffer, i, end);
                    break;
                case State.Length:
                {
                    var take = (int)Math.Min(remaining, end - i);
                    onBody(buffer, i, take);
                    i += take;
                    remaining -= take;
                    if (remaining == 0)
                        Finish();
                    break;
                }
                case State.ChunkSize:
                    if (ReadLine(buffer, ref i, end) is { } sizeLine)
                    {
                        var hex = sizeLine.Split(';')[0].Trim();
                        remaining = Convert.ToInt64(hex, 16);
                        state = remaining == 0 ? State.Trailer : State.ChunkData;
                    }
                    break;
                case State.ChunkData:
                {
                    var take = (int)Math.Min(remaining, end - i);
                    onBody(buffer, i, take);
                    i += take;
                    remaining -= take;
                    if (remaining == 0)
                        state = State.ChunkDataEnd;
                    break;
                }
                case State.ChunkDataEnd:
                    if (ReadLine(buffer, ref i, end) != null)
                        state = State.ChunkSize;
                    break;
                case State.Trailer:
                    if (ReadLine(buffer, ref i, end) is { } trailer && trailer.Length == 0)
                        Finish();
                    break;
                case State.UntilClose:
                    onBody(buffer, i, end - i);
                    i = end;
                    break;
            }
        }
    }

    // The connection closed: a response without a length ends here.
    internal void Close()
    {
        if (state == State.UntilClose)
            Finish();
    }

    private int ReadHead(byte[] buffer, int i, int end)
    {
        while (i < end)
        {
            line.Add(buffer[i++]);
            var n = line.Count;
            if (n >= 4 && line[n - 4] == '\r' && line[n - 3] == '\n' && line[n - 2] == '\r' && line[n - 1] == '\n')
            {
                var text = Encoding.ASCII.GetString(line.ToArray(), 0, n - 4);
                line.Clear();
                StartBody(ParseHead(text));
                return i;
            }
            if (n > MaxHead)
                throw new InvalidDataException("HTTP head too large to observe");
        }
        return i;
    }

    private static HttpHead ParseHead(string text)
    {
        var lines = text.Split("\r\n");
        var headers = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
        foreach (var header in lines.Skip(1))
        {
            var colon = header.IndexOf(':');
            if (colon > 0)
                headers[header[..colon].Trim()] = header[(colon + 1)..].Trim();
        }
        return new HttpHead(lines[0], headers);
    }

    private void StartBody(HttpHead head)
    {
        onHead(head);
        if (isResponse && (head.Status is >= 100 and < 200 or 204 or 304 || noBody?.Invoke(head) == true))
        {
            // An interim 1xx answer is followed by the real response to the same request.
            if (head.Status is >= 100 and < 200)
                state = State.Head;
            else
                Finish();
            return;
        }
        if (head.Header("Transfer-Encoding")?.Contains("chunked", StringComparison.OrdinalIgnoreCase) == true)
            state = State.ChunkSize;
        else if (long.TryParse(head.Header("Content-Length"), out var length))
        {
            remaining = length;
            if (length == 0)
                Finish();
            else
                state = State.Length;
        }
        else if (isResponse)
            state = State.UntilClose;
        else
            Finish();
    }

    private string? ReadLine(byte[] buffer, ref int i, int end)
    {
        while (i < end)
        {
            var b = buffer[i++];
            if (b == '\n')
            {
                var text = Encoding.ASCII.GetString(line.ToArray()).TrimEnd('\r');
                line.Clear();
                return text;
            }
            line.Add(b);
            if (line.Count > 8192)
                throw new InvalidDataException("HTTP chunk line too long");
        }
        return null;
    }

    private void Finish()
    {
        state = State.Head;
        onEnd();
    }
}

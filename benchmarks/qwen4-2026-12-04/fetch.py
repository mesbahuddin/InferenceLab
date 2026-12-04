"""Resumable parallel download with SHA-256 check (2026-12-04).

Hugging Face throttled a single connection to about 1.3 MB/s while four range requests together reached 32 MB/s,
so this splits each file into 64 MiB chunks fetched over several connections. Progress is kept in <file>.part.done
(one finished chunk index per line), so re-running resumes. The file is moved into place only after its SHA-256
matches.

Usage: python fetch.py <url> <path> <sha256> [connections]
"""
import hashlib
import os
import sys
import threading
import time
import urllib.request
from pathlib import Path

CHUNK = 64 * 1024 * 1024


def size_of(url):
    req = urllib.request.Request(url, method="HEAD")
    with urllib.request.urlopen(req, timeout=60) as r:
        return int(r.headers["Content-Length"])


def fetch(url, path, sha, connections=8):
    path = Path(path)
    if path.exists():
        print(f"have {path}", flush=True)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    part, done_file = Path(f"{path}.part"), Path(f"{path}.part.done")
    total = size_of(url)
    if not part.exists() or part.stat().st_size != total:
        with open(part, "wb") as f:
            f.truncate(total)
        done_file.unlink(missing_ok=True)
    done = set(int(x) for x in done_file.read_text().split()) if done_file.exists() else set()
    todo = [i for i in range((total + CHUNK - 1) // CHUNK) if i not in done]
    lock, got, start = threading.Lock(), [0], time.time()
    print(f"{path.name}: {total / 1e9:.2f} GB, {len(todo)} of {(total + CHUNK - 1) // CHUNK} chunks to fetch", flush=True)

    def worker():
        while True:
            with lock:
                if not todo:
                    return
                i = todo.pop(0)
            lo, hi = i * CHUNK, min(total, (i + 1) * CHUNK) - 1
            for attempt in range(10):
                try:
                    req = urllib.request.Request(url, headers={"Range": f"bytes={lo}-{hi}"})
                    with urllib.request.urlopen(req, timeout=120) as r:
                        data = r.read()
                    if len(data) != hi - lo + 1:
                        raise IOError(f"short chunk {i}: {len(data)}")
                    with open(part, "r+b") as f:
                        f.seek(lo)
                        f.write(data)
                    with lock:
                        with open(done_file, "a") as d:
                            d.write(f"{i}\n")
                        got[0] += len(data)
                    break
                except Exception as e:
                    print(f"  chunk {i} attempt {attempt}: {e}", flush=True)
                    time.sleep(5 * (attempt + 1))
            else:
                raise RuntimeError(f"chunk {i} failed")

    def report():
        while any(t.is_alive() for t in threads):
            time.sleep(60)
            el = time.time() - start
            print(f"  {path.name}: {got[0] / 1e9:.1f} GB this run, {got[0] / 1e6 / el:.1f} MB/s", flush=True)

    threads = [threading.Thread(target=worker) for _ in range(connections)]
    for t in threads:
        t.start()
    threading.Thread(target=report, daemon=True).start()
    for t in threads:
        t.join()
    if len(done_file.read_text().split()) < (total + CHUNK - 1) // CHUNK:
        raise RuntimeError("not all chunks finished; re-run to resume")
    h = hashlib.sha256()
    with open(part, "rb") as f:
        while b := f.read(16 * 1024 * 1024):
            h.update(b)
    if h.hexdigest() != sha:
        raise RuntimeError(f"SHA-256 mismatch for {part}: {h.hexdigest()}")
    os.replace(part, path)
    done_file.unlink()
    print(f"OK {path} {total} in {(time.time() - start) / 60:.1f} min", flush=True)


if __name__ == "__main__":
    fetch(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 8)

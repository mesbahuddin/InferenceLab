<!-- thinking -->
The user wants a complete Python module implementing a thread-safe LRU cache with:
- get method
- put method
- per-entry TTL expiry
- stats() method
- unittest test class covering eviction, expiry, and concurrency

Output only the code. No markdown fences? They said "Output only the code." So output raw code. I'll write a module with class LRUCache and a test class.

Design: use OrderedDict, lock (threading.Lock or RLock), time.time for expiry. Track stats: hits, misses, evictions, expirations, puts, current size. Per-entry TTL: each entry stores (value, expires_at). get checks expiry; on expired, remove and count expiration, treat as miss. put inserts/updates, set TTL; TTL None means no expiry? Allow ttl param optional. Eviction when capacity exceeded: popitem from front.

Thread-safety: use a single lock; operations atomic. stats() returns dict under lock.

Tests:
- eviction: capacity 2, put a,b,c, get a -> miss, b present.
- expiry: put with ttl=0.1, sleep, get returns default, stats expirations.
- concurrency: many threads doing puts/gets, verify no exceptions, size <= capacity, hits+misses consistent? Use capacity, threads doing put with unique keys, then stats count.

Write code.

Test for concurrency: e.g., 8 threads x 200 iterations putting random/sequential keys with small TTL None; assert cache.size <= capacity and stats puts == total. Also get thread-safety.

Let me write clean code.

stats returns dict: hits, misses, evictions, expirations, puts, size, capacity.

Implementation details: OrderedDict keyed, move_to_end on access (LRU: most recently used at end). On get: lock, look up; if missing or expired: expired -> delete, expirations++, misses++; return default. If hit: move_to_end, hits++.

put: lock, if exists update value and expiry, move_to_end, puts++? Count puts as total inserts/updates. Simpler: puts increments each put call. If exists, maybe count update? Keep it simple.

Capacity check after insertion: while len > capacity: popitem(last=False), evictions++.

expired entries should not count toward capacity? Could lazily remove on get and on put sweep. Maybe also lazily remove expired in put to free space. Simplest: in put, before capacity enforcement, sweep expired entries? That's O(n). Could do it to keep size accurate-ish. Or lazily delete on access only; size may include expired entries. Better: in get and in stats and in put, purge expired entries opportunistically. I'll add _purge_expired(now) called under lock in get/put/stats - but get touching entry also fine. That ensures size reflects non-expired.

Actually stats() purging could count expirations as they're found. Hmm, expirations count should increment when removed due to expiry. Purge counts them. Fine.

Edge: ttl None means never expires.

Write the code now.

```python
"""Thread-safe LRU cache module."""

from __future__ import annotations

import threading
import time
from collections import OrderedDict
from typing import Any, Dict, Optional


class LRUCache:
    def __init__(self, capacity: int):
        if capacity < 1:
            raise ValueError("capacity must be >= 1")
        self._capacity = capacity
        self._data: OrderedDict[Any, tuple] = OrderedDict()
        self._lock = threading.RLock()
        self._hits = 0
        self._misses = 0
        self._evictions = 0
        self._expirations = 0
        self._puts = 0

    def get(self, key, default=None):
        with self._lock:
            now = time.monotonic()
            self._purge_expired(now)
            entry = self._data.get(key)
            if entry is None:
                self._misses += 1
                return default
            self._data.move_to_end(key)
            self._hits += 1
            return entry[0]

    def put(self, key, value, ttl=None):
        with self._lock:
            now = time.monotonic()
            self._purge_expired(now)
            expires_at = None if ttl is None else now + ttl
            self._data[key] = (value, expires_at)
            self._data.move_to_end(key)
            if self._data.get(key): # it's there
                pass
            self._puts += 1
            while len(self._data) > self._capacity:
                self._data.popitem(last=False)
                self._evictions += 1
            return value

    def stats(self):
        with self._lock:
            self._purge_expired(time.monotonic())
            return {...}

    def _purge_expired(self, now):
        expired = [k for k, (_, exp) in self._data.items() if exp is not None and exp <= now]
        for k in expired:
            del self._data[k]
            self._expirations += 1
```

Wait: in get, purge_expired runs before looking up; if key's entry expired, it's removed and then miss counts once. Good. In put, we purge before inserting, updating size.

Note: purge_expired on every get/put iterates all entries O(n). Acceptable.

Also need size maybe. stats returns size, capacity.

Tests:

```python
import unittest
from unittest import mock

class TestLRUCache(unittest.TestCase):
    def test_eviction_lru_order(self):
        cache = LRUCache(2)
        cache.put('a', 1); cache.put('b', 2)
        cache.get('a')  # a now most-recently-used
        cache.put('c', 3)  # evicts b
        self.assertIsNone(cache.get('b'))
        self.assertEqual(cache.get('a'), 1)
        self.assertEqual(cache.get('c'), 3)

    def test_overwrite_existing_key(self):
        cache = LRUCache(2)
        cache.put('a', 1)
        cache.put('a', 2)
        self.assertEqual(cache.get('a'), 2)
        self.assertEqual(cache.stats()['size'], 1)

    def test_expiry(self):
        cache = LRUCache(10)
        cache.put('x', 1, ttl=0.05)
        self.assertEqual(cache.get('x'), 1)
        time.sleep(0.1)
        self.assertIsNone(cache.get('x'))
        self.assertGreaterEqual(cache.stats()['expirations'], 1)

    def test_no_ttl_persists(self):
        cache = LRUCache(2)
        cache.put('x', 1)
        time.sleep(0.05)
        self.assertEqual(cache.get('x'), 1)

    def test_get_miss_default(self):
        cache = LRUCache(2)
        self.assertEqual(cache.get('nope', 'd'), 'd')

    def test_concurrency(self):
        capacity = 50
        cache = LRUCache(capacity)
        errors = []
        def worker(tid):
            try:
                for i in range(200):
                    cache.put((tid, i), i)
                    cache.get((tid, i))
                    cache.get('nonexistent')
            except Exception as e:
                errors.append(e)
        threads = [threading.Thread(target=worker, args=(t,)) for t in range(8)]
        for t in threads: t.start()
        for t in threads: t.join()
        self.assertEqual(errors, [])
        s = cache.stats()
        self.assertLessEqual(s['size'], capacity)
        self.assertEqual(s['puts'], 8*200)
```

Concurrency stats: each put is counted. threads = 8, iterations 200 -> puts = 1600. But purge... puts still incremented each put call; fine. hits+misses may not equal expected due to purge interplay? Actually get counts: every get increments either hit or miss (after purge). We don't need to assert totals beyondputs. Also maybe assert hits+misses == number of gets = 8*200*2? get called 2 times per iteration (once on the key, once nonexistent) = 3200 gets. Each increments hits+misses. assertEqual(s['hits']+s['misses'], 8*200*2)? Each get call does purge (expiration increments) then increments once. Yes: one hit or miss per get call, so total hits+misses == 3200. That's a strong invariant. Include it.

Careful: `time` import in test. Need `import time`.

Also default value on put - put returns value.

Namespace in stats: keys: capacity, size, hits, misses, puts, evictions, expirations.

Let me write final code.

<!-- answer -->
import threading
import time
import unittest
from collections import OrderedDict


class LRUCache:
    """Thread-safe least-recently-used cache with per-entry TTL.

    Args:
        capacity: Maximum number of entries retained (>= 1).
    """

    def __init__(self, capacity):
        if capacity < 1:
            raise ValueError("capacity must be >= 1")
        self._capacity = capacity
        self._data = OrderedDict()  # key -> (value, expires_at or None)
        self._lock = threading.RLock()
        self._hits = 0
        self._misses = 0
        self._puts = 0
        self._evictions = 0
        self._expirations = 0

    def get(self, key, default=None):
        with self._lock:
            self._purge_expired(time.monotonic())
            entry = self._data.get(key)
            if entry is None:
                self._misses += 1
                return default
            self._data.move_to_end(key)
            self._hits += 1
            return entry[0]

    def put(self, key, value, ttl=None):
        """Insert or update `key`. `ttl` is seconds until expiry; None means never."""
        with self._lock:
            now = time.monotonic()
            self._purge_expired(now)
            expires_at = None if ttl is None else now + ttl
            self._data[key] = (value, expires_at)
            self._data.move_to_end(key)
            self._puts += 1
            while len(self._data) > self._capacity:
                self._data.popitem(last=False)
                self._evictions += 1
            return value

    def stats(self):
        with self._lock:
            self._purge_expired(time.monotonic())
            return {
                "capacity": self._capacity,
                "size": len(self._data),
                "hits": self._hits,
                "misses": self._misses,
                "puts": self._puts,
                "evictions": self._evictions,
                "expirations": self._expirations,
            }

    def _purge_expired(self, now):
        dead = [k for k, (_, exp) in self._data.items()
                if exp is not None and exp <= now]
        for k in dead:
            del self._data[k]
            self._expirations += 1


class TestLRUCache(unittest.TestCase):
    def test_eviction_lru_order(self):
        cache = LRUCache(2)
        cache.put("a", 1)
        cache.put("b", 2)
        cache.get("a")          # mark "a" as most recently used
        cache.put("c", 3)       # evicts "b" (least recently used)
        self.assertIsNone(cache.get("b"))
        self.assertEqual(cache.get("a"), 1)
        self.assertEqual(cache.get("c"), 3)
        self.assertEqual(cache.stats()["evictions"], 1)

    def test_overwrite_same_key(self):
        cache = LRUCache(2)
        cache.put("a", 1)
        cache.put("a", 2)
        self.assertEqual(cache.get("a"), 2)
        self.assertEqual(cache.stats()["size"], 1)

    def test_ttl_expiry(self):
        cache = LRUCache(10)
        cache.put("x", 1, ttl=0.05)
        self.assertEqual(cache.get("x"), 1)
        time.sleep(0.1)
        self.assertIsNone(cache.get("x"))
        self.assertGreaterEqual(cache.stats()["expirations"], 1)

    def test_no_ttl_never_expires(self):
        cache = LRUCache(2)
        cache.put("x", 1)
        time.sleep(0.05)
        self.assertEqual(cache.get("x"), 1)

    def test_get_miss_default(self):
        cache = LRUCache(2)
        self.assertEqual(cache.get("missing", "default"), "default")
        self.assertEqual(cache.stats()["misses"], 1)

    def test_stats_counts_hits_and_misses(self):
        cache = LRUCache(2)
        cache.put("a", 1)
        cache.get("a")    # hit
        cache.get("b")    # miss
        s = cache.stats()
        self.assertEqual(s["hits"], 1)
        self.assertEqual(s["misses"], 1)
        self.assertEqual(s["puts"], 1)

    def test_concurrent_access(self):
        capacity = 50
        num_threads = 8
        iterations = 200
        cache = LRUCache(capacity)
        errors = []

        def worker(tid):
            try:
                for i in range(iterations):
                    cache.put((tid, i), i)
                    cache.get((tid, i))
                    cache.get((tid, i + 1))
            except Exception as e:
                errors.append(e)

        threads = [threading.Thread(target=worker, args=(t,))
                   for t in range(num_threads)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        self.assertEqual(errors, [])
        s = cache.stats()
        self.assertLessEqual(s["size"], capacity)
        self.assertEqual(s["puts"], num_threads * iterations)
        # Each get() must be accounted as exactly one hit or miss.
        self.assertEqual(s["hits"] + s["misses"], num_threads * iterations * 2)


if __name__ == "__main__":
    unittest.main()

<!-- thinking -->
The user wants a complete Python module with thread-safe LRU cache with get, put, per-entry TTL expiry, stats() method, and a unittest test class covering eviction, expiry, concurrency. Output only the code.

Need to be careful about correctness. Let's design:

```python
import threading
import time
from collections import OrderedDict

class LRUCache:
    def __init__(self, capacity=128, default_ttl=None):
        if capacity <= 0: raise ValueError
        self.capacity = capacity
        self.default_ttl = default_ttl
        self._data = OrderedDict()  # key -> (value, expires_at)
        self._lock = threading.RLock()
        self._stats = {"hits":0, "misses":0, "evictions":0, "expired":0, "puts":0}

    def get(self, key, default=None):
        with self._lock:
            item = self._data.get(key)
            if item is None:
                self._stats["misses"] += 1
                return default
            value, expires_at = item
            now = time.monotonic()
            if expires_at is not None and now >= expires_at:
                del self._data[key]
                self._stats["expired"] += 1
                self._stats["misses"] += 1
                return default
            self._data.move_to_end(key)
            self._stats["hits"] += 1
            return value

    def put(self, key, value, ttl=None):
        with self._lock:
            if ttl is None:
                ttl = self.default_ttl
            expires_at = time.monotonic() + ttl if ttl is not None else None
            if key in self._data:
                del self._data[key]
            self._data[key] = (value, expires_at)
            self._data.move_to_end(key)
            self._stats["puts"] += 1
            while len(self._data) > self.capacity:
                self._data.popitem(last=False)
                self._stats["evictions"] += 1
            return value

    def stats(self):
        with self._lock:
            # prune expired? Maybe count expired lazily. Keep simple: return copy with current size
            return {**self._stats, "size": len(self._data), "capacity": self.capacity}
```

Expiry test with small TTL and sleep. Concurrency test: many threads put/get, assert no exceptions and final size <= capacity and stats consistent-ish.

Also maybe `clear`. Keep concise. Output only code, no markdown? User says output only the code. Provide raw code block? "Output only the code" - likely raw code without prose. I can output a code block; that's still code. To be safe, output just the module code without fences? Raw code is fine. I'll output plain code.

Test class: test eviction (capacity 2, put 3, oldest evicted), test TTL expiry (ttl 0.05, sleep, get returns default, misses), test concurrency (e.g., 8 threads × 100 puts, capacity 50, assert size <= 50 and stats hits/misses >=0). Also stats method returns hits/misses.

Concurrency deterministic: use barrier to start threads simultaneously. Fine.

Expiry with time.monotonic; test uses 0.05 sleep — acceptable.

Ensure `get` on expired counts as miss. Eviction stats increments. Note: when put overwrites existing key, not counted as eviction (it's update). Good.

Concurrency race: stats increments under lock, fine.

Write final.

<!-- answer -->
import threading
import time
import unittest
from collections import OrderedDict


class LRUCache:
    def __init__(self, capacity=128, default_ttl=None):
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self.capacity = capacity
        self.default_ttl = default_ttl
        self._data = OrderedDict()
        self._lock = threading.RLock()
        self._stats = {"hits": 0, "misses": 0, "evictions": 0, "expired": 0, "puts": 0}

    def get(self, key, default=None):
        with self._lock:
            item = self._data.get(key)
            if item is None:
                self._stats["misses"] += 1
                return default
            value, expires_at = item
            if expires_at is not None and time.monotonic() >= expires_at:
                del self._data[key]
                self._stats["expired"] += 1
                self._stats["misses"] += 1
                return default
            self._data.move_to_end(key)
            self._stats["hits"] += 1
            return value

    def put(self, key, value, ttl=None):
        with self._lock:
            ttl = self.default_ttl if ttl is None else ttl
            expires_at = time.monotonic() + ttl if ttl is not None else None
            if key in self._data:
                del self._data[key]
            self._data[key] = (value, expires_at)
            self._data.move_to_end(key)
            self._stats["puts"] += 1
            while len(self._data) > self.capacity:
                self._data.popitem(last=False)
                self._stats["evictions"] += 1
            return value

    def stats(self):
        with self._lock:
            return {
                **self._stats,
                "size": len(self._data),
                "capacity": self.capacity,
            }


class TestLRUCache(unittest.TestCase):
    def test_eviction_lru_order(self):
        cache = LRUCache(capacity=2)
        cache.put("a", 1)
        cache.put("b", 2)
        cache.get("a")          # make "a" most recently used
        cache.put("c", 3)       # evicts "b"
        self.assertEqual(cache.get("a"), 1)
        self.assertIsNone(cache.get("b"))
        self.assertEqual(cache.get("c"), 3)
        self.assertEqual(cache.stats()["evictions"], 1)

    def test_per_entry_ttl_expiry(self):
        cache = LRUCache(capacity=10)
        cache.put("short", "x", ttl=0.05)
        cache.put("long", "y", ttl=10)
        self.assertEqual(cache.get("short"), "x")
        time.sleep(0.08)
        self.assertIsNone(cache.get("short"))
        self.assertEqual(cache.get("long"), "y")
        self.assertGreaterEqual(cache.stats()["expired"], 1)

    def test_default_ttl(self):
        cache = LRUCache(capacity=10, default_ttl=0.05)
        cache.put("k", "v")
        time.sleep(0.08)
        self.assertIsNone(cache.get("k"))

    def test_stats_counts(self):
        cache = LRUCache(capacity=2)
        cache.put("a", 1)
        self.assertEqual(cache.get("a"), 1)
        self.assertIsNone(cache.get("missing"))
        s = cache.stats()
        self.assertEqual(s["hits"], 1)
        self.assertEqual(s["misses"], 1)
        self.assertEqual(s["puts"], 1)
        self.assertEqual(s["size"], 1)

    def test_concurrency(self):
        cache = LRUCache(capacity=50)
        barrier = threading.Barrier(8)
        errors = []

        def worker(wid):
            try:
                barrier.wait(timeout=5)
                for i in range(200):
                    key = (wid * 1000 + i) % 500
                    cache.put(key, i)
                    cache.get(key)
            except Exception as e:
                errors.append(e)

        threads = [threading.Thread(target=worker, args=(t,)) for t in range(8)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10)

        self.assertEqual(errors, [])
        self.assertEqual(len([t for t in threads if t.is_alive()]), 0)
        self.assertLessEqual(cache.stats()["size"], 50)
        s = cache.stats()
        self.assertEqual(s["hits"] + s["misses"], 8 * 200)
        self.assertGreater(s["puts"], 0)


if __name__ == "__main__":
    unittest.main()

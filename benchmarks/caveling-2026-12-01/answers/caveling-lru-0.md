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

Test class: test eviction (capacity 2, put 3, oldest evicted), test TTL expiry (ttl 0.05, sleep, get returns default, misses), test concurrency (e.g., 8 threads * 100 puts, capacity 50; assert size <= 50 and stats puts >= ... ). Use unittest.

Need stats counters thread-safe under lock—done.

Edge: put same key updates. Eviction count when updating existing key shouldn't count. Fine.

Write final answer only code.

<!-- answer -->
import threading
import time
import unittest
from collections import OrderedDict


class LRUCache:
    """Thread-safe LRU cache with per-entry TTL expiry and stats."""

    def __init__(self, capacity=128, default_ttl=None):
        if not isinstance(capacity, int) or capacity <= 0:
            raise ValueError("capacity must be a positive integer")
        self.capacity = capacity
        self.default_ttl = default_ttl
        self._data = OrderedDict()  # key -> (value, expires_at_or_None), LRU at front
        self._lock = threading.RLock()
        self._hits = 0
        self._misses = 0
        self._evictions = 0
        self._expired = 0
        self._puts = 0

    def get(self, key, default=None):
        with self._lock:
            item = self._data.get(key)
            if item is None:
                self._misses += 1
                return default
            value, expires_at = item
            if expires_at is not None and time.monotonic() >= expires_at:
                del self._data[key]
                self._expired += 1
                self._misses += 1
                return default
            self._data.move_to_end(key)
            self._hits += 1
            return value

    def put(self, key, value, ttl=None):
        with self._lock:
            ttl = self.default_ttl if ttl is None else ttl
            expires_at = time.monotonic() + ttl if ttl is not None else None
            if key in self._data:
                del self._data[key]
            self._data[key] = (value, expires_at)
            self._data.move_to_end(key)
            self._puts += 1
            while len(self._data) > self.capacity:
                self._data.popitem(last=False)
                self._evictions += 1
            return value

    def contains(self, key):
        with self._lock:
            item = self._data.get(key)
            if item is None:
                return False
            value, expires_at = item
            if expires_at is not None and time.monotonic() >= expires_at:
                del self._data[key]
                self._expired += 1
                return False
            self._data.move_to_end(key)
            return True

    def clear(self):
        with self._lock:
            self._data.clear()

    def __len__(self):
        with self._lock:
            return len(self._data)

    def stats(self):
        with self._lock:
            return {
                "hits": self._hits,
                "misses": self._misses,
                "evictions": self._evictions,
                "expired": self._expired,
                "puts": self._puts,
                "size": len(self._data),
                "capacity": self.capacity,
            }


class TestLRUCache(unittest.TestCase):
    def test_eviction_lru_order(self):
        cache = LRUCache(capacity=2)
        cache.put("a", 1)
        cache.put("b", 2)
        cache.get("a")  # make "b" the least recently used
        cache.put("c", 3)  # evicts "b"
        self.assertIsNone(cache.get("b"))
        self.assertEqual(cache.get("a"), 1)
        self.assertEqual(cache.get("c"), 3)
        self.assertEqual(cache.stats()["evictions"], 1)

    def test_ttl_expiry(self):
        cache = LRUCache(capacity=4, default_ttl=0.05)
        cache.put("k", "v")
        self.assertEqual(cache.get("k"), "v")
        time.sleep(0.06)
        self.assertIsNone(cache.get("k"))
        self.assertEqual(cache.stats()["expired"], 1)

    def test_per_entry_ttl_overrides_default(self):
        cache = LRUCache(capacity=4, default_ttl=None)
        cache.put("short", "v", ttl=0.05)
        cache.put("forever", "v")
        time.sleep(0.06)
        self.assertIsNone(cache.get("short"))
        self.assertEqual(cache.get("forever"), "v")

    def test_concurrency_no_overfill_and_consistent_size(self):
        capacity = 50
        threads = 8
        ops_per_thread = 100
        cache = LRUCache(capacity=capacity)
        errors = []

        def worker(tid):
            try:
                for i in range(ops_per_thread):
                    key = f"t{tid}-{i}"
                    cache.put(key, i)
                    cache.get(key)
                    cache.get(f"t{(tid + 1) % threads}-{i}")
            except Exception as exc:  # pragma: no cover
                errors.append(exc)

        pool = [threading.Thread(target=worker, args=(t,)) for t in range(threads)]
        for t in pool:
            t.start()
        for t in pool:
            t.join()

        self.assertEqual(errors, [])
        self.assertLessEqual(len(cache), capacity)
        stats = cache.stats()
        self.assertEqual(stats["size"], len(cache))
        self.assertEqual(stats["puts"], threads * ops_per_thread)

    def test_stats_counts(self):
        cache = LRUCache(capacity=2)
        cache.put("a", 1)
        cache.get("a")
        cache.get("missing")
        stats = cache.stats()
        self.assertEqual(stats["hits"], 1)
        self.assertEqual(stats["misses"], 1)
        self.assertEqual(stats["puts"], 1)


if __name__ == "__main__":
    unittest.main()

<!-- thinking -->
The user wants a complete Python module implementing:
1. A thread-safe LRU cache class with:
   - get method
   - put method
   - Per-entry TTL expiry
   - stats() method
2. A unittest test class covering:
   - Eviction
   - Expiry
   - Concurrency

Let me design this carefully.

For the LRU cache:
- Use OrderedDict for LRU ordering
- Use threading.Lock for thread safety
- Each entry stores (value, expiry_time)
- On get: check if expired, if not, move to end (most recently used), return value
- On put: if at capacity, evict least recently used; set expiry
- stats(): return hit/miss/eviction counts, size, etc.

For tests:
- Test basic get/put
- Test LRU eviction order
- Test TTL expiry
- Test concurrency with threads

Let me write this as a single file module.

I'll structure it as:
- `lru_cache.py` containing the cache class
- Tests in the same file or separate

The user said "Write a complete Python module" - I'll put both in one file for completeness, with the cache class and the test class.

Let me think about edge cases:
- TTL of 0 or None means no expiry
- get on expired entry should count as miss
- Eviction should count evictions
- Thread safety: lock should protect all operations

For concurrency test: use threading with multiple threads doing get/put simultaneously.

Let me write clean, production-quality code.


<!-- answer -->
```python
"""Thread-safe LRU cache with per-entry TTL expiry and statistics."""

import threading
import time
from collections import OrderedDict
from typing import Any, Optional


class LRUCache:
    """A thread-safe LRU cache supporting per-entry TTL and usage statistics."""

    def __init__(self, capacity: int = 128, default_ttl: Optional[float] = None):
        if capacity <= 0:
            raise ValueError("capacity must be a positive integer")
        self._capacity = capacity
        self._default_ttl = default_ttl
        self._store: OrderedDict[str, tuple[Any, Optional[float]]] = OrderedDict()
        self._lock = threading.Lock()
        self._hits = 0
        self._misses = 0
        self._evictions = 0

    @property
    def capacity(self) -> int:
        return self._capacity

    @property
    def size(self) -> int:
        with self._lock:
            return len(self._store)

    def put(self, key: str, value: Any, ttl: Optional[float] = None) -> None:
        """Insert or update a key. ttl overrides default_ttl for this entry."""
        ttl = ttl if ttl is not None else self._default_ttl
        expiry = time.monotonic() + ttl if ttl is not None else None

        with self._lock:
            if key in self._store:
                self._store.move_to_end(key)
                self._store[key] = (value, expiry)
            else:
                if len(self._store) >= self._capacity:
            _, _ = self._store.popitem(last=False)
                    self._evictions += 1
                self._store[key] = (value, expiry)

    def get(self, key: str, default: Any = None) -> Any:
        """Retrieve a key. Expired entries are treated as misses."""
        with self._lock:
            if key not in self._store:
                self._misses += 1
                return default

            value, expiry = self._store[key]

            if expiry is not None and time.monotonic() > expiry:
                del self._store[key]
                self._misses += 1
                return default

            self._store.move_to_end(key)
            self._hits += 1
            return value

    def delete(self, key: str) -> bool:
        """Remove a key explicitly. Returns True if the key existed."""
        with self._lock:
            if key in self._store:
                del self._store[key]
                return True
            return False

    def clear(self) -> None:
        """Remove all entries and reset statistics."""
        with self._lock:
            self._store.clear()
            self._hits = 0
            self._misses = 0
            self._evictions = 0

    def stats(self) -> dict:
        """Return a snapshot of cache statistics."""
        with self._lock:
            total = self._hits + self._misses
            return {
                "size": len(self._store),
                "capacity": self._capacity,
                "hits": self._hits,
                "misses": self._misses,
                "evictions": self._evictions,
                "hit_rate": self._hits / total if total > 0 else 0.0,
            }

    def __contains__(self, key: str) -> bool:
        with self._lock:
            if key not in self._store:
                return False
            _, expiry = self._store[key]
            if expiry is not None and time.monotonic() > expiry:
                del self._store[key]
                return False
            return True

    def __len__(self) -> int:
        return self.size


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

import unittest
import threading


class TestLRUCache(unittest.TestCase):
    # --- Basic get / put ---

    def test_put_and_get(self):
        cache = LRUCache(capacity=3)
        cache.put("a", 1)
        cache.put("b", 2)
        cache.put("c", 3)
        self.assertEqual(cache.get("a"), 1)
        self.assertEqual(cache.get("b"), 2)
        self.assertEqual(cache.get("c"), 3)

    def test_get_missing_returns_default(self):
        cache = LRUCache(capacity=2)
        self.assertIsNone(cache.get("missing"))
        self.assertEqual(cache.get("missing", "fallback"), "fallback")

    # --- Eviction ---

    def test_eviction_oldest_on_overflow(self):
        cache = LRUCache(capacity=2)
        cache.put("a", 1)
        cache.put("b", 2)
        cache.put("c", 3)  # evicts "a"
        self.assertIsNone(cache.get("a"))
        self.assertEqual(cache.get("b"), 2)
        self.assertEqual(cache.get("c"), 3)
        self.assertEqual(cache.stats()["evictions"], 1)

    def test_lru_order_access_preserves_recent(self):
        cache = LRUCache(capacity=3)
        cache.put("a", 1)
        cache.put("b", 2)
        cache.put("c", 3)
        cache.get("a")  # "a" becomes most-recent → "b" is now LRU
        cache.put("d", 4)  # evicts "b"
        self.assertEqual(cache.get("a"), 1)
        self.assertIsNone(cache.get("b"))
        self.assertEqual(cache.get("c"), 3)
        self.assertEqual(cache.get("d"), 4)

    def test_update_existing_key_no_eviction(self):
        cache = LRUCache(capacity=2)
        cache.put("a", 1)
        cache.put("a", 10)
        cache.put("b", 2)
        self.assertEqual(cache.get("a"), 10)
        self.assertEqual(cache.stats()["evictions"], 0)

    # --- TTL expiry ---

    def test_ttl_expiry(self):
        cache = LRUCache(capacity=5)
        cache.put("short", "x", ttl=0.1)
        self.assertEqual(cache.get("short"), "x")
        time.sleep(0.15)
        self.assertIsNone(cache.get("short"))
        self.assertEqual(cache.stats()["misses"], 1)

    def test_default_ttl_applies(self):
        cache = LRUCache(capacity=5, default_ttl=0.1)
        cache.put("k", "v")
        self.assertEqual(cache.get("k"), "v")
        time.sleep(0.15)
        self.assertIsNone(cache.get("k"))

    def test_ttl_override_bigger_than_default(self):
        cache = LRUCache(capacity=5, default_ttl=0.1)
        cache.put("k", "v", ttl=0.5)
        time.sleep(0.15)
        self.assertEqual(cache.get("k"), "v")  # still alive

    def test_no_ttl_means_no_expiry(self):
        cache = LRUCache(capacity=5)
        cache.put("k", "v")
        time.sleep(0.2)
        self.assertEqual(cache.get("k"), "v")

    # --- Stats ---

    def test_stats_fields(self):
        cache = LRUCache(capacity=3)
        cache.put("a", 1)
        cache.get("a")
        cache.get("b")  # miss
        cache.put("b", 2)
        cache.put("c", 3)
        cache.put("d", 4)  # evicts a
        s = cache.stats()
        self.assertEqual(s["size"], 3)
        self.assertEqual(s["capacity"], 3)
        self.assertEqual(s["hits"], 1)
        self.assertEqual(s["misses"], 1)
        self.assertEqual(s["evictions"], 1)
        self.assertAlmostEqual(s["hit_rate"], 0.5)

    # --- Concurrency ---

    def test_concurrent_put_get(self):
        cache = LRUCache(capacity=100)
        results: list[int] = []
        errors: list[Exception] = []

        def writer(thread_id: int):
            try:
                for i in range(200):
                    cache.put(f"key_{thread_id}_{i}", thread_id * 1000 + i)
            except Exception as exc:
                errors.append(exc)

        def reader(thread_id: int):
            try:
                for i in range(200):
                    val = cache.get(f"key_{thread_id}_{i}")
                    results.append(val)
            except Exception as exc:
                errors.append(exc)

        threads = []
        for t in range(8):
            threads.append(threading.Thread(target=writer, args=(t,)))
            threads.append(threading.Thread(target=reader, args=(t,)))

        for th in threads:
            th.start()
        for th in threads:
            th.join()

        self.assertEqual(errors, [], "No exceptions should occur under concurrency")
        # Stats must remain internally consistent.
        s = cache.stats()
        self.assertEqual(s["size"] + s["evictions"], 1600)  # 8 writers × 200 puts

    def test_concurrent_no_data_corruption(self):
        """Ensure concurrent puts of the same key never yield torn reads."""
        cache = LRUCache(capacity=10)
        key = "shared"
        results: list[Any] = []
        errors: list[Exception] = []
        barrier = threading.Barrier(6)

        def writer(val):
            try:
                barrier.wait()
                cache.put(key, val)
            except Exception as exc:
                errors.append(exc)

        def reader():
            try:
                barrier.wait()
                results.append(cache.get(key))
            except Exception as exc:
                errors.append(exc)

        values = [1, 2, 3, 4, 5, 6]
        threads = [threading.Thread(target=writer, args=(v,)) for v in values]
        threads += [threading.Thread(target=reader) for _ in range(6)]

        for th in threads:
            th.start()
        for th in threads:
            th.join()

        self.assertEqual(errors, [])
        # Every reader must get a valid value from one of the writers (or None).
        for r in results:
            self.assertTrue(r in values or r is None)


if __name__ == "__main__":
    unittest.main()
```

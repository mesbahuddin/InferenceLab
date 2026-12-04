<!-- thinking -->
The user wants a complete Python module: thread-safe LRU cache with get, put, per-entry TTL expiry, stats() method, and a unittest test class covering eviction, expiry, concurrency. Output only code.

Let me write it carefully.

Design:

```python
"""thread-safe LRU cache"""
from __future__ import annotations

import threading
import time
from collections import OrderedDict
from dataclasses import dataclass, field
from typing import Any, Generic, Hashable, Optional, TypeVar

K = TypeVar("K", bound=Hashable)
V = TypeVar("V")


class CacheMiss(KeyError): ...  # maybe not needed


@dataclass
class CacheStats:
    hits: int = 0
    misses: int = 0
    evictions: int = 0
    expirations: int = 0
    puts: int = 0
    deletes: int = 0
    maxsize: int = ...
    size: int = ...
    hits_total / hit_ratio
```

Maybe just return a dict from stats(). The spec says stats() method; I'll return a `CacheStats` namedtuple-ish dataclass with a `hit_ratio` property, and also make it dict-convertible. Simpler: return dict. But a dataclass is nicer. I'll do a dataclass with as_dict().

Implementation details:

- `__init__(self, maxsize: int = 128, ttl: Optional[float] = None, time_func=time.monotonic)`.
- Use `threading.RLock` so methods can call other locked methods (e.g. `get` calling `_get_under_lock`, or `__len__` calling stats).
- Entries stored in OrderedDict mapping key -> (value, expires_at).
- Lazy expiry: on get, check expiry; on put, optionally purge expired entries when size exceeds maxsize. Also periodic purge in put.
- `get(key, default=None)` — return default on miss/expired, increment hits/misses.
- `put(key, value, ttl=None)` — ttl None means use default ttl; ttl=0? Define: `ttl=None` → use default; explicit numbers including 0? TTL 0 means immediately expired — handle by treating `ttl<=0` as expire immediately (don't store? or store with expiry in past). I'll say ttl <= 0 → entry stored but already expired. Actually simpler: `ttl` param: `None` → default ttl; `_USE_DEFAULT` sentinel to distinguish "no ttl" from default. Let me use sentinel `DEFAULT = object()`. Hmm, but `ttl: Optional[float] = None` where None means "use the cache's default ttl" is fine and simpler. To store an entry without expiry, use `math.inf` default when cache ttl is None.

Also `get_or_put`/`get_or_set(key, factory, ttl=None)` — nice addition but keep focused. I'll add `get_or_set` since it's useful and demonstrates atomicity. Keep it but make sure tests cover it lightly? The requirement is get, put, stats. Extra methods fine. I'll include `__contains__`, `delete`, `clear`, `__len__`.

Concurrency: tests spawn threads doing puts/gets and assert no exceptions, final invariants hold (size <= maxsize), counters add up, hits+misses == gets, etc. Also a test that a put/get race doesn't corrupt state, and that `get_or_set` under contention calls factory... well factory could be called multiple times in naive impl; I'll not guarantee single-call. Actually I could hold the lock while calling factory — that serializes and guarantees once, but risks deadlocks/reentrancy. I'll do: check cache under lock; if miss, compute outside lock, then put. Document that factory may be invoked more than once under contention.

Let me write clean code with docstrings.

Also handle `maxsize <= 0` → raise ValueError. `maxsize == 0`? Could mean "cache disabled". I'll require maxsize >= 1, raising ValueError otherwise.

LRU semantics: on get hit, move_to_end. On put, insert/move_to_end and evict from popitem(last=False) until size <= maxsize.

Expired entries counting: `expirations` counts entries dropped due to TTL (lazy or purge). Also should expired-entry lookups count as misses — yes.

stats() should also purge? I'll have stats() report current size without purging expired ones (to avoid surprises), but include `expired` count field maybe: number of entries currently stored that are expired. Let me include `expired_now`. Hmm, keep it simpler: fields: hits, misses, puts, evictions, expirations, deletes, hit_ratio, size, maxsize, current_entries (non-expired)? I'll do:

```python
@dataclass(frozen=True)
class CacheStats:
    hits: int
    misses: int
    puts: int
    deletes: int
    evictions: int
    expirations: int
    size: int
    maxsize: int

    @property
    def gets(self) -> int: return self.hits + self.misses
    @property
    def hit_ratio(self) -> float: return self.hits / self.gets if self.gets else 0.0
    def as_dict(self) -> dict: return asdict(self) | {...}
```

frozen dataclass with hit_ratio property — fine (property not a field). `asdict` on frozen dataclass works.

Note: `dataclasses.asdict(self) | {...}` requires Python 3.9+. Use `{**asdict(self), "gets": ..., "hit_ratio": ...}`.

Time function: allow injection for deterministic tests. Use `time.monotonic` default.

Now write the module.

```python
"""
threadsafe_lru.py

A thread-safe, fixed-capacity LRU cache with per-entry TTL expiry and
built-in statistics.
"""

from __future__ import annotations

import math
import threading
import time
from collections import OrderedDict
from dataclasses import dataclass, asdict, field
from typing import Any, Callable, Dict, Hashable, Iterator, Optional, Tuple, TypeVar

__all__ = ["LRUCache", "CacheStats", "Missing"]


class _Missing:
    """Sentinel distinguishing 'no value supplied' from a stored None."""
    __slots__ = ()
    def __repr__(self) -> str:
        return "<missing>"
    def __bool__(self) -> bool:
        return False

MISSING = _Missing()

K = TypeVar("K", bound=Hashable)
V = TypeVar("V")
```

Wait: generics on class `LRUCache(Generic[K, V])` with TypeVars bound to Hashable. Fine.

Class:

```python
class LRUCache(Generic[K, V]):
    def __init__(self, maxsize=128, ttl=None, clock=time.monotonic):
        if not isinstance(maxsize, int) or isinstance(maxsize, bool):
            raise TypeError(...)
        if maxsize < 1: raise ValueError("maxsize must be >= 1")
        if ttl is not None and ttl < 0: raise ValueError
        self._maxsize = maxsize
        self._default_ttl = float(ttl) if ttl is not None else math.inf
        self._clock = clock
        self._data: "OrderedDict[K, Tuple[V, float]]" = OrderedDict()
        self._lock = threading.RLock()
        self._hits = self._misses = self._puts = self._deletes = self._evictions = self._expirations = 0
```

`_expires_in(ttl)`: `self._clock() + ttl` if finite else inf. Handle ttl None -> default.

```python
    def _expiry(self, ttl):
        if ttl is None:
            ttl = self._default_ttl
        if ttl == math.inf:
            return math.inf
        ttl = float(ttl)
        if ttl < 0: raise ValueError("ttl must be >= 0")
        if ttl == 0: return self._clock()   # already expired (<= now)
        return self._clock() + ttl
```

Hmm for ttl==0, expiry = now, and comparison `now >= expiry` -> expired. Use `self._clock() >= expires_at` for expiry check so ttl=0 expires immediately. Good.

get:

```python
    def get(self, key, default=MISSING):
        now = self._clock()
        with self._lock:
            entry = self._data.get(key, None)  # use sentinel
            if key in self._data:
                value, expires_at = self._data[key]
                if expires_at <= now:  # careful inf
                    del self._data[key]
                    self._expirations += 1
                    self._misses += 1
                    self._miss_on_missing()...
```

Careful: `math.inf <= now` is False, fine.

Implement helper `_pop_if_expired(key, expires_at, now)`.

Let me structure:

```python
    def get(self, key, default=MISSING):
        """Return value for *key*; refresh recency and count a hit.

        Returns *default* (``None`` by default) on a miss or expiry.
        """
        with self._lock:
            now = self._clock()
            try:
                value, expires_at = self._data[key]
            except KeyError:
                self._misses += 1
                return default
            if expires_at <= now:
                del self._data[key]
                self._expirations += 1
                self._misses += 1
                return default
            self._data.move_to_end(key)
            self._hits += 1
            return value
```

Note dict lookup with `try/except KeyError` — but the value itself could raise? no.

put:

```python
    def put(self, key, value, ttl=None):
        expires_at = self._expiry(ttl)
        with self._lock:
            if expires_at <= self._clock():
                # expired on arrival: drop any stale entry, keep accounting clean
                if key in self._data: del self._data[key]
                self._puts += 1  # hmm
                return
            self._data[key] = (value, expires_at)
            self._data.move_to_end(key)
            self._puts += 1
            self._evict_locked()
```

For expired-on-arrival: I think raising is worse than silently discarding. Count as put and prune. Fine — document.

_evict_locked: 

```python
    def _evict_locked(self):
        while len(self._data) > self._maxsize:
            self._data.popitem(last=False)
            self._evictions += 1
```

But if there are expired entries at front, they'd be counted as evictions rather than expirations. Better: when over capacity, first purge expired (cheap-ish), then evict LRU. I'll add `_purge_expired_locked(force=False)` used in put when over capacity:

```python
    def _purge_expired_locked(self, now=None):
        """Drop every expired entry. Returns number dropped."""
        now = self._clock() if now is None else now
        expired = [k for k, (_, exp) in self._data.items() if exp <= now]
        for k in expired:
            del self._data[k]
        self._expirations += len(expired)
        return len(expired)
```

In put: after insert, `if len(self._data) > self._maxsize: self._purge_expired_locked(); then while len > maxsize: popitem`.

Also a `purge()` public method and maybe opportunistic purge in stats? Keep `purge()` public, and `get` lazy.

Other methods:

```python
    def setdefault / get_or_set(self, key, factory, ttl=None)
    def delete(self, key) -> bool
    def clear(self) -> None  (reset counters? No — provide `clear(purge_stats=False)`)
    def __len__ (non-expired count? or raw size) 
    def __contains__
    def keys() -> list  (non-expired, MRU->LRU? define order)
    def stats(self) -> CacheStats
    def __repr__
```

`__len__`: number of live (non-expired) entries; computing requires checking all — O(n) fine. Actually maybe `size` property = raw entries and `live_size`. To avoid confusion: `__len__` returns number of entries currently stored including not-yet-reclaimed expired ones? I'd rather `__len__` = live entries (purging lazily is nicer?). Hmm. Let's define: `__len__` returns the number of entries held in the cache (raw, including any not-yet-reclaimed expired entries), and document it; and stats() reports both `size` and `live_size`? That adds complexity. Simplify: stats has `size` (raw entries) and `maxsize`. `__len__` = raw size. And add doc note that expired entries are reclaimed lazily, so `size` may include expired entries until next access/purge. That's honest and simple. I'll also add `purge()`.

Hmm, but a test asserting `len(cache) == 0` after expiry would fail. In tests I'll call purge() or use stats. I'll be explicit in tests.

Actually, maybe better UX: make `stats()` purge expired entries first (it's a "measurement" op that also reclaims). That's reasonable and I'll document. Then len() = live size after any stats() call. Hmm, but then stats has side effects — acceptable and documented. I think I'll keep stats() pure and add explicit `purge()`. Tests will use purge() where needed. Let's keep pure — cleaner semantics, easier reasoning. Actually for a "nice" library, purge-on-stats is fine... I'll go pure and document. Decision: pure stats(), explicit purge().

get_or_set:

```python
    def get_or_set(self, key, factory, ttl=None):
        value = self.get(key, MISSING)
        if value is not MISSING:
            return value
        value = factory()
        self.put(key, value, ttl)
        return value
```

Careful: if factory returns MISSING... edge case, ignore/document. Actually a stored value could legitimately be MISSING? Unlikely. Fine.

Now concurrency test design:

1. `test_concurrent_puts_and_gets`: maxsize=100, 8 threads × 500 puts with distinct key ranges; assert no exceptions, `cache.stats().size <= maxsize`, `len(cache) <= maxsize`, hits+misses == total gets, puts count == total puts.

2. `test_concurrent_invariants_never_exceed_capacity`: while writers run, a monitor thread repeatedly checks `len(cache) <= maxsize` and `stats().size <= maxsize`. Collect violations.

3. `test_counter_consistency_under_contention`: total ops known, after join assert stats puts == expected, misses/hits sum.

4. `test_concurrent_expiry`: many threads with a short ttl clock; ensure no entry survives after all threads joined and time advanced; e.g., use a shared mutable fake clock, and threads get/put; after join set clock forward and purge, assert size == 0.

Also a "no lost updates / no corrupt entries" test: writers write value `(thread_id, i)` and readers verify tuple shape.

Also `test_get_or_set_under_contention_returns_consistent_value` maybe with a factory that returns a constant.

Also add test for eviction ordering (LRU), hit refresh on get, ttl per-entry override, put with ttl=None uses default, negative ttl raises ValueError, maxsize<1 raises, delete, clear, contains, keys, repr, stats fields, expired-on-arrival put, purge.

Fake clock helper:

```python
class FakeClock:
    def __init__(self, t=1000.0):
        self._t = t
        self._lock = threading.Lock()
    def __call__(self):
        with self._lock: return self._t
    def advance(self, dt):
        with self._lock: self._t += dt
```

For expiry tests use FakeClock for determinism. For concurrency use FakeClock advanced by a monitor thread? Could use real time in concurrency tests with ttl small. I'll use FakeClock in expiry tests, and time-based in concurrency (with generous margins) — but flakiness risk. Better: in concurrency expiry test, use FakeClock advanced by a dedicated thread every so often; deterministic-ish. Let's do: writers put with ttl=50 (fake units), a driver thread sleeps/advances. Simpler: writers put without ttl (default inf), then after join advance clock by 1000 and assert purge clears everything. And another test where entries expire mid-run: start a thread that advances the clock by 1 while writers run — then assert expirations > 0 and no stale reads. Since all threads use the same lock-free fake clock, reads never see an entry that... hmm, could still be racy for exact assertions. I'll assert only robust things: every get returns either the default sentinel or a value that was written; total accounting consistent; final purge yields size 0.

Let me make sure accounting identities hold under concurrency: each get increments exactly one of hits/misses under lock → hits+misses == number of gets. Each put increments puts. Each eviction increments evictions and size never exceeds maxsize because eviction happens inside the lock immediately after insertion. Good — so `len(cache) <= maxsize` always holds inside a lock acquisition... but a monitor reading `len()` also takes the lock, so it sees consistent state. Good.

Now the eviction test: maxsize=3, put a,b,c; get a (a becomes MRU); put d → evicts b. Assert keys order.

Let me write `keys()` returning list of live keys ordered from least-recently-used to most-recently-used, skipping expired (without mutating? or with?). I'll have `keys()` return live keys in LRU→MRU order, skipping expired ones but not mutating counters (pure-ish read). Hmm, skipping without deleting is fine.

Actually to keep the code tight, maybe skip `keys()` and just expose `snapshot()`? I'll include `keys()` — useful for tests.

Let me also implement `__iter__`? Not necessary. Skip to keep it focused; maybe include `items()`? Skip.

Let me now also handle the RLock vs Lock: I use a single `threading.RLock` for internal consistency; all methods acquire it. RLock allows re-entrant calls (e.g., `purge()` from `__repr__`? no). I'll use RLock to be safe and document.

Also, `put` computing `expires_at` calls `self._clock()` outside the lock — that's fine (clock is monotonic/atomic). But for correctness of ordering it doesn't matter.

Write stats:

```python
    def stats(self) -> CacheStats:
        with self._lock:
            return CacheStats(
                hits=self._hits,
                misses=self._misses,
                puts=self._puts,
                deletes=self._deletes,
                evictions=self._evictions,
                expirations=self._expirations,
                size=len(self._data),
                maxsize=self._maxsize,
            )
```

CacheStats frozen dataclass with `gets`, `hit_ratio`, `eviction_ratio`? Just gets and hit_ratio, plus `as_dict`.

Also `__eq__` free.

Let me write the final code now, being careful about typing with `Generic[K, V]` and forward refs in OrderedDict annotation (string annotation is fine at class level since `from __future__ import annotations` makes all annotations lazy; but `self._data: "OrderedDict[...]"` inside a method body — variable annotations in function bodies are not evaluated, so fine).

For `default: Any = MISSING` in get, with Generic typing it's fine.

Type checking nicety: `def get(self, key: K, default: Any = MISSING) -> Any`.

Now write tests.

```python
class TestLRUCacheBasics(unittest.TestCase):
    def setUp(self): self.clock = FakeClock(); self.cache = LRUCache(maxsize=3, ttl=100, clock=self.clock)
```

Tests:

- test_get_missing_returns_default
- test_get_missing_custom_default
- test_put_then_get
- test_get_updates_recency (eviction test)
- test_eviction_order
- test_eviction_on_get_hit? no
- test_capacity_never_exceeded_under_burst: put 10x maxsize → len == maxsize, evictions == 7...
- test_ttl_default_expiry
- test_per_entry_ttl_override (short entry expires while long lives)
- test_expired_entry_not_returned_and_counted
- test_expired_entry_reclaimed_by_access_and_by_purge
- test_zero_ttl_immediately_expired
- test_negative_ttl_raises / maxsize validation
- test_delete / delete_missing
- test_clear_resets_entries_not_stats / clear(purge_stats=True)
- test_contains / keys
- test_stats_fields_and_hit_ratio
- test_get_or_set

Concurrency test class:

- test_concurrent_put_get_no_exception
- test_capacity_invariant_holds
- test_accounting_exact
- test_concurrent_expiry_reclaims_all
- test_values_never_corrupt
- maybe `test_concurrent_mixed_workload_matches_expected_totals`

Let me write thread helpers with a `threading.Barrier` to maximize contention.

Code for concurrency test:

```python
class TestLRUCacheConcurrency(unittest.TestCase):
    N_THREADS = 8
    N_OPS = 500

    def _run(self, target, threads=None):
        threads = [threading.Thread(target=target) for _ in range(threads or self.N_THREADS)]
        for t in threads: t.start()
        for t in threads: t.join(timeout=30)
        self.assertFalse([t for t in threads if t.is_alive()], "thread did not finish")
```

Use errors list with lock to capture exceptions in threads.

Test 1:

```python
    def test_concurrent_puts_and_gets_are_thread_safe(self):
        cache = LRUCache(maxsize=64)
        errors = []
        barrier = threading.Barrier(self.N_THREADS)

        def worker(tid):
            try:
                barrier.wait()
                for i in range(self.N_OPS):
                    key = (tid, i)
                    cache.put(key, (tid, i))
                    assert cache.get(key) == (tid, i)   # careful: may be evicted
                    cache.get((0, i))  # cross-thread read
            except BaseException as exc:
                errors.append(exc)
```

Hmm — `cache.get(key) == (tid, i)` may fail because other threads evicted it. But note: with maxsize=64 and 8 threads writing keys (tid,i) — after put, the key is MRU, but other threads may evict it before we get. So don't assert equality; instead assert result is either default sentinel... but default is None and stored values are tuples, so `v is None or v == (tid, i)`. Actually put stores tuples, so misses → None. Good: `self.assertTrue(v is None or v == (tid, i))`. But assertions inside threads: better to collect violations in a list and assert at the end (assertions in threads just kill the thread; unittest won't fail). I'll collect exceptions and violations.

Then:

```python
        self._run(...)
        self.assertEqual(errors, [])
        s = cache.stats()
        self.assertLessEqual(s.size, 64)
        self.assertEqual(s.puts, self.N_THREADS * self.N_OPS)
        self.assertEqual(s.gets, 2 * self.N_THREADS * self.N_OPS)
        self.assertEqual(s.hits + s.misses, s.gets)
        self.assertEqual(s.size + s.evictions + s.deletes + s.expirations, s.puts)
```

Nice invariant: puts == size + evictions + expirations + deletes (assuming no duplicate-key overwrites, which is true since keys unique). With unique keys, each put adds exactly one entry; entries leave via eviction, expiry, delete. Clear would break it but not used. 

Test 2: capacity invariant monitored while writers run.

```python
    def test_capacity_invariant_holds_under_contention(self):
        cache = LRUCache(maxsize=32)
        stop = threading.Event()
        violations = []
        vlock = threading.Lock()

        def monitor():
            while not stop.is_set():
                s = cache.stats()
                if s.size > 32 or s.size < 0:
                    with vlock: violations.append(s)

        def writer(tid): ...
        mon = threading.Thread(target=monitor); mon.start()
        self._run(writer)  # hmm _run creates threads
        stop.set(); mon.join()
        self.assertEqual(violations, [])
```

Better to write an explicit helper for this. I'll restructure: `_run_threads(targets)` generic; monitor added manually.

Test 3: expiry under concurrency with fake clock advanced by a thread.

```python
    def test_concurrent_expiry_and_purge(self):
        clock = FakeClock()
        cache = LRUCache(maxsize=1000, ttl=10.0, clock=clock)
        stop = threading.Event()

        def ticker():
            while not stop.is_set():
                clock.advance(0.5)
                time.sleep(0.001)

        def writer(tid):
            for i in range(200):
                cache.put((tid, i), i)
                cache.get((tid, i))

        t = threading.Thread(target=ticker); t.start()
        self._run_threads([lambda i=i: writer(i) for i in range(self.N_THREADS)])
        stop.set(); t.join(5)
        self.assertEqual(cache.purge(), cache.stats().size)  # purge returns dropped count
        self.assertEqual(len(cache), 0)
        self.assertGreater(cache.stats().expirations, 0)
```

Hmm `purge()` returns number of expired entries dropped — after stop, all entries expired (ttl=10, ticker advanced a lot... ticker advances 0.5 every ~1ms; writers 8*200=1600 puts+gets — likely takes ~ms, so clock may have advanced < 10. Not guaranteed. To be deterministic, after joining all threads, advance clock by 1000 then purge and assert 0. Yes:

```python
        clock.advance(1000.0)
        self.assertEqual(cache.purge(), cache.stats().size)
        self.assertEqual(cache.stats().size, 0)
```

And expirations > 0 during run — maybe not guaranteed if ticker is slow; drop that assertion or make ticker advance more aggressively. I'll assert `cache.purge() == size_before` only after final advance, and separately assert expirations >= 0. Better: to guarantee some expiry, set ttl=1.0 and ticker advances 1.0 immediately at start (advance to t0+100 immediately). Then all early entries expire. Let's have ticker: `clock.advance(5.0)` first thing, then loop. With ttl=1.0, entries written before the advance expire. But there's a race: writer threads might not have started... they're all started by `_run_threads`, and ticker also a thread. Hmm, to make deterministic: advance clock before starting writers, guaranteeing entries... no — writers write after the advance, so entries are fresh. 

Simplest deterministic approach: writers use ttl=1.0; ticker advances 10.0 every 1 ms. Then entries written at fake time T expire by T+1, which happens within 0.1ms real time. So expirations will be > 0 with overwhelming probability. Still probabilistic. Alternative deterministic: have writers themselves advance the clock: each writer, after every 10th put, advances the clock by 1.0 (FakeClock is lock-protected, monotonic increments). Then total advance = 8 * 20 * 1.0 = 160 > ttl, so entries written early will be expired... but is it guaranteed that at least one entry expires? Entry written at fake time t with ttl 1.0 expires when clock > t+1... with strict `<=` semantics: expired when now >= expiry = t+1. If total advance is 160 by the end, and each entry's ttl is 1, then an entry written after the last advance won't expire. But entries written early in the run definitely expire. With 8 threads each advancing 20 times, early writes get passed over by later advances from other threads. Practically guaranteed, but strictly? Consider a pathological scheduling: thread A does all 200 puts (advancing clock 20 times, interleaved). Entry at write #1: written at T0; thread A advances after put #11 → T0+1 → entry #1 expired (now >= T0+1). Yes deterministic! Because thread A itself advances the clock 20 times over its 200 puts, and entry #1 was written before advance #1... wait, advance happens after put #10, i.e., after entries 1..10 written. So entries 1..10 written at T0 (no advances in between) and then clock becomes T0+1 → entries 1..10 have expiry T0+1 <= now → expired. 

So with ttl=1.0 and each writer advancing 1.0 after every 10 puts, at least the first batch expires → expirations > 0 guaranteed (single-threaded even). Good, deterministic. And final `clock.advance(1000)` then purge → size 0.

But careful: `purge()` returning count — the count returned equals number dropped; and `stats().size` before purge equals that count only if all entries are expired, which is true after advancing 1000. Good.

Test 4: values never corrupt / no torn reads.

```python
    def test_stored_values_are_never_corrupted(self):
        cache = LRUCache(maxsize=128)
        bad = []
        def writer(tid):
            for i in range(300):
                cache.put((tid, i), [tid, i])   # mutable list
                got = cache.get((tid, i))
                if got is not None and (got[0] != tid or got[1] != i):
                    bad.append(got)
        ...
        self.assertEqual(bad, [])
```

Also add a test that `get_or_set` returns a value under concurrency and that cache ends consistent.

Also a test for "concurrent get_or_set with slow factory eventually converges to same value".

Also a stress test with delete to exercise the accounting invariant including deletes.

Let me also consider `clear()`: signature `clear(self, reset_stats: bool = False)`. If reset_stats, zero counters. Test both.

`delete(key) -> bool`: removes and counts delete.

Let me write final code.

One more consideration for `_purge_expired_locked`: iterating all entries is O(n); called only when over capacity in put. Fine. Could optimize with checking from the front. Keep simple.

Also for `put` when entry exists and over capacity? Insert into existing key doesn't change size, so no eviction needed; the `while` loop handles it anyway.

Let me also expose `default_ttl` and `maxsize` as read-only properties.

Now, writing `CacheStats.as_dict`:

```python
    def as_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data["gets"] = self.gets
        data["hit_ratio"] = self.hit_ratio
        data["eviction_rate"] = ...
        return data
```

Fine.

Also `__repr__` for LRUCache: include size, maxsize, hits, misses without lock? Use lock (RLock) — fine, but repr inside lock could deadlock? No.

Let me write it out.

Also should `get` treat `default=MISSING` by raising KeyError? Nice touch: `get(key)` returns None; but maybe user wants raise. I'll add a `get_or_raise`? No, keep default=None semantics plus MISSING internal sentinel used by get_or_set.

Final code:

```python
"""Thread-safe LRU cache with per-entry TTL expiry and statistics.

Public API
----------
LRUCache(maxsize, ttl=None, clock=time.monotonic)
    put(key, value, ttl=None)
    get(key, default=None)
    get_or_set(key, factory, ttl=None)
    delete(key) -> bool
    purge() -> int
    clear(reset_stats=False)
    stats() -> CacheStats

Design notes
------------
* A single ``threading.RLock`` guards every mutation and read, so all
  operations are atomic and the accounting counters can never drift.
* Expiry is lazy: an entry is reclaimed the first time it is touched after
  its deadline.  ``purge()`` (and ``put`` when the cache is over capacity)
  reclaims expired entries eagerly.
* ``clock`` is injectable so tests can control time deterministically.
"""
```

Write the code now, full.

I need `Iterator`/`Callable` imports used: `Callable[[], V]`.

Careful with `Generic[K, V]` and `TypeVar` bound Hashable.

Write:

```python
class LRUCache(Generic[K, V]):
    __slots__ = (...)  # maybe skip slots for clarity? Could add but __slots__ with Generic works in 3.7+? Generic has __slots__ = () so it works. I'll skip slots to avoid surprises.
```

Skip slots.

Full code:

```python
from __future__ import annotations

import math
import threading
import time
from collections import OrderedDict
from dataclasses import asdict, dataclass
from typing import Any, Callable, Dict, Generic, Hashable, List, Optional, Tuple, TypeVar

__all__ = ["LRUCache", "CacheStats", "MISSING"]

K = TypeVar("K", bound=Hashable)
V = TypeVar("V")


class _Missing:
    __slots__ = ()

    def __repr__(self) -> str:  # pragma: no cover
        return "<MISSING>"

    def __bool__(self) -> bool:
        return False


MISSING = _Missing()
"""Sentinel used to tell 'absent' apart from a legitimately stored ``None``."""


@dataclass(frozen=True)
class CacheStats:
    """Immutable snapshot of a cache's counters."""

    hits: int = 0
    misses: int = 0
    puts: int = 0
    deletes: int = 0
    evictions: int = 0
    expirations: int = 0
    size: int = 0
    maxsize: int = 0

    @property
    def gets(self) -> int:
        return self.hits + self.misses

    @property
    def hit_ratio(self) -> float:
        return self.hits / self.gets if self.gets else 0.0

    @property
    def eviction_ratio(self) -> float:
        return self.evictions / self.puts if self.puts else 0.0

    def as_dict(self) -> Dict[str, Any]:
        data: Dict[str, Any] = asdict(self)
        data.update(gets=self.gets, hit_ratio=self.hit_ratio, eviction_ratio=self.eviction_ratio)
        return data
```

Then LRUCache.

I'll write it fully in the answer. Let me draft the methods precisely.

```python
class LRUCache(Generic[K, V]):
    """A fixed-capacity LRU cache where every entry has its own TTL."""

    def __init__(self, maxsize: int = 128, ttl: Optional[float] = None, clock: Callable[[], float] = time.monotonic) -> None:
        if isinstance(maxsize, bool) or not isinstance(maxsize, int):
            raise TypeError("maxsize must be an int")
        if maxsize < 1:
            raise ValueError("maxsize must be >= 1")
        if ttl is not None and ttl < 0:
            raise ValueError("ttl must be >= 0 or None")
        self._maxsize = int(maxsize)
        self._default_ttl: float = math.inf if ttl is None else float(ttl)
        self._clock = clock
        self._entries: "OrderedDict[K, Tuple[V, float]]" = OrderedDict()
        self._lock = threading.RLock()
        self._hits = 0
        self._misses = 0
        self._puts = 0
        self._deletes = 0
        self._evictions = 0
        self._expirations = 0
```

properties: maxsize, default_ttl.

```python
    # ------------------------------------------------------------------ api
    def put(self, key: K, value: V, ttl: Optional[float] = None) -> None:
        expires_at = self._deadline(ttl)
        with self._lock:
            self._puts += 1
            if expires_at <= self._clock():
                self._entries.pop(key, None)
                return
            self._entries[key] = (value, expires_at)
            self._entries.move_to_end(key)
            if len(self._entries) > self._maxsize:
                self._purge_expired()
            while len(self._entries) > self._maxsize:
                self._entries.popitem(last=False)
                self._evictions += 1
```

Note: `_deadline` may raise ValueError for negative ttl, before counting a put. Good.

```python
    def get(self, key: K, default: Any = None) -> Any:
        with self._lock:
            now = self._clock()
            try:
                value, expires_at = self._entries[key]
            except KeyError:
                self._misses += 1
                return default
            if expires_at <= now:
                del self._entries[key]
                self._expirations += 1
                self._misses += 1
                return default
            self._entries.move_to_end(key)
            self._hits += 1
            return value
```

```python
    def get_or_set(self, key: K, factory: Callable[[], V], ttl: Optional[float] = None) -> V:
        value = self.get(key, MISSING)
        if value is not MISSING:
            return value  # type: ignore[return-value]
        value = factory()
        self.put(key, value, ttl)
        return value
```

Note factory called outside the lock → may run more than once under contention. Document.

```python
    def delete(self, key: K) -> bool:
        with self._lock:
            if key not in self._entries:
                return False
            del self._entries[key]
            self._deletes += 1
            return True

    def purge(self) -> int:
        with self._lock:
            return self._purge_expired()

    def clear(self, reset_stats: bool = False) -> None:
        with self._lock:
            self._entries.clear()
            if reset_stats:
                self._hits = self._misses = self._puts = 0
                self._deletes = self._evictions = self._expirations = 0

    def stats(self) -> CacheStats:
        with self._lock:
            return CacheStats(hits=..., ..., size=len(self._entries), maxsize=self._maxsize)

    def keys(self) -> List[K]:
        """Live keys, least-recently-used first."""
        now = self._clock()
        with self._lock:
            return [k for k, (_, exp) in self._entries.items() if exp > now]

    def __contains__(self, key) -> bool:
        return self.get(key, MISSING) is not MISSING  # counts as a hit/miss!
```

Hmm, `__contains__` counting stats is a bit surprising. Better implement without stats:

```python
    def __contains__(self, key: object) -> bool:
        now = self._clock()
        with self._lock:
            entry = self._entries.get(key)
            return entry is not None and entry[1] > now
```

Note `entry[1] > now` — inf > now True. Good.

```python
    def __len__(self) -> int:
        """Number of entries currently held (expired ones are reclaimed lazily)."""
        with self._lock:
            return len(self._entries)
```

Hmm — I earlier debated. Provide `live_size` too? Let me add `live_size` property:

Actually simpler: make `__len__` return live entries and add `size` property = raw. Hmm, tests in the concurrency invariants use `len(cache) <= maxsize` which holds either way. I'll keep `__len__` = raw held entries and document; plus `live_size()`? That's more API surface. I'll just do `__len__` raw and note in docstring that `purge()` reclaims expired entries first if exactness matters. Hmm, but then a test "test_len_after_expiry" would be about purge. Let me define:

- `__len__` → live (non-expired) entry count. This is the most intuitive for users: `len(cache)` = usable entries. Implementation O(n) but caches are typically small; fine.
- `stats().size` → raw held count? Inconsistent between len and stats().size would be confusing.

Decision: make both report live entries, and have stats() also purge expired entries (documented: "stats() reclaims expired entries before measuring"?). Ugh, circular.

Cleanest: `__len__` and `stats().size` both = number of entries currently stored, including not-yet-reclaimed expired ones. Document clearly: "expired entries are reclaimed lazily by get/delete/put/purge; call purge() to reclaim proactively." And in tests, after expiry use purge() before asserting size, or use `keys()`/`get`.

Hmm, but a user writing `len(cache) == 0` after TTL passes gets a surprise. I'll go with: `__len__` returns the live count (skipping expired, no mutation), and stats() returns `size` = raw and `live_size`... 

OK final: I'll include both fields in CacheStats: `size` (raw stored entries) and `live_size`? That's honest and cheap-ish (O(n) under lock). Then `__len__` = live_size. And document `size` may exceed `live_size` when expired entries await reclamation. Also `capacity` for maxsize. Hmm, two similar fields is fine and informative. Let me do it: CacheStats fields: hits, misses, puts, deletes, evictions, expirations, size, live_size, maxsize. And `hit_ratio`, `gets`, `utilization` property.

`live_size` computed by counting non-expired — O(n) under lock, acceptable.

Tests: assert `s.size <= maxsize` and `s.live_size <= s.size`.

Good, this is coherent. Write it.

Now tests. Let me write the full test class(es).

```python
class FakeClock:
    """Manually advanced monotonic clock (thread-safe)."""

    def __init__(self, start: float = 1_000.0) -> None:
        self._now = float(start)
        self._lock = threading.Lock()

    def __call__(self) -> float:
        with self._lock:
            return self._now

    def advance(self, delta: float) -> None:
        if delta < 0:
            raise ValueError("cannot move a monotonic clock backwards")
        with self._lock:
            self._now += delta
```

Tests for basic behavior:

```python
class TestLRUCache(unittest.TestCase):
    def make_cache(self, **kw):
        self.clock = FakeClock()
        return LRUCache(clock=self.clock, **kw)
```

I'll write each test creating cache explicitly for clarity.

test_put_and_get_roundtrip
test_get_miss_returns_default / custom default
test_get_records_hit_and_miss
test_lru_eviction_order:
```python
        c = LRUCache(maxsize=3, clock=self.clock)  # need clock
        c.put("a", 1); c.put("b", 2); c.put("c", 3)
        self.assertIs(c.get("a"), 1)      # a -> MRU, order b,c,a
        c.put("d", 4)                     # evicts b
        self.assertIsNone(c.get("b"))
        self.assertEqual(c.keys(), ["c", "a", "d"])
```
stats: puts=4, evictions=1, hits=1, misses=1.

test_capacity_is_hard_upper_bound: put 1000 into maxsize=5 → len==5, evictions==995, last 5 keys present.

test_replacing_existing_key_does_not_evict:
```python
        c = LRUCache(maxsize=2)
        c.put("a", 1); c.put("b", 2); c.put("a", 11)
        self.assertEqual(c.keys(), ["b", "a"])
        self.assertEqual(len(c), 2)
        self.assertEqual(c.stats().evictions, 0)
```

test_default_ttl_expiry: ttl=10; put; clock.advance(9) → hit; advance(1.0001) → miss and expirations==1. Careful with `<=`: expiry at t=1010; at now=1009.9 → live; at now=1010 → expired (since expires_at <= now). So advance(10.0) exactly → expired. Good, use exactly 10.0 to test boundary; or advance(10.001) to be safe. I'll test both boundary and after: advance(9.999) live; advance(0.002) → expired.

test_per_entry_ttl_override: cache ttl=100; put("short",1,ttl=1); put("long",2); advance(2); short gone, long alive.

test_ttl_none_on_put_uses_default: cache with ttl=None → entries never expire: advance a lot, still live. Also `put(k, v, ttl=math.inf)`? Allow: `_deadline(math.inf)` → inf. Test that too maybe.

test_zero_ttl_is_immediately_expired: put with ttl=0; get → None; `len` still 1? It's stored? No — my put drops it immediately (returns early after popping). So len == 0 and puts == 1. Test that: `self.assertEqual(c.get("k", "absent"), "absent")`, `self.assertEqual(len(c), 0)`, `stats().puts == 1`. Hmm, should expired-on-arrival count as expirations? I'd say no (nothing was stored). Document: "an entry whose ttl has already elapsed is not stored; the put still counts."

test_negative_ttl_raises_value_error (both constructor and put)
test_invalid_maxsize: 0, -1 raise ValueError; "x" raises TypeError.

test_delete: delete existing True + counted; delete missing False; stats().deletes.

test_contains: `in` works, expired not contained, does not change stats.

test_purge_reclaims_expired_entries: put 3 with ttl; advance; purge()==3; len==0; size==0; stats expirations==3.

test_clear: entries gone; stats preserved; clear(reset_stats=True) zeros counters.

test_get_or_set: computes on miss (factory called once), returns cached on hit (factory not called), stores with per-entry ttl.

test_stats_snapshot_is_immutable / as_dict keys.

Also `test_expired_entry_is_miss_and_is_counted_as_expiration`:
```python
        c = LRUCache(maxsize=4, ttl=5, clock=self.clock)
        c.put("k", "v")
        self.clock.advance(5)
        self.assertIsNone(c.get("k"))
        s = c.stats()
        self.assertEqual((s.misses, s.expirations, s.size, s.live_size), (1, 1, 0, 0))
```
After deleting from `_entries` on lazy expiry, size becomes 0 too. Good.

Also test that over-capacity put purges expired entries and counts them as expirations, not evictions:
```python
        c = LRUCache(maxsize=2, ttl=5, clock=self.clock)
        c.put("a", 1)           # entry at t=1000
        self.clock.advance(5)  # a now expired
        c.put("b", 2)           # len==2 -> not over capacity... 
```
Need over capacity: maxsize=1: put a (size1); advance 5 (a expired); put b → insert b → size 2 > 1 → purge expired (drops a, expirations=1) → len 1, no eviction. Assert evictions == 0 and expirations == 1. 

Concurrency tests as designed.

Let me write the final concurrency section carefully.

```python
class TestLRUCacheConcurrency(unittest.TestCase):
    THREADS = 8
    OPS = 400

    def _run(self, threads, timeout=30.0):
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout)
        alive = [t for t in threads if t.is_alive()]
        self.assertEqual(alive, [], "worker threads did not finish")
```

Test A: mixed workload accounting.

```python
    def test_concurrent_mixed_workload_keeps_accounting_exact(self):
        cache: LRUCache = LRUCache(maxsize=64)
        errors: list = []
        errors_lock = threading.Lock()
        barrier = threading.Barrier(self.THREADS)

        def worker(tid):
            try:
                barrier.wait(timeout=10)
                for i in range(self.OPS):
                    key = (tid, i)
                    cache.put(key, (tid, i))
                    cache.get(key)                 # maybe hit, maybe miss
                    cache.get(("other", i))        # always a miss
                    if i % 10 == 0:
                        cache.delete(key)
            except BaseException as exc:           # noqa: BLE001
                with errors_lock:
                    errors.append(exc)

        self._run([threading.Thread(target=worker, args=(t,)) for t in range(self.THREADS)])
        self.assertEqual(errors, [])
        s = cache.stats()
        puts = self.THREADS * self.OPS
        gets = self.THREADS * self.OPS * 2
        deletes = self.THREADS * (self.OPS // 10)
        self.assertEqual(s.puts, puts)
        self.assertEqual(s.gets, gets)
        self.assertEqual(s.deletes, deletes)
        self.assertEqual(s.size + s.evictions + s.expirations + s.deletes, s.puts)
        self.assertLessEqual(s.size, cache.maxsize)
```

Wait: `i % 10 == 0` for i in range(400) → 40 iterations (i=0,10,...,390) → 40 deletes per thread. OPS//10 = 40. ✓.

But careful: deleting a key already evicted returns False and doesn't count as delete. So `deletes` counter counts only successful deletes. Keys deleted are the ones just put, but could have been evicted by other threads in between (maxsize 64, 8 threads). So `s.deletes <= 40*T`. Hmm, that breaks the exact accounting invariant too: puts == size + evictions + expirations + deletes only holds if every put's entry leaves exactly once and every delete corresponds to a real removal. Actually the invariant still holds! Let's check: each put adds one entry (unique keys, no overwrites). Entries leave via: eviction (counter++), expiry (counter++), delete of an existing entry (counter++). If delete fails (key absent), nothing leaves and no counter changes — invariant preserved. But could a delete of a key succeed for an entry that... only one entry per key, so each entry leaves exactly once, counted exactly once. So invariant holds. But `s.deletes` count itself is not deterministic → assert `s.deletes <= expected` and `>= 0`. I'll assert `s.deletes <= deletes` instead of equality. Let me use unique key space per thread and note it.

Actually to also get exact deletes, delete keys that the thread itself just wrote and is the only one to touch... they can still be evicted. So keep `assertLessEqual`.

Test B: capacity invariant under contention with monitor.

```python
    def test_capacity_never_exceeded_while_threads_run(self):
        cache = LRUCache(maxsize=16)
        stop = threading.Event()
        violations = []
        v_lock = threading.Lock()

        def monitor():
            while not stop.is_set():
                s = cache.stats()
                if s.size > cache.maxsize or s.live_size > s.size:
                    with v_lock:
                        violations.append(s)

        def worker(tid):
            for i in range(self.OPS):
                cache.put((tid, i), i)
                cache.get((tid, i))

        mon = threading.Thread(target=monitor, daemon=True)
        mon.start()
        self._run([threading.Thread(target=worker, args=(t,)) for t in range(self.THREADS)])
        stop.set()
        mon.join(timeout=5)
        self.assertEqual(violations, [])
```

Test C: concurrent expiry with fake clock (deterministic).

```python
    def test_concurrent_expiry_and_purge(self):
        clock = FakeClock()
        cache = LRUCache(maxsize=1000, ttl=1.0, clock=clock)

        def worker(tid):
            for i in range(200):
                cache.put((tid, i), (tid, i))
                cache.get((tid, i))
                if i % 10 == 9:
                    clock.advance(1.0)   # every worker pushes time forward

        self._run([...])
        self.assertGreater(cache.stats().expirations, 0)
        clock.advance(1_000.0)
        self.assertEqual(cache.purge(), cache.stats().size)
        self.assertEqual(len(cache), 0)
        self.assertEqual(cache.stats().live_size, 0)
        self.assertEqual(cache.stats().evictions, 0)
```

Wait: maxsize=1000 and 8*200=1600 puts → evictions will occur (1600 > 1000) unless expiry removes entries first. With expiry happening, maybe fewer. So `evictions == 0` assertion may fail. Remove it. Instead assert `s.size + s.evictions + s.expirations == s.puts` (no deletes) and `s.size <= maxsize`.

Also `cache.purge()` returns count dropped == number of stored entries (all expired). And `len(cache)` after purge == 0. ✓

Test D: values never corrupted / no torn reads under concurrency:

```python
    def test_concurrent_readers_never_see_corrupt_values(self):
        cache = LRUCache(maxsize=256)
        bad = []
        ...
        writer stores dict payload? Let's store a tuple (tid, i) plus verify.
```
Maybe combine with test A. But a dedicated test for "no torn reads" with a mutable value: writer creates `payload = {"tid": tid, "i": i}`, puts, then mutates? That would be user error. Instead: writer puts immutable tuple; reader checks either None or a well-formed tuple with matching tid/i. Also verify `cache.get` never raises KeyError/TypeError.

I'll write test D as: many threads put/get overlapping shared key range; every observed value must be one of the values written for that key.

```python
    def test_observed_values_always_match_what_was_written(self):
        cache = LRUCache(maxsize=50)
        keys = list(range(20))
        bad = []
        lock = threading.Lock()
        barrier = threading.Barrier(self.THREADS)

        def worker(tid):
            try:
                barrier.wait(timeout=10)
                for i in range(self.OPS):
                    k = keys[i % len(keys)]
                    cache.put(k, (tid, i))
                    value = cache.get(k)
                    if value is not None and (not isinstance(value, tuple) or len(value) != 2 or value[0] != tid or value[1] != i):
                        with lock:
                            bad.append((k, value))
            except BaseException as exc:
                with lock:
                    bad.append(exc)
        ...
        self.assertEqual(bad, [])
```

Hmm, subtlety: thread A puts (a,i) then reads; between put and get another thread B may overwrite k with (b,j) → reader gets (b,j) which is "valid" (a value written for that key) but flagged as bad by my check. So the check must be "value must be one of the values ever written for k", not matching this thread's last write. Let me instead check membership in the set of all written values for that key — requires a shared registry with lock. Simpler: use disjoint key ranges per thread but small maxsize so eviction happens; then any read returns None or this thread's own value. That's exact and still exercises eviction + concurrency.

```python
        def worker(tid):
            for i in range(OPS):
                key = (tid, i)
                cache.put(key, (tid, i))
                got = cache.get(key)
                if got is not None and got != (tid, i):
                    bad.append(...)
```
With maxsize=50 and key space 8*400=3200, eviction happens; got is either None or exactly (tid,i). ✓ Plus assert stats evictions > 0 to prove eviction actually occurred.

Test E: get_or_set under contention converges.

```python
    def test_concurrent_get_or_set_converges(self):
        cache = LRUCache(maxsize=8)
        counter = itertools.count()  # factory increments
        factory = lambda: next(counter)  # unique values
```
Better: factory returns a deterministic value derived from a slow computation: `time.sleep(0)`; check that all observed values equal the first stored value? Not guaranteed with eviction... With maxsize=8 and single key... hmm single key with concurrent get_or_set: all threads read the same key; after first put, subsequent reads hit and return the same value; but eviction only happens at size>1 — with a single key, size stays 1, no eviction. So all values must be equal! Nice deterministic-ish test:

```python
        cache = LRUCache(maxsize=4)
        key = "shared"
        values = []
        lock = threading.Lock()
        barrier = threading.Barrier(self.THREADS)
        calls = []

        def factory():
            calls.append(1)  # list.append is atomic under CPython but let's lock anyway
            time.sleep(0.001)
            return "first"  # hmm returns constant -> can't detect multiple calls meaningfully
```
Use factory that increments a counter and returns the counter value: then if the first factory call wins the race and is stored, all later reads return that value. But different threads may store different values (each put overwrites). Then reads may see various values. So the final value is the last put's. Not deterministic.

Instead: factory returns a value computed once via a lock-protected "if not set, compute and set" — that changes semantics. Let's simplify: assert that every observed value came from the factory's domain and that the cache ends with exactly 1 entry whose value is one of the factory results; also that with no eviction, all threads observing after the cache is warm agree? Too fragile.

Alternative concurrency test for get_or_set: use disjoint keys per thread and verify get_or_set returns a value equal to what's cached afterwards (i.e., `cache.get(k) == result` — true? if another thread overwrote k... with disjoint keys nobody overwrites; but eviction could remove k → then `cache.get(k)` returns None. So check: result is not None and (cache.get(k) is None or cache.get(k) == result)... careful: two gets. Do:

```python
                value = cache.get_or_set(key, factory)
                self... append
                after = cache.get(key)
                if after is not None and after != value: bad.append(...)
```
Since keys are thread-exclusive and no overwrites, `after` must equal value or be None (evicted). But wait, could `after` be None even though value stored? Yes if evicted by another thread between. Fine.

Also assert factory call count <= number of ops and that hits recorded.

Hmm, maybe simpler and stronger: test that get_or_set with a factory returning a constant `object()` and disjoint keys works, plus a test verifying that a *shared* key's factory-produced value is never overwritten by a different value: make factory deterministic per key using a shared dict guarded by a lock:

I'll go with disjoint-keys test and note "factory may be invoked more than once under contention (documented)".

Let me also include a test that a large number of concurrent mixed operations including purge/clear doesn't raise.

Alright, I think I have enough. Also add `if __name__ == "__main__": unittest.main(verbosity=2)`.

One more: type annotations `errors: list = []` → use `List[Any]`.

Let me now write the final answer code. Also ensure `LRUCache` annotations in tests like `cache: LRUCache = LRUCache(...)` – with Generic, bare `LRUCache` is fine at runtime in annotation (not evaluated due to __future__ annotations anyway).

Careful: in test module, `from __future__ import annotations` not needed but harmless.

Also note: `CacheStats` frozen dataclass with `size` and `live_size` fields; `live_size` computed in `stats()`.

Write `stats()`:

```python
    def stats(self) -> CacheStats:
        now = self._clock()
        with self._lock:
            live = sum(1 for _, exp in self._entries.values() if exp > now)
            return CacheStats(
                hits=self._hits,
                misses=self._misses,
                puts=self._puts,
                deletes=self._deletes,
                evictions=self._evictions,
                expirations=self._expirations,
                size=len(self._entries),
                live_size=live,
                maxsize=self._maxsize,
            )
```

And `__len__` returns live count? Then len != stats().size when expired entries linger. I'll document: "`__len__` returns the number of live entries; `stats().size` also counts expired entries that have not been reclaimed yet." Hmm, inconsistent is bad. 

Decision: `__len__` = number of entries currently stored (raw). Document that expired entries may still be counted until reclaimed, and recommend `purge()` or `stats().live_size` for the live count. Then in tests, use `len(cache)` after purge, or `stats().live_size`.

But my concurrency test C asserts `len(cache) == 0` after purge — fine since purge empties it.

And test A asserts `s.size <= maxsize` ✓.

For basic tests: after expiry without purge, `len(c)` includes the stale entry; I'll assert `s.live_size == 0` and `s.size == 1` then purge → 0. Good, that documents behavior nicely.

Let me write `_purge_expired` as internal (assumes lock held) and `purge` public wrapper.

Also `_deadline`:

```python
    def _deadline(self, ttl: Optional[float]) -> float:
        if ttl is None:
            ttl = self._default_ttl
        ttl = float(ttl)
        if ttl < 0:
            raise ValueError("ttl must be >= 0")
        if math.isinf(ttl):
            return math.inf
        return self._clock() + ttl
```

Note ttl=0 → now, and `expires_at <= now` → since clock may advance slightly, definitely expired. Good.

Also validate ttl type? `float(ttl)` raises TypeError for bad types. Fine.

Edge: `ttl=math.inf` → inf, never expires. Test it.

Now `keys()`: live keys LRU→MRU.

Final: write everything out. Also include a small `__repr__`.

Double-check test for `_purge_expired` counting in put path: in `put`, I call `self._purge_expired()` which increments `self._expirations`. ✓

Let me write out the code fully now.

For `get_or_set` typing: returns Any; annotate `-> V`.

One concern: `self.get(key, MISSING) is not MISSING` — but `get` returns `default` which is MISSING; fine.

Also in test for get_or_set factory-not-called-on-hit, use a factory that raises or a flag.

Write the code.

Final check on imports: math, threading, time, OrderedDict, asdict/dataclass, typing: Any, Callable, Dict, Generic, Hashable, List, Optional, Tuple, TypeVar. In tests: unittest, itertools maybe not needed, time, threading, sys? no.

I'll produce the module.

<!-- answer -->
```python
"""Thread-safe LRU cache with per-entry TTL expiry and statistics.

Public API
----------
``LRUCache(maxsize=128, ttl=None, clock=time.monotonic)``

* ``put(key, value, ttl=None)``  -- insert/refresh an entry (``ttl=None`` uses
  the cache-wide default TTL; ``ttl=math.inf`` never expires).
* ``get(key, default=None)``     -- read an entry, refreshing its recency.
* ``get_or_set(key, factory, ttl=None)``
* ``delete(key) -> bool``
* ``purge() -> int``             -- eagerly reclaim expired entries.
* ``clear(reset_stats=False)``
* ``keys()``                     -- live keys, least-recently-used first.
* ``stats() -> CacheStats``      -- immutable snapshot of all counters.

Design notes
------------
* One ``threading.RLock`` guards every read *and* mutation, so each operation
  is atomic and the accounting counters can never drift apart from the data.
* Expiry is lazy: an expired entry is reclaimed the first time it is touched
  after its deadline.  ``put()`` (when over capacity) and ``purge()`` reclaim
  eagerly.  ``stats().size`` therefore counts entries that are stored but not
  yet reclaimed, while ``stats().live_size`` counts only usable ones.
* ``clock`` is injectable so tests can advance time deterministically.
* ``get_or_set`` runs ``factory`` *outside* the lock (so a slow factory cannot
  block the whole cache); under contention it may therefore be invoked more
  than once for the same key.  The last write wins.
"""

from __future__ import annotations

import math
import threading
import time
from collections import OrderedDict
from dataclasses import asdict, dataclass
from typing import Any, Callable, Dict, Generic, Hashable, List, Optional, Tuple, TypeVar

__all__ = ["LRUCache", "CacheStats", "MISSING"]

K = TypeVar("K", bound=Hashable)
V = TypeVar("V")


class _Missing:
    """Sentinel distinguishing "absent" from a legitimately stored ``None``."""

    __slots__ = ()

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return "<MISSING>"

    def __bool__(self) -> bool:
        return False


MISSING = _Missing()


@dataclass(frozen=True)
class CacheStats:
    """Immutable snapshot of a cache's counters."""

    hits: int = 0
    misses: int = 0
    puts: int = 0
    deletes: int = 0
    evictions: int = 0
    expirations: int = 0
    size: int = 0
    live_size: int = 0
    maxsize: int = 0

    @property
    def gets(self) -> int:
        """Total number of ``get`` calls observed."""
        return self.hits + self.misses

    @property
    def hit_ratio(self) -> float:
        return self.hits / self.gets if self.gets else 0.0

    @property
    def eviction_ratio(self) -> float:
        return self.evictions / self.puts if self.puts else 0.0

    @property
    def utilization(self) -> float:
        return self.size / self.maxsize if self.maxsize else 0.0

    def as_dict(self) -> Dict[str, Any]:
        data: Dict[str, Any] = asdict(self)
        data.update(
            gets=self.gets,
            hit_ratio=self.hit_ratio,
            eviction_ratio=self.eviction_ratio,
            utilization=self.utilization,
        )
        return data


class LRUCache(Generic[K, V]):
    """A fixed-capacity LRU cache in which every entry carries its own TTL."""

    def __init__(
        self,
        maxsize: int = 128,
        ttl: Optional[float] = None,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if isinstance(maxsize, bool) or not isinstance(maxsize, int):
            raise TypeError("maxsize must be an int")
        if maxsize < 1:
            raise ValueError("maxsize must be >= 1")
        if ttl is not None and float(ttl) < 0:
            raise ValueError("ttl must be >= 0 or None")

        self._maxsize = int(maxsize)
        self._default_ttl: float = math.inf if ttl is None else float(ttl)
        self._clock = clock
        self._entries: "OrderedDict[K, Tuple[V, float]]" = OrderedDict()
        self._lock = threading.RLock()
        self._hits = 0
        self._misses = 0
        self._puts = 0
        self._deletes = 0
        self._evictions = 0
        self._expirations = 0

    # ------------------------------------------------------------------ info
    @property
    def maxsize(self) -> int:
        return self._maxsize

    @property
    def default_ttl(self) -> float:
        return self._default_ttl

    def __len__(self) -> int:
        """Number of entries currently stored.

        Expired entries are reclaimed lazily, so this may include entries that
        are logically dead but not yet removed.  Use ``purge()`` for an exact
        count of live entries, or ``stats().live_size``.
        """
        with self._lock:
            return len(self._entries)

    def keys(self) -> List[K]:
        """Live keys, ordered least-recently-used first."""
        now = self._clock()
        with self._lock:
            return [k for k, (_, expires_at) in self._entries.items() if expires_at > now]

    def __contains__(self, key: object) -> bool:
        """Membership test that does **not** touch the statistics counters."""
        now = self._clock()
        with self._lock:
            entry = self._entries.get(key)  # type: ignore[arg-type]
            return entry is not None and entry[1] > now

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        with self._lock:
            return (
                f"{type(self).__name__}(size={len(self._entries)}, maxsize={self._maxsize}, "
                f"default_ttl={self._default_ttl}, hits={self._hits}, misses={self._misses}, "
                f"evictions={self._evictions}, expirations={self._expirations})"
            )

    # ------------------------------------------------------------------- api
    def put(self, key: K, value: V, ttl: Optional[float] = None) -> None:
        """Store ``value`` under ``key``, mark it most-recently-used.

        Evicts least-recently-used entries while the cache is over capacity.
        If the requested TTL has already elapsed the value is not stored (the
        put is still counted).
        """
        expires_at = self._deadline(ttl)
        with self._lock:
            self._puts += 1
            if expires_at <= self._clock():
                self._entries.pop(key, None)
                return

            self._entries[key] = (value, expires_at)
            self._entries.move_to_end(key)

            if len(self._entries) > self._maxsize:
                self._purge_expired()
            while len(self._entries) > self._maxsize:
                self._entries.popitem(last=False)
                self._evictions += 1

    def get(self, key: K, default: Any = None) -> Any:
        """Return the value for ``key``, or ``default`` on miss/expiry."""
        with self._lock:
            now = self._clock()
            try:
                value, expires_at = self._entries[key]
            except KeyError:
                self._misses += 1
                return default
            if expires_at <= now:
                del self._entries[key]
                self._expirations += 1
                self._misses += 1
                return default
            self._entries.move_to_end(key)
            self._hits += 1
            return value

    def get_or_set(
        self, key: K, factory: Callable[[], V], ttl: Optional[float] = None
    ) -> Any:
        """Return the cached value for ``key``, else ``factory()`` and store it.

        ``factory`` is called outside the lock, so it may run more than once
        for the same key when several threads miss simultaneously.
        """
        value = self.get(key, MISSING)
        if value is not MISSING:
            return value
        value = factory()
        self.put(key, value, ttl)
        return value

    def delete(self, key: K) -> bool:
        """Remove ``key``; return whether an entry was actually present."""
        with self._lock:
            if key not in self._entries:
                return False
            del self._entries[key]
            self._deletes += 1
            return True

    def purge(self) -> int:
        """Drop every expired entry and return how many were reclaimed."""
        with self._lock:
            return self._purge_expired()

    def clear(self, reset_stats: bool = False) -> None:
        """Drop all entries (optionally resetting the statistics too)."""
        with self._lock:
            self._entries.clear()
            if reset_stats:
                self._hits = self._misses = self._puts = 0
                self._deletes = self._evictions = self._expirations = 0

    def stats(self) -> CacheStats:
        """Return an immutable snapshot of the cache counters."""
        now = self._clock()
        with self._lock:
            live = sum(1 for _, expires_at in self._entries.values() if expires_at > now)
            return CacheStats(
                hits=self._hits,
                misses=self._misses,
                puts=self._puts,
                deletes=self._deletes,
                evictions=self._evictions,
                expirations=self._expirations,
                size=len(self._entries),
                live_size=live,
                maxsize=self._maxsize,
            )

    # -------------------------------------------------------------- helpers
    def _deadline(self, ttl: Optional[float]) -> float:
        """Absolute monotonic expiry instant for ``ttl`` (``None`` = default)."""
        if ttl is None:
            ttl = self._default_ttl
        ttl = float(ttl)
        if ttl < 0:
            raise ValueError("ttl must be >= 0")
        if math.isinf(ttl):
            return math.inf
        return self._clock() + ttl

    def _purge_expired(self) -> int:
        """Drop all expired entries.  Caller must hold the lock."""
        now = self._clock()
        expired = [k for k, (_, expires_at) in self._entries.items() if expires_at <= now]
        for key in expired:
            del self._entries[key]
        self._expirations += len(expired)
        return len(expired)


# ===========================================================================
# Tests
# ===========================================================================

import unittest  # noqa: E402  (kept after the implementation for readability)


class FakeClock:
    """Thread-safe, manually advanced monotonic clock."""

    def __init__(self, start: float = 1_000.0) -> None:
        self._now = float(start)
        self._lock = threading.Lock()

    def __call__(self) -> float:
        with self._lock:
            return self._now

    def advance(self, delta: float) -> None:
        if delta < 0:
            raise ValueError("a monotonic clock cannot go backwards")
        with self._lock:
            self._now += delta


class TestLRUCacheConstruction(unittest.TestCase):
    def test_rejects_invalid_maxsize(self):
        for bad in (0, -1, -100):
            with self.subTest(maxsize=bad):
                with self.assertRaises(ValueError):
                    LRUCache(maxsize=bad)

    def test_rejects_non_integer_maxsize(self):
        for bad in ("4", 4.0, None, True):
            with self.subTest(maxsize=bad):
                with self.assertRaises(TypeError):
                    LRUCache(maxsize=bad)

    def test_rejects_negative_ttl(self):
        with self.assertRaises(ValueError):
            LRUCache(ttl=-1)

    def test_defaults(self):
        cache = LRUCache()
        self.assertEqual(cache.maxsize, 128)
        self.assertEqual(cache.default_ttl, math.inf)
        self.assertEqual(len(cache), 0)


class TestLRUCacheBasics(unittest.TestCase):
    def setUp(self):
        self.clock = FakeClock()

    def test_put_then_get_roundtrip(self):
        cache = LRUCache(maxsize=4, clock=self.clock)
        self.assertIsNone(cache.put("a", 1))
        self.assertEqual(cache.get("a"), 1)
        self.assertIn("a", cache)

    def test_none_is_a_storable_value(self):
        cache = LRUCache(maxsize=4, clock=self.clock)
        cache.put("a", None)
        self.assertIn("a", cache)
        self.assertIsNone(cache.get("a"))
        self.assertEqual(cache.stats().hits, 1)

    def test_miss_returns_default(self):
        cache = LRUCache(maxsize=4, clock=self.clock)
        self.assertIsNone(cache.get("nope"))
        self.assertEqual(cache.get("nope", "fallback"), "fallback")

    def test_delete(self):
        cache = LRUCache(maxsize=4, clock=self.clock)
        cache.put("a", 1)
        self.assertTrue(cache.delete("a"))
        self.assertFalse(cache.delete("a"))
        self.assertEqual(cache.stats().deletes, 1)
        self.assertEqual(len(cache), 0)

    def test_contains_does_not_touch_stats(self):
        cache = LRUCache(maxsize=4, clock=self.clock)
        cache.put("a", 1)
        before = cache.stats()
        self.assertTrue("a" in cache)
        self.assertFalse("b" in cache)
        self.assertEqual(cache.stats(), before)

    def test_clear_keeps_stats_unless_reset(self):
        cache = LRUCache(maxsize=4, clock=self.clock)
        cache.put("a", 1)
        cache.get("a")
        cache.clear()
        self.assertEqual(len(cache), 0)
        self.assertEqual(cache.stats().hits, 1)
        cache.put("b", 2)
        cache.clear(reset_stats=True)
        self.assertEqual(cache.stats(), CacheStats(maxsize=4))

    def test_get_or_set(self):
        cache = LRUCache(maxsize=4, clock=self.clock)
        calls = []

        def factory():
            calls.append(1)
            return "computed"

        self.assertEqual(cache.get_or_set("k", factory), "computed")
        self.assertEqual(cache.get_or_set("k", factory), "computed")
        self.assertEqual(len(calls), 1)
        self.assertEqual(cache.get_or_set("other", factory, ttl=5), "computed")
        self.assertEqual(len(calls), 2)

    def test_stats_snapshot_is_immutable_and_serialisable(self):
        cache = LRUCache(maxsize=2, clock=self.clock)
        cache.put("a", 1)
        cache.get("a")
        cache.get("b")
        stats = cache.stats()
        self.assertEqual(stats, CacheStats(hits=1, misses=1, puts=1, size=1, live_size=1, maxsize=2))
        with self.assertRaises(Exception):
            stats.hits = 5  # type: ignore[misc]
        as_dict = stats.as_dict()
        self.assertEqual(as_dict["gets"], 2)
        self.assertAlmostEqual(as_dict["hit_ratio"], 0.5)
        self.assertAlmostEqual(as_dict["utilization"], 0.5)


class TestLRUCacheEviction(unittest.TestCase):
    def setUp(self):
        self.clock = FakeClock()

    def test_get_refreshes_recency_and_protects_from_eviction(self):
        cache = LRUCache(maxsize=3, clock=self.clock)
        for key in "abc":
            cache.put(key, key)
        self.assertEqual(cache.get("a"), "a")  # "a" is now the MRU entry
        cache.put("d", "d")                    # evicts the LRU entry, "b"
        self.assertIsNone(cache.get("b"))
        self.assertEqual(cache.keys(), ["c", "a", "d"])
        self.assertEqual(cache.stats().evictions, 1)

    def test_put_of_existing_key_refreshes_without_evicting(self):
        cache = LRUCache(maxsize=2, clock=self.clock)
        cache.put("a", 1)
        cache.put("b", 2)
        cache.put("a", 11)
        self.assertEqual(cache.keys(), ["b", "a"])
        self.assertEqual(cache.get("a"), 11)
        self.assertEqual(len(cache), 2)
        self.assertEqual(cache.stats().evictions, 0)

    def test_capacity_is_a_hard_upper_bound(self):
        cache = LRUCache(maxsize=5, clock=self.clock)
        for i in range(1_000):
            cache.put(i, i)
            self.assertLessEqual(len(cache), 5)
        self.assertEqual(len(cache), 5)
        self.assertEqual(cache.keys(), [995, 996, 997, 998, 999])
        stats = cache.stats()
        self.assertEqual(stats.puts, 1_000)
        self.assertEqual(stats.evictions, 995)
        self.assertEqual(stats.size + stats.evictions + stats.deletes + stats.expirations, stats.puts)

    def test_single_slot_cache(self):
        cache = LRUCache(maxsize=1, clock=self.clock)
        cache.put("a", 1)
        cache.put("b", 2)
        self.assertEqual(cache.keys(), ["b"])
        self.assertIsNone(cache.get("a"))
        self.assertEqual(cache.get("b"), 2)


class TestLRUCacheExpiry(unittest.TestCase):
    def setUp(self):
        self.clock = FakeClock()

    def test_default_ttl_expiry_boundary(self):
        cache = LRUCache(maxsize=4, ttl=10.0, clock=self.clock)
        cache.put("a", 1)

        self.clock.advance(9.999)
        self.assertEqual(cache.get("a"), 1)  # just before the deadline

        self.clock.advance(0.001)  # exactly at the deadline -> expired
        self.assertIsNone(cache.get("a"))
        stats = cache.stats()
        self.assertEqual(stats.misses, 1)
        self.assertEqual(stats.expirations, 1)
        self.assertEqual(stats.size, 0)  # reclaimed lazily by the access
        self.assertEqual(len(cache), 0)

    def test_per_entry_ttl_overrides_default(self):
        cache = LRUCache(maxsize=4, ttl=100.0, clock=self.clock)
        cache.put("short", "s", ttl=1.0)
        cache.put("long", "l")
        cache.put("forever", "f", ttl=math.inf)

        self.clock.advance(1.5)
        self.assertIsNone(cache.get("short"))
        self.assertEqual(cache.get("long"), "l")
        self.assertEqual(cache.get("forever"), "f")

        self.clock.advance(10_000.0)
        self.assertEqual(cache.get("long"), "l")
        self.assertEqual(cache.get("forever"), "f")

    def test_purge_reclaims_expired_entries_without_a_lookup(self):
        cache = LRUCache(maxsize=4, ttl=5.0, clock=self.clock)
        for i in range(3):
            cache.put(i, i)
        self.clock.advance(5.0)
        stats = cache.stats()
        self.assertEqual((stats.size, stats.live_size), (3, 0))  # stale but stored
        self.assertEqual(cache.purge(), 3)
        self.assertEqual(len(cache), 0)
        self.assertEqual(cache.stats().expirations, 3)

    def test_expired_on_arrival_is_not_stored(self):
        cache = LRUCache(maxsize=4, clock=self.clock)
        cache.put("k", "v")
        self.clock.advance(5.0)
        cache.put("k", "w", ttl=0.0)  # dead on arrival, replaces nothing
        self.assertEqual(cache.get("k", "absent"), "absent")
        self.assertEqual(len(cache), 0)
        self.assertEqual(cache.stats().puts, 2)

    def test_zero_ttl_expires_immediately(self):
        cache = LRUCache(maxsize=4, clock=self.clock)
        cache.put("k", "v", ttl=0)
        self.assertEqual(len(cache), 0)
        self.assertEqual(cache.stats().puts, 1)

    def test_put_rejects_negative_ttl(self):
        cache = LRUCache(maxsize=4, clock=self.clock)
        with self.assertRaises(ValueError):
            cache.put("k", "v", ttl=-0.5)

    def test_over_capacity_put_prefers_expiring_over_evicting(self):
        cache = LRUCache(maxsize=1, ttl=5.0, clock=self.clock)
        cache.put("a", 1)
        self.clock.advance(5.0)  # "a" is expired but still stored
        cache.put("b", 2)
        stats = cache.stats()
        self.assertEqual(stats.live_size, 1)
        self.assertEqual(stats.expirations, 1)
        self.assertEqual(stats.evictions, 0)  # the dead entry was not "evicted"
        self.assertEqual(cache.keys(), ["b"])


class TestLRUCacheConcurrency(unittest.TestCase):
    THREADS = 8
    OPS = 400

    # ------------------------------------------------------------- helpers
    def _run(self, threads, timeout: float = 60.0) -> None:
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(timeout)
        stuck = [t.name for t in threads if t.is_alive()]
        self.assertEqual(stuck, [], f"worker threads did not finish: {stuck}")

    def _guarded(self, sink, fn):
        lock = threading.Lock()

        def runner():
            try:
                fn()
            except BaseException as exc:  # noqa: BLE001 - report, never hide
                with lock:
                    sink.append(exc)

        return runner, lock

    # --------------------------------------------------------------- tests
    def test_concurrent_mixed_workload_keeps_accounting_exact(self):
        cache = LRUCache(maxsize=64)
        errors = []
        barrier = threading.Barrier(self.THREADS)

        def worker(tid):
            try:
                barrier.wait(timeout=30)
                for i in range(self.OPS):
                    key = (tid, i)
                    cache.put(key, (tid, i))
                    cache.get(key)                    # hit or miss
                    cache.get(("nobody", i))          # always a miss
                    if i % 10 == 0:
                        cache.delete(key)            # may already be evicted
                    self_assert = None
                    if self_assert is not None:      # keep linters honest
                        raise AssertionError
            except BaseException as exc:  # noqa: BLE001
                errors.append(exc)

        self._run([threading.Thread(target=worker, args=(t,)) for t in range(self.THREADS)])
        self.assertEqual(errors, [])

        stats = cache.stats()
        self.assertEqual(stats.puts, self.THREADS * self.OPS)
        self.assertEqual(stats.gets, self.THREADS * self.OPS * 2)
        self.assertEqual(stats.expirations, 0)
        self.assertLessEqual(stats.deletes, self.THREADS * (self.OPS // 10))
        self.assertLessEqual(stats.size, cache.maxsize)
        self.assertLessEqual(stats.live_size, stats.size)
        # Every stored entry left exactly once: eviction, expiry or deletion.
        self.assertEqual(stats.size + stats.evictions + stats.deletes + stats.expirations, stats.puts)
        self.assertEqual(stats.hits + stats.misses, stats.gets)

    def test_capacity_is_never_exceeded_while_threads_run(self):
        cache = LRUCache(maxsize=16)
        stop = threading.Event()
        violations = []
        v_lock = threading.Lock()

        def monitor():
            while not stop.is_set():
                snapshot = cache.stats()
                if snapshot.size > cache.maxsize or snapshot.live_size > snapshot.size:
                    with v_lock:
                        violations.append(snapshot)

        def worker(tid):
            for i in range(self.OPS):
                cache.put((tid, i), (tid, i))
                cache.get((tid, i))
                if i % 7 == 0:
                    cache.purge()

        watcher = threading.Thread(target=monitor, name="monitor", daemon=True)
        watcher.start()
        try:
            self._run([threading.Thread(target=worker, args=(t,)) for t in range(self.THREADS)])
        finally:
            stop.set()
            watcher.join(timeout=5)

        self.assertEqual(violations, [])
        self.assertLessEqual(cache.stats().size, cache.maxsize)

    def test_concurrent_expiry_then_purge_reclaims_everything(self):
        clock = FakeClock()
        cache = LRUCache(maxsize=1_000, ttl=1.0, clock=clock)

        def worker(tid):
            for i in range(200):
                cache.put((tid, i), (tid, i))
                cache.get((tid, i))
                if i % 10 == 9:
                    clock.advance(1.0)  # every worker pushes time forward

        self._run([threading.Thread(target=worker, args=(t,)) for t in range(self.THREADS)])

        self.assertGreater(cache.stats().expirations, 0, "no entry expired during the run")
        clock.advance(1_000.0)
        self.assertEqual(cache.purge(), cache.stats().size)
        self.assertEqual(len(cache), 0)
        self.assertEqual(cache.stats().live_size, 0)

        stats = cache.stats()
        self.assertEqual(stats.size + stats.evictions + stats.expirations, stats.puts)

    def test_observed_values_always_match_what_was_written(self):
        cache = LRUCache(maxsize=50)  # small on purpose: forces churn
        errors = []
        errors_lock = threading.Lock()
        barrier = threading.Barrier(self.THREADS)

        def worker(tid):
            try:
                barrier.wait(timeout=30)
                for i in range(self.OPS):
                    key = (tid, i)
                    cache.put(key, (tid, i))
                    value = cache.get(key)
                    # Key spaces are disjoint, so a hit must be this thread's
                    # own write; anything else is corruption or a torn read.
                    if value is not None and value != (tid, i):
                        with errors_lock:
                            errors.append(("bad value", key, value))
            except BaseException as exc:  # noqa: BLE001
                with errors_lock:
                    errors.append(exc)

        self._run([threading.Thread(target=worker, args=(t,)) for t in range(self.THREADS)])
        self.assertEqual(errors, [])
        self.assertGreater(cache.stats().evictions, 0, "eviction path was never exercised")

    def test_concurrent_get_or_set_is_consistent(self):
        cache = LRUCache(maxsize=32)
        errors = []
        errors_lock = threading.Lock()
        barrier = threading.Barrier(self.THREADS)
        produced = 0
        counter_lock = threading.Lock()

        def factory():
            nonlocal produced
            with counter_lock:
                produced += 1
            return "value"

        def worker(tid):
            try:
                barrier.wait(timeout=30)
                for i in range(self.OPS):
                    key = (tid, i)
                    value = cache.get_or_set(key, factory)
                    self.assertEqual(value, "value")
                    after = cache.get(key)
                    if after is not None and after != value:
                        with errors_lock:
                            errors.append((key, value, after))
            except BaseException as exc:  # noqa: BLE001
                with errors_lock:
                    errors.append(exc)

        self._run([threading.Thread(target=worker, args=(t,)) for t in range(self.THREADS)])
        self.assertEqual(errors, [])
        self.assertGreaterEqual(produced, 1)
        self.assertEqual(produced, self.THREADS * self.OPS, "cached hits should skip the factory")

    def test_parallel_clear_and_write_never_raises(self):
        cache = LRUCache(maxsize=32)
        errors = []
        stop = threading.Event()
        errors_lock = threading.Lock()

        def writer(tid):
            try:
                while not stop.is_set():
                    for i in range(50):
                        cache.put((tid, i), i)
                        cache.get((tid, i))
            except BaseException as exc:  # noqa: BLE001
                with errors_lock:
                    errors.append(exc)

        def clearer():
            try:
                while not stop.is_set():
                    cache.clear()
                    cache.stats()
                    cache.purge()
            except BaseException as exc:  # noqa: BLE001
                with errors_lock:
                    errors.append(exc)

        workers = [threading.Thread(target=writer, args=(t,)) for t in range(4)]
        workers.append(threading.Thread(target=clearer, name="clearer"))
        for thread in workers:
            thread.start()
        time.sleep(0.2)
        stop.set()
        self._run(workers)
        self.assertEqual(errors, [])
        self.assertLessEqual(cache.stats().size, cache.maxsize)


if __name__ == "__main__":
    unittest.main(verbosity=2)
```

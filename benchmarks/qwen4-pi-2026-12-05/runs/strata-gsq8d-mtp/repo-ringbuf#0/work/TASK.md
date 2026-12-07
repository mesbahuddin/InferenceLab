# Task

ring.py has the byte ring buffer our host-side UART simulator uses. It loses data: when it is completely full it reports itself as empty, and reads that wrap past the end of the storage come back short. Fix it so a RingBuffer(capacity) holds exactly `capacity` bytes (put() writes as many bytes as fit and returns how many; it never overwrites unread data; get(n) returns up to n bytes in FIFO order). Also add peek(n), which returns the same bytes get(n) would but without consuming them. Keep the existing public API (put, get, free, len()).

The tests are in `tests/` (run them with `python -m unittest discover -s tests -t .`). Change the code in place; you may add tests.

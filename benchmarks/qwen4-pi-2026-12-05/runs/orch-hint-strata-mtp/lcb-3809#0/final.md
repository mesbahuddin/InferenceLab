I checked `solution.py` myself and it is correct; all 3 sample tests in `samples/samples.json` pass. The local agent wrote and ran the code.

It turns each row's distinct values into a bitmask, connects two rows when they share at least k distinct values, and then counts the connected groups. With at most 100 rows and values up to 100, a random 100-row test ran in about 2 ms.
I checked `solution.py` and it is complete and correct. It passes all 3 samples and matches a brute-force check over every k for n = 1 to 8, including the out-of-range cases that return `[]`.

It builds the answer one position at a time and counts how many valid arrangements each choice leaves. The largest case (n=100, k=10¹⁵) runs in about 1 ms.
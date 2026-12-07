# Programming problem

Takahashi aggregated usage records from ticket gates.
However, he accidentally erased some records of entering and exiting stations.
He is trying to restore the erased records.

You are given a string S consisting of i and o. We want to insert zero or more characters at arbitrary positions in S so that the resulting string satisfies the following conditions:

- Its length is even, and every odd-numbered (1st, 3rd, ...) character is i while every even-numbered (2nd, 4th, ...) character is o.

Find the minimum number of characters that need to be inserted. It can be proved under the constraints of this problem that by inserting an appropriate finite number of characters, S can be made to satisfy the conditions.

Input

The input is given from Standard Input in the following format:
S

Output

Print the answer.

Constraints


- S is a string of length between 1 and 100, consisting of i and o.

Sample Input 1

ioi

Sample Output 1

1

We can insert o after the 3rd character to form ioio to satisfy the conditions. The conditions cannot be satisfied by inserting zero or fewer characters.

Sample Input 2

iioo

Sample Output 2

2

We can insert o after the 1st character and i after the 3rd character to satisfy the conditions. The conditions cannot be satisfied by inserting one or fewer characters.

Sample Input 3

io

Sample Output 3

0

S already satisfies the conditions.

## What to deliver

Write a complete Python 3 program to `solution.py`. It reads the input from stdin and writes the answer to stdout.

The sample tests are in `samples/` (`1.in` with its expected output `1.out`, and so on). Check your program on them before you finish, for example `python solution.py < samples/1.in`.

The grader also runs hidden tests with larger inputs under a time limit, so the solution must be efficient.

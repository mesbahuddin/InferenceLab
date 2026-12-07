I've written `solution.py`. It passed all 4 sample tests and agreed with a brute-force checker on 900 random small inputs. The slowest large test took about 2 ms.

It binary-searches for the smallest k. For each candidate k, it checks every index separately: can some of the query values that cover that index add up exactly to `nums[i]`? I read the code against TASK.md and found nothing wrong.
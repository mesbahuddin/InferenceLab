import random
from brute import brute
from closedform import closed_form

random.seed(11)
mm = 0
for trial in range(400):
    n = random.randint(1, 9)
    A = [random.randint(0, 1) for _ in range(n)]
    B = [random.randint(0, 1) for _ in range(n)]
    # heavy ties: small range
    C = [random.randint(1, 4) for _ in range(n)]
    b = brute(n, A, B, C)
    f = closed_form(n, A, B, C)
    if b != f:
        mm += 1
        if mm <= 8:
            print("MISMATCH", n, A, B, C, "brute:", b, "closed:", f)
print("mismatches:", mm, "/ 400")
import random, sys
seed = int(sys.argv[1])
random.seed(seed)
n = random.randint(1, 30)
M = random.randint(5, 40)
print(n)
for _ in range(n):
    L = random.randint(1, M); R = random.randint(L, M)
    print(L, R)
q = random.randint(1, 20)
print(q)
for _ in range(q):
    print(random.randint(1, M))

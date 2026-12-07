import random, subprocess, sys

def brute(s):
    while True:
        i = s.find('WA')
        if i == -1:
            return s
        s = s[:i] + 'AC' + s[i+2:]

random.seed(42)
alphabet = "WAC"
fails = 0
for t in range(500):
    n = random.randint(1, 12)
    s = ''.join(random.choice(alphabet) for _ in range(n))
    inp = subprocess.run([sys.executable, "solution.py"], input=s + "\n",
                         capture_output=True, text=True).stdout.strip()
    exp = brute(s)
    if inp != exp:
        fails += 1
        print(f"FAIL s={s} got={inp} exp={exp}")
print(f"Done: 500 random tests, {fails} failures")
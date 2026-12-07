import sys

def brute(s):
    s = list(s)
    while True:
        i = -1
        for j in range(len(s) - 1):
            if s[j] == 'W' and s[j + 1] == 'A':
                i = j
                break
        if i == -1:
            break
        s[i:i + 2] = ['A', 'C']
    return ''.join(s)

if __name__ == '__main__':
    print(brute(sys.stdin.readline().strip()))
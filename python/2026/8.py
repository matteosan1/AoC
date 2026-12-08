import time, math

from utils import readInput

def loadInput(filename: str) -> tuple:
    lines: list[str] = readInput(filename)
    seed = lines[0].split()[-1]
    start = int(lines[1].split()[-1])
    length = int(lines[2].split()[-1])
    return seed, start, length

def iterate(word, N):
    return word + "".join(reversed(word[N:N+N+1]))

def part1(input: tuple) -> None:
    # seed, start, length = input
    # word = seed
    # N = 1
    # while len(word) < (start + length)*10000:
    #     word = iterate(word, N-1)
    #     N += 1
    print (f"🎄 Part 1: {find_pwd(*input)}", end='')

# def findIter(i, L0):
#     n = 1
#     while i > L0 + n*(n+1)//2:
#         n += 1
#     return n 

def findIter(i: int, L0: int) -> int:
    diff = i - L0
    if diff <= 0:
        return 1
    m = math.isqrt(8 * diff + 1)
    n = (m - 1) // 2
    while n * (n + 1) // 2 < diff:
        n += 1
    return n

def find_pwd(seed, start, length):
    L0 = len(seed)
    pwd = ""
    for di in range(length):
        i = start+di
        while i > L0:
            nIter = findIter(i, L0)
            i = 2*nIter - i + L0 + nIter*(nIter-1)//2
        pwd += seed[i-1]
    return pwd

def part2(input: tuple) -> None:
    seed, start, length = input
    offset = 100_000_000_000_000
    start += offset
    print (f"🎄🎅 Part 2: {find_pwd(seed, start, length)}", end='')

def main():
    title = "Day 8: Playground"
    sub = "❄ "*(len(title)//2+2)

    print()
    print(f" {title} ")
    print(sub)
    
    inputs = loadInput(r"..\..\dart\lib\inputs\2026\day08.txt")

    t0 = time.perf_counter()
    part1(inputs)
    print (f" - {time.perf_counter()-t0:.5f}")
    
    t0 = time.perf_counter()
    part2(inputs)
    print (f" - {time.perf_counter()-t0:.5f}")

if __name__ == "__main__":
    main()
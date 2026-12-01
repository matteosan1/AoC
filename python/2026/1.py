import time, math

from collections import Counter

from utils import readInput

def loadInput(filename: str) -> list:
    lines = readInput(filename)
    return lines

def part1(ids: list[str]) -> None:
    # counts = {}
    # for id in ids:
    #     counts[int(id)] = counts.get(int(id), 0) + 1
    # counts = dict(sorted(counts.items(), key=lambda item: item[1], reverse=True))
    counts = Counter(int(raw_id) for raw_id in ids)
    top_3_keys = [num for num, _ in counts.most_common(3)]
    #print (f"🎄 Part 1: {math.prod(list(counts.keys())[:3])}")
    print (f"🎄 Part 1: {math.prod(top_3_keys)}")

def part2(ids: list[str]) -> None:
    counts = {}
    for id in ids:
        counts[int(id)] = counts.get(int(id), 0) + 1
    counts = dict(sorted(counts.items(), key=lambda item: item[1], reverse=False))
    print (f"🎄🎅 Part 2: {math.prod(list(counts.keys())[:3])}")

def main():
    title = "Day 1: Dusty Shed"
    sub = "❄ "*(len(title)//2-1+2)

    print()
    print(f" {title} ")
    print(sub)
    
    inputs = loadInput(r"..\..\dart\lib\inputs\2026\day01.txt")
    
    t0 = time.perf_counter()
    part1(inputs)
    print ("Time: {:.5f}".format(time.perf_counter()-t0))
    
    t0 = time.perf_counter()
    part2(inputs)
    print ("Time: {:.5f}".format(time.perf_counter()-t0))

if __name__ == "__main__":
    main()
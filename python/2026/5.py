import time, re

from itertools import product
from collections import deque

from utils import readInput

def loadInput(filename: str) -> list[tuple]:
    lines = readInput(filename)
    items = re.findall(r"\[([^\]]+)\]", lines[0])
    keypads = []
    for item in items:
        if item == 'bksp':
            keypads.append(('bksp', None))
        elif item == 'oct':
            keypads.append(('oct', None))
        elif "/" in item:
            vals = item.split("/")
            keypads.append(('/', int(vals[1])))
        elif "*" in item:
            vals = item.split("*")
            keypads.append(('*', int(vals[1])))
        elif "->" in item:
            vals = item.split("->")
            keypads.append(('->', (vals[0], vals[1])))
        else:
            keypads.append(('add', int(item)))
    return keypads

def pressed(display: int, comb: tuple) -> int:
    op, arg = comb
    if op == 'add':
        if display == 0:
            return arg
        return display * 10 + comb[1]
    elif op == '->':
        src, dst = arg
        if display == 0:
            return int(dst)
        return int(str(display).replace(src, dst))
    elif op == 'oct':
        return int(format(display, "o"))#int(oct(int(display)).removeprefix("0o"))
    elif op == 'bksp':
        return display//10
    elif op == '/':
        return display//arg
    elif op == '*':
        return display*arg
    return display

def part1(keypads: list[tuple]) -> None:
    times = {0}
    for k in (1, 2, 3):
        for combs in product(keypads, repeat=k):
            display = 0
            for key in combs:
                display = pressed(display, key)
            times.add(display)
    print (f"🎄 Part 1: {sum(times)}")

def part2(keypads: list[tuple]) -> None:
    visited: set[int] = {0}
    queue: deque[int] = deque([0])

    while queue:
        display = queue.popleft()

        for key in keypads:
            next_val = pressed(display, key)

            if next_val > 9999:
                next_val = display

            if next_val not in visited:
                visited.add(next_val)
                queue.append(next_val)
    print (f"🎄🎅 Part 2: {sum(visited)}")

def main():
    title = "Day 5: Rhythmic Factory"
    sub = "❄ "*(len(title)//2-1+2)

    print()
    print(f" {title} ")
    print(sub)

    t0 = time.perf_counter()
    inputs = loadInput(r"..\..\dart\lib\inputs\2026\day05.txt")
    print ("Loding Time: {:.5f}".format(time.perf_counter()-t0))

    t0 = time.perf_counter()
    part1(inputs)
    print ("Time: {:.5f}".format(time.perf_counter()-t0))

    t0 = time.perf_counter()
    part2(inputs)
    print ("Time: {:.5f}".format(time.perf_counter()-t0))

if __name__ == "__main__":
    main()

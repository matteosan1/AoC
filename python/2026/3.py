import time

from utils import readInput

def loadInput(filename: str) -> tuple:
    mappa = {}
    lines = readInput(filename)
    for y in range(len(lines)):
        for x in range(len(lines[y])):
            if lines[y][x] == '#':
                mappa[complex(x, y)] = 1
    return (len(lines[0]), len(lines), mappa)
       
def part1(input: tuple) -> None:
    xmax, ymax, forest = input
    n_squares = 0
    for y in range(ymax):
        for x1 in range(xmax-1):
            if complex(x1, y) in forest:                
                for x2 in range(x1+1, xmax):                    
                    if complex(x2, y) in forest:
                        dist = x2 - x1
                        if complex(x1, y+dist) in forest and complex(x2, y+dist) in forest:
                            n_squares += 1    

    print (f"🎄 Part 1: {n_squares}")

def part2(input: tuple) -> None:
    xmax, ymax, forest = input
    trees = list(forest.keys())
    n = len(trees)
    n_squares = 0

    for i in range(n):
        p1 = trees[i]
        for j in range(n):
            if i == j:
                continue
            p2 = trees[j]
            v = p2 - p1

            includi_ruotati = True
            if not includi_ruotati:
                if v.real != 0 and v.imag != 0:
                    continue
            
                if not (v.real > 0 and v.imag == 0):
                    continue

            rot = v * 1j
            p3 = p2 + rot
            p4 = p1 + rot

            if p3 in forest and p4 in forest:
                k1 = (p1.real, p1.imag)
                if (k1 < (p2.real, p2.imag) and k1 < (p3.real, p3.imag) and k1 < (p4.real, p4.imag)):
                    n_squares += 1
    print (f"🎄🎅 Part 2: {n_squares}")

def main():
    title = "Day 3: Foggy Forest"
    sub = "❄ "*(len(title)//2-1+2)

    print()
    print(f" {title} ")
    print(sub)
    
    inputs = loadInput(r"..\..\dart\lib\inputs\2026\day03.txt")
    
    t0 = time.perf_counter()
    part1(inputs)
    print ("Time: {:.5f}".format(time.perf_counter()-t0))
    
    t0 = time.perf_counter()
    part2(inputs)
    print ("Time: {:.5f}".format(time.perf_counter()-t0))

if __name__ == "__main__":
    main()
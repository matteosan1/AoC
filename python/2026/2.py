import time, re

from utils import readInput

mapping = {'r':0, 'o':1, 'y':2, 'g':3, 'b':4, 'v':5}

def loadInput(filename: str) -> list[int]:
    lines = readInput(filename)    
    program = [0]
    for code in lines[0]:
      program.append(mapping[code])
    return program
    
def part1(program: list[int]) -> None:
    distance = program[0]
    
    for i in range(1, len(program)):
        diff = program[i] - program[i-1]
        if diff <= 0: distance += len(mapping)
        distance += diff

    print (f"🎄 Part 1: {distance}")

def part2(program: list[int]) -> None:
    occurrencies = [0 for _ in range(len(mapping))]
   
    for n in program: occurrencies[n] += 1
    
    current = 0
    occurrencies[0] -= 1
    distance = current
    prev = current

    for i in range(1, len(program)):
        while occurrencies[current] == 0:
            current = (current - 1) % len(mapping)
        occurrencies[current] -= 1

        diff = current - prev
        if diff <= 0: diff += len(mapping)
        distance += diff
        prev = current

    print (f"🎄🎅 Part 2: {distance}")

def main():
    title = "Day 2: Fulminating Farmland"
    sub = "❄ "*(len(title)//2-1+2)

    print()
    print(f" {title} ")
    print(sub)
    
    inputs = loadInput(r"..\..\dart\lib\inputs\2026\day02.txt")
    
    t0 = time.perf_counter()
    part1(inputs)
    print ("Time: {:.5f}".format(time.perf_counter()-t0))
    
    t0 = time.perf_counter()
    part2(inputs)
    print ("Time: {:.5f}".format(time.perf_counter()-t0))

if __name__ == "__main__":
    main()



#   @override
#   Object? part1(covariant List<int> program) {    
#     int distance = program[0];
    
#     for (int i=1; i<program.length; i++) {
#       final diff = program[i] - program[i-1];
#       if (diff <= 0) distance += mapping.length;
#       distance += diff;
#     }
#     return distance;
#   }

#   @override
#   Object? part2(covariant List<int> input) {
#     final int k = mapping.length;
#     List<int> occurrencies = List<int>.filled(k, 0);
    
#     for (final n in input) {
#       occurrencies[n] += 1;
#     }
    
#     int current = 0;    
#     occurrencies[0]--;
#     int distance = current;
#     int prev = current;

#     for (int i=1; i<input.length; i++) {
#       while (occurrencies[current] == 0) {
#         current = (current - 1) % k;
#       }
#       occurrencies[current]--;

#       int diff = current - prev;
#       if (diff <= 0) diff += k;
#       distance += diff;
#       prev = current;
#     }
#     return distance;
#   }
# }

import time

from utils import readInput

def loadInput(filename: str) -> list[str]:
    return readInput(filename)

def is_valid_period(barcode, k):
    for i in range(k):        
        group = {ch for ch in barcode[i::k] if ch != "?"}
        if len(group) > 1: return False
    return True
    
def part1(barcodes: list[str]):
    minimum_instructions = 0
    for barcode in barcodes:
        for k in range(1, len(barcode)+1):
            if is_valid_period(barcode, k):
                minimum_instructions += k
                break
    print (f"🎄 Part 1: {minimum_instructions}", end='')

def part2(barcodes: list[str]):
    barcode = "".join(barcodes)
    for k in range(1, len(barcode)+1):
        if is_valid_period(barcode, k):  
            print (f"🎄🎅 Part 2: {k}", end='')
            break

def main():
    title = "Day 4: Perilous Pier"
    sub = "❄ "*(len(title)//2+2)

    print()
    print(f" {title} ")
    print(sub)
    
    inputs = loadInput(r"..\..\dart\lib\inputs\2026\day04.txt")
    
    t0 = time.perf_counter()
    part1(inputs)
    print (" - {:.5f}".format(time.perf_counter()-t0))
    
    t0 = time.perf_counter()
    part2(inputs)
    print (" - {:.5f}".format(time.perf_counter()-t0))

if __name__ == "__main__":
    main()
import time, math

from collections import defaultdict, deque
from typing import Callable

from utils import readInput

def loadInput(filename: str) -> dict:
    lights = defaultdict(list)
    lines = readInput(filename)
    for line in lines:
        parts = line.split("-")
        out = list(map(int, parts[1].split(",")))
        lights[int(parts[0])].extend(out)
        for light in out:
            lights[light].append(int(parts[0]))
    return lights

def bfs_dist(adj: dict[int, set[int]], start: int) -> dict[int, int]:
    dist = {start: 0}
    q = deque([start])
    while q:
        u = q.popleft()
        nd = dist[u] + 1
        for v in adj[u]:
            if v not in dist:
                dist[v] = nd
                q.append(v)
    return dist

def build_grid_coords(adj: dict[int, set[int]],) -> tuple[dict[int, tuple[int, int]], list[list[int]]] | None:
    n = math.isqrt(len(adj))
    deg2 = [u for u, nbrs in adj.items() if len(nbrs) == 2]
    dists = {u: bfs_dist(adj, u) for u in deg2}
    edges = [(u, v) for u in adj for v in adj[u] if u < v]

    best_pos: dict[int, tuple[int, int]] | None = None
    best_grid: list[list[int]] | None = None
    best_bad = 10**9

    for a in deg2:
        da = dists[a]
        if len(da) != len(adj):
            continue

        for b in deg2:
            if a == b:
                continue
            db = dists[b]
            if len(db) != len(adj):
                continue

            grid: list[list[int | None]] = [[None] * n for _ in range(n)]
            pos: dict[int, tuple[int, int]] = {}
            valid = True

            for node in adj:
                num_r = da[node] + db[node] - (n - 1)
                num_c = da[node] - db[node] + (n - 1)
                if num_r % 2 != 0 or num_c % 2 != 0:
                    valid = False
                    break

                r, c = num_r // 2, num_c // 2
                if not (0 <= r < n and 0 <= c < n) or grid[r][c] is not None:
                    valid = False
                    break

                grid[r][c] = node
                pos[node] = (r, c)

            if not valid:
                continue

            full_grid: list[list[int]] = [[cell for cell in row if cell is not None] for row in grid]
            bad = sum(abs(pos[u][0] - pos[v][0]) + abs(pos[u][1] - pos[v][1]) != 1 for u, v in edges)
            if bad < best_bad:
                best_bad = bad
                best_pos = pos
                best_grid = full_grid
            if bad == 0:
                if best_pos is not None and best_grid is not None:
                    return best_pos, best_grid

    if best_pos is not None and best_grid is not None:
        return best_pos, best_grid
    return None

def find_center(grid: list[list[int]]) -> int:
    n = len(grid)
    mid = n // 2
    return grid[mid][mid]

def part1(lights: dict[int, set[int]]):
    built = build_grid_coords(lights)
    if built is None:
        return None
    pos, grid = built
    print (f"🎄 Part 1: {find_center(grid)}", end='')
    return pos

TRANSFORMS: list[Callable[[int, int], tuple[int, int]]] = [
    lambda r, c: (r, c),  # 0°
    lambda r, c: (c, -r),  # 90° orario
    lambda r, c: (-r, -c),  # 180°
    lambda r, c: (-c, r),  # 270° orario
    lambda r, c: (r, -c),  # flip orizzontale
    lambda r, c: (-r, c),  # flip verticale
    lambda r, c: (c, r),  # trasposta (diagonale principale)
    lambda r, c: (-c, -r),  # anti-trasposta (anti-diagonale)
]

def align_grid(coords: dict[int, tuple[int, int]], targets: dict[int, tuple[int, int]] = {1: (47, 30), 2: (29, 59), 3: (56, 35)},) \
    -> tuple[dict[int, tuple[int, int]], tuple[int, int, int]]:
    for idx, fn in enumerate(TRANSFORMS):
        offsets = {
            node: (targets[node][0] - fn(*coords[node])[0], targets[node][1] - fn(*coords[node])[1])
            for node in targets
            if node in coords
        }
        unique_offsets = set(offsets.values())
        if len(unique_offsets) == 1:
            off_r, off_c = next(iter(unique_offsets))
            aligned = {node: (fn(*pos)[0] + off_r, fn(*pos)[1] + off_c)
                for node, pos in coords.items()}
            return aligned, (idx, off_r, off_c)
    raise ValueError("Nessuna trasformazione diedrale allinea i nodi target.")

def part2(pos):
    aligned, _ = align_grid(pos)
    print (f"🎄🎅 Part 2: {aligned[2026]}", end='')

def main():
    title = "Day 6: Obscured Airfield"
    sub = "❄ "*(len(title)//2+2)

    print()
    print(f" {title} ")
    print(sub)
    
    inputs = loadInput(r"..\..\dart\lib\inputs\2026\day06.txt")
    
    t0 = time.perf_counter()
    pos = part1(inputs)
    print (" - {:.5f}".format(time.perf_counter()-t0))
    
    t0 = time.perf_counter()
    part2(pos)
    print (" - {:.5f}".format(time.perf_counter()-t0))

if __name__ == "__main__":
    main()
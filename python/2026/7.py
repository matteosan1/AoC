import time, numpy as np, re

from copy import deepcopy
from scipy import sparse
from scipy.sparse.linalg import lsqr

from utils import readInput

def loadInput(filename: str) -> tuple:
    lines = readInput(filename)
    points: dict[str, int] = {}

    def idx(name: str) -> int:
        if name not in points:
            points[name] = len(points)
        return points[name] 
    
    parsed = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if m := re.fullmatch(r"(\S+)\s+is at\s+(-?\d+),(-?\d+)", line):
            p, px, py = m.group(1), int(m.group(2)), int(m.group(3))
            idx(p)
            parsed.append(("at", p, px, py))
        elif m := re.fullmatch(r"(\S+)\s+is\s+([+-]?\d+),([+-]?\d+)\s+from\s+(\S+)", line):
            dst, dx, dy, src = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)
            idx(dst); idx(src)
            parsed.append(("from", dst, dx, dy, src))
        elif m := re.fullmatch(r"(\S+)\s+is between\s+(\S+)\s+and\s+(\S+)", line):
            mid, a, b = m.group(1), m.group(2), m.group(3)
            idx(mid); idx(a); idx(b)
            parsed.append(("between", mid, a, b))
        else:
            raise ValueError(f"Unrecognized instruction: {line}")
    return points, parsed

def part1(points: dict[str, int], parsed: list[tuple]) -> None:
    coords: dict[str, tuple[float, float]] = {}
    remaining = deepcopy(parsed)

    while len(remaining) > 0 and "SHOVEL" not in coords:
        to_remove: list[int] = []

        for i, val in enumerate(remaining):
            kind = val[0]
            if kind == "at":
                _, p, px, py = val
                coords[p] = (float(px), float(py))
                to_remove.append(i)
            elif kind == "from":
                _, dst, dx, dy, src = val
                if src in coords:
                    coords[dst] = (coords[src][0] + dx, coords[src][1] + dy)
                    to_remove.append(i)
            elif kind == "between":
                _, mid, a, b = val
                if a in coords and b in coords:
                    coords[mid] = (
                        (coords[a][0] + coords[b][0]) / 2,
                        (coords[a][1] + coords[b][1]) / 2,
                    )
                    to_remove.append(i)

        if not to_remove:
            break

        for i in reversed(to_remove):
            del remaining[i]
    print(f"🎄 Part 1: {int(coords['SHOVEL'][0])},{int(coords['SHOVEL'][1])}")

def part2(points: dict[str, int], parsed: list[tuple]) -> None:
    target = "X"
    if target not in points:
        raise KeyError(f"Target {target!r} not found in instructions")

    n = len(points)
    data_x, rows_x, cols_x = [], [], []
    data_y, rows_y, cols_y = [], [], []
    rhs_x, rhs_y = [], []

    def add_eq(data_list: list[float], rows_list: list[int], cols_list: list[int],
               rhs_list: list[float], row_idx: int, terms: dict[int, float], b_val: float,) -> None:
        for col, val in terms.items():
            data_list.append(val)
            rows_list.append(row_idx)
            cols_list.append(col)
        rhs_list.append(b_val)

    row_i = 0
    for item in parsed:
        kind = item[0]
        if kind == "at":
            _, p, px, py = item
            i = points[p]
            add_eq(data_x, rows_x, cols_x, rhs_x, row_i, {i: 1.0}, float(px))
            add_eq(data_y, rows_y, cols_y, rhs_y, row_i, {i: 1.0}, float(py))
            row_i += 1
        elif kind == "from":
            _, dst, dx, dy, src = item
            i_dst, i_src = points[dst], points[src]
            add_eq(data_x, rows_x, cols_x, rhs_x, row_i, {i_dst: 1.0, i_src: -1.0}, float(dx))
            add_eq(data_y, rows_y, cols_y, rhs_y, row_i, {i_dst: 1.0, i_src: -1.0}, float(dy))
            row_i += 1
        elif kind == "between":
            _, mid, a, b = item
            i_mid, i_a, i_b = points[mid], points[a], points[b]
            add_eq(data_x, rows_x, cols_x, rhs_x, row_i, {i_mid: 2.0, i_a: -1.0, i_b: -1.0}, 0.0)
            add_eq(data_y, rows_y, cols_y, rhs_y, row_i, {i_mid: 2.0, i_a: -1.0, i_b: -1.0}, 0.0)
            row_i += 1

    ax = sparse.coo_matrix((data_x, (rows_x, cols_x)), shape=(row_i, n)).tocsr()
    ay = sparse.coo_matrix((data_y, (rows_y, cols_y)), shape=(row_i, n)).tocsr()
    bx = np.array(rhs_x, dtype=np.float64)
    by = np.array(rhs_y, dtype=np.float64)

    sol_x = lsqr(ax, bx, atol=1e-12, btol=1e-12, iter_lim=100_000)[0]
    sol_y = lsqr(ay, by, atol=1e-12, btol=1e-12, iter_lim=100_000)[0]

    t_idx = points[target]
    x, y = int(round(sol_x[t_idx])), int(round(sol_y[t_idx]))
    print(f"🎄🎅 Part 2: {x},{y}")

def main():
    title = "Day 7: Lava Flows"
    sub = "❄ "*(len(title)//2-1+2)

    print()
    print(f" {title} ")
    print(sub)

    t0 = time.perf_counter()
    inputs = loadInput(r"..\..\dart\lib\inputs\2026\day07.txt")
    print ("Loding Time: {:.5f}".format(time.perf_counter()-t0))

    t0 = time.perf_counter()
    part1(*inputs)
    print ("Time: {:.5f}".format(time.perf_counter()-t0))

    t0 = time.perf_counter()
    part2(*inputs)
    print ("Time: {:.5f}".format(time.perf_counter()-t0))

if __name__ == "__main__":
    main()
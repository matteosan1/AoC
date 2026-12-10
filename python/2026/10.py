import time, math, heapq, itertools

from collections import deque

from utils import readInputWithBlank, DIRECTIONS

def loadInput(filename: str) -> tuple:
    zones = []
    starts = []
    shelters = []

    lines = readInputWithBlank(filename)
    zone = {}
    start = []
    shelter = []
    y = 0
    for line in lines:
        if line == "":
            zones.append(zone)
            starts.append(start)
            shelters.append(shelter)
            zone = {}
            start = []
            shelter = []
            
        for x in range(len(lines[y])):
            pos = complex(x, y)
            if lines[y][x] == "S":
                shelter.append(pos)
                zone[pos] = lines[y][x]
            elif lines[y][x] == "@":
                start.append(pos)
                zone[pos] = lines[y][x]
            elif lines[y][x] == ".":
                zone[pos] = lines[y][x]
            
        y += 1 
    zones.append(zone)
    starts.append(start)
    shelters.append(shelter)
    return (zones, starts, shelters)

def bfs_shortest_path(grid: dict[complex, str], start: complex, goals: list[complex]) -> tuple[int, list[complex]]:
    queue: deque[complex] = deque([start])
    parent: dict[complex, complex|None] = {start: None}
    dist: dict[complex, int] = {start: 0}

    while queue:
        pos = queue.popleft()

        if pos in goals:
            path: list[complex] = []
            curr: complex | None = pos
            while curr is not None:
                path.append(curr)
                curr = parent[curr]
            path.reverse()
            return dist[pos], path

        for dir in DIRECTIONS:
            nxt = pos + dir
            if nxt in grid and nxt not in parent:
                parent[nxt] = pos
                dist[nxt] = dist[pos] + 1
                queue.append(nxt)
    return (0, [])

def part1(zones: list, starts: list, shelters: list) -> None:
    lengths = []
    for i in range(len(zones)):
        lengths.append(0)
        for j in range(len(starts[i])):
            path = bfs_shortest_path(zones[i], starts[i][j], shelters[i])
            lengths[-1] += path[0]
    print (f"🎄 Part 1: {math.prod(lengths)}")

def shelter_distances(grid: dict[complex, str], goals: list[complex],) -> dict[complex, int]:
    dist: dict[complex, int] = {}
    queue: deque[complex] = deque()

    for g in goals:
        if g in grid and g not in dist:
            dist[g] = 0
            queue.append(g)

    while queue:
        pos = queue.popleft()
        nd = dist[pos] + 1
        for d in DIRECTIONS:
            prev = pos - d
            if prev in grid and prev not in dist:
                dist[prev] = nd
                queue.append(prev)
    return dist

# def bfs_broadcast_astar(grids: list[dict[complex, str]], starts: list[complex], goals: list[complex],
#                         heuristics: list[dict[complex, int]]) -> int:
#     # goal_set = set(goals)
#     init_state = tuple(starts)
#     # heuristics = [shelter_distances(g, goals) for g in grids]

#     h0 = max(heuristics[j].get(init_state[j], 10**9) for j in range(len(init_state)))
#     counter = itertools.count()
#     pq: list[tuple[int, int, int, tuple[complex, ...]]] = [(h0, 0, next(counter), init_state)]
#     best_cost: dict[tuple[complex, ...], int] = {init_state: 0}

#     while pq:
#         _, steps, _, state = heapq.heappop(pq)
#         if steps > best_cost.get(state, steps):
#             continue

#         if all(p in goals for p in state):
#             return steps

#         nxt_steps = steps + 1
#         for d in DIRECTIONS:
#             nxt_state = tuple(pos + d if (pos + d) in grids[j] else pos for j, pos in enumerate(state))

#             if nxt_steps < best_cost.get(nxt_state, 10**9):
#                 best_cost[nxt_state] = nxt_steps
#                 h = max(heuristics[j].get(nxt_state[j], 10**9) for j in range(len(nxt_state)))
#                 if h < 10**9:
#                     heapq.heappush(pq, (nxt_steps + h, nxt_steps, next(counter), nxt_state))
#     return 0

# def part2(zones: list, starts: list, shelters: list) -> None:
#     lengths: list[int] = []

#     for i in range(len(zones)):
#         robot_grids = (zones[i] if isinstance(zones[i], list) else [zones[i]] * len(starts[i])
#         )
#         heuristics = [shelter_distances(robot_grids[j], shelters[i]) for j in range(len(starts[i]))]
#         steps = bfs_broadcast_astar(robot_grids, starts[i], shelters[i], heuristics)
#         lengths.append(steps)
#     print(f"🎄🎅 Part 2: {math.prod(lengths)}")

INF = 10**9


def build_robot_tables(
    grid: dict[complex, str],
    h_map: dict[complex, int],
) -> dict[complex, dict[complex, tuple[complex, int]]]:
    """Precalcola per ogni tile e direzione: (prossima_posizione, euristica_residua)."""
    table: dict[complex, dict[complex, tuple[complex, int]]] = {}
    for pos in grid:
        by_dir: dict[complex, tuple[complex, int]] = {}
        for d in DIRECTIONS:
            nxt = pos + d
            if nxt in grid:
                by_dir[d] = (nxt, h_map.get(nxt, INF))
            else:
                by_dir[d] = (pos, h_map.get(pos, INF))
        table[pos] = by_dir
    return table


def bfs_broadcast_astar(
    grids: list[dict[complex, str]],
    starts: list[complex],
    goals: list[complex],
    heuristics: list[dict[complex, int]],
) -> int:
    goal_set = set(goals)
    init_state = tuple(starts)
    n_robots = len(init_state)

    if n_robots == 0 or all(p in goal_set for p in init_state):
        return 0

    tables = [build_robot_tables(grids[j], heuristics[j]) for j in range(n_robots)]

    h0 = max(heuristics[j].get(init_state[j], INF) for j in range(n_robots))
    if h0 >= INF:
        return 0

    counter = itertools.count()
    pq: list[tuple[int, int, int, tuple[complex, ...]]] = [(h0, 0, next(counter), init_state)]
    best_g: dict[tuple[complex, ...], int] = {init_state: 0}
    closed: set[tuple[complex, ...]] = set()

    while pq:
        _, steps, _, state = heapq.heappop(pq)

        if state in closed:
            continue
        closed.add(state)

        if all(p in goal_set for p in state):
            return steps

        nxt_steps = steps + 1
        for d in DIRECTIONS:
            nxt_list: list[complex] = []
            max_h = 0
            possible = True

            for j in range(n_robots):
                nxt_pos, nh = tables[j][state[j]][d]
                if nh >= INF:
                    possible = False
                    break
                nxt_list.append(nxt_pos)
                if nh > max_h:
                    max_h = nh

            if not possible:
                continue

            nxt_state = tuple(nxt_list)
            if nxt_state not in closed and nxt_steps < best_g.get(nxt_state, INF):
                best_g[nxt_state] = nxt_steps
                heapq.heappush(pq, (nxt_steps + max_h, nxt_steps, next(counter), nxt_state))

    return 0

INF = 10**9


def bfs_broadcast_fast(
    grids: list[dict[complex, str]],
    starts: list[complex],
    goals: list[complex],
    heuristics: list[dict[complex, int]],
) -> int:
    n_robots = len(starts)
    if n_robots == 0:
        return 0

    goal_set = set(goals)
    if all(p in goal_set for p in starts):
        return 0

    # Per ogni robot j, assegniamo un ID intero 0..M_j-1 alle sole celle raggiungibili con h < INF
    # L'ID 0 è riservato a "non raggiungibile / fuori griglia"
    robot_step: list[list[list[int]]] = []
    robot_h: list[list[int]] = []
    start_ids: list[int] = []

    for j in range(n_robots):
        grid = grids[j]
        h_map = heuristics[j]

        pos_to_id: dict[complex, int] = {}
        id_to_pos: list[complex] = [0j]  # indice 0 dummy
        h_arr: list[int] = [INF]

        for pos, h_val in h_map.items():
            if h_val < INF and pos in grid:
                idx = len(id_to_pos)
                pos_to_id[pos] = idx
                id_to_pos.append(pos)
                h_arr.append(h_val)

        s_id = pos_to_id.get(starts[j], 0)
        if s_id == 0:
            return 0
        start_ids.append(s_id)

        # step_table[u][d_idx] -> v_id
        n_dirs = len(DIRECTIONS)
        step_table: list[list[int]] = [[0] * n_dirs for _ in range(len(id_to_pos))]
        for u in range(1, len(id_to_pos)):
            pos = id_to_pos[u]
            for d_idx, d in enumerate(DIRECTIONS):
                nxt = pos + d
                v = pos_to_id.get(nxt, 0)
                step_table[u][d_idx] = v if v != 0 else u

        robot_step.append(step_table)
        robot_h.append(h_arr)

    init_state = tuple(start_ids)
    h0 = max(robot_h[j][init_state[j]] for j in range(n_robots))
    s0 = sum(robot_h[j][init_state[j]] for j in range(n_robots))

    counter = itertools.count()
    pq: list[tuple[int, int, int, int, tuple[int, ...]]] = [
        (h0, s0, 0, next(counter), init_state)
    ]
    best_g: dict[tuple[int, ...], int] = {init_state: 0}
    closed: set[tuple[int, ...]] = set()

    n_dirs = len(DIRECTIONS)
    range_robots = range(n_robots)
    range_dirs = range(n_dirs)

    while pq:
        _, _, steps, _, state = heapq.heappop(pq)

        if state in closed:
            continue
        closed.add(state)

        nxt_steps = steps + 1
        for d_idx in range_dirs:
            nxt_state = tuple(robot_step[j][state[j]][d_idx] for j in range_robots)
            max_h = 0
            sum_h = 0
            for j in range_robots:
                hv = robot_h[j][nxt_state[j]]
                sum_h += hv
                if hv > max_h:
                    max_h = hv

            if max_h == 0:
                return nxt_steps

            if nxt_state not in closed and nxt_steps < best_g.get(nxt_state, INF):
                best_g[nxt_state] = nxt_steps
                heapq.heappush(pq, (nxt_steps + max_h, sum_h, nxt_steps, next(counter), nxt_state))

    return 0

def part2(zones: list, starts: list, shelters: list) -> None:
    lengths: list[int] = []

    for i in range(len(zones)):
        if isinstance(zones[i], list):
            robot_grids = zones[i]
            heuristics = [
                shelter_distances(robot_grids[j], shelters[i])
                for j in range(len(starts[i]))
            ]
        else:
            robot_grids = [zones[i]] * len(starts[i])
            shared_h = shelter_distances(zones[i], shelters[i])
            heuristics = [shared_h] * len(starts[i])

        steps = bfs_broadcast_fast(robot_grids, starts[i], shelters[i], heuristics)
        lengths.append(steps)

    print(f"🎄🎅 Part 2: {math.prod(lengths)}")

def main():
    title = "Day 10: Icy Expanse                                                                                                                                                      "
    sub = "❄ "*(len(title)//2-1+2)
    print()
    print(f" {title} ")
    print(sub)

    t0 = time.perf_counter()
    inputs = loadInput(r"..\..\dart\inputs\2026\day10.txt")
    print ("Loding Time: {:.5f}".format(time.perf_counter()-t0))

    t0 = time.perf_counter()
    part1(*inputs)
    print ("Time: {:.5f}".format(time.perf_counter()-t0))

    t0 = time.perf_counter()
    part2(*inputs)
    print ("Time: {:.5f}".format(time.perf_counter()-t0))

if __name__ == "__main__":
    main()
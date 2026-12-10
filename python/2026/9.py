import time

from collections import deque

from utils import readInput

TIMES = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}

DIRS = {
    "|": {"up", "down"},
    "-": {"left", "right"},
    "F": {"down", "right"},
    "7": {"down", "left"},
    "L": {"up", "right"},
    "J": {"up", "left"},
}

DELTA = {
    "up": (0, -1),
    "down": (0, 1),
    "left": (-1, 0),
    "right": (1, 0),
}

OPPOSITE = {
    "up": "down",
    "down": "up",
    "left": "right",
    "right": "left",
}


def loadInput(filename: str) -> dict[complex, str]:
    motherboard: dict[complex, str] = {}
    lines = readInput(filename)
    for y, line in enumerate(lines):
        for x, ch in enumerate(line.rstrip("\r\n")):
            if ch != "#":
                motherboard[complex(x, y)] = ch
    return motherboard


def plot_motherboard(motherboard: dict[complex, str]) -> None:
    if not motherboard:
        return
    xmax = int(max(k.real for k in motherboard))
    ymax = int(max(k.imag for k in motherboard))
    for y in range(ymax + 1):
        print("".join(motherboard.get(complex(x, y), "#") for x in range(xmax + 1)))


def is_valid_tile(motherboard: dict[complex, str], pos: complex, tile: str) -> bool:
    tile_dirs = DIRS[tile]

    for d, (dx, dy) in DELTA.items():
        nb = motherboard.get(pos + complex(dx, dy))  # None se '#' o fuori bordo
        opens_there = d in tile_dirs

        if nb in DIRS:
            nb_opens_here = OPPOSITE[d] in DIRS[nb]
            if nb_opens_here != opens_there:
                return False
        elif nb is None and opens_there:
            return False

    return True


def part1(motherboard: dict[complex, str]) -> int:
    changed = True
    while changed:
        changed = False
        updates: dict[complex, str] = {}

        for pos, val in motherboard.items():
            if val != ".":
                continue

            candidates = [
                tile for tile in TIMES
                if is_valid_tile(motherboard, pos, tile)
            ]

            if len(candidates) == 1:
                updates[pos] = candidates[0]
                changed = True

        if updates:
            motherboard.update(updates)

    # plot_motherboard(motherboard)

    total_time = sum(
        TIMES[val] * (1 + int(pos.imag) + 1000 * int(pos.real))
        for pos, val in motherboard.items()
        if val in TIMES
    )

    print(f"🎄 Part 1: {total_time}")

def resolve_forced_tiles(motherboard: dict[complex, str]) -> dict[complex, str]:
    board = dict(motherboard)
    changed = True
    while changed:
        changed = False
        updates: dict[complex, str] = {}
        for pos, val in board.items():
            if val != ".":
                continue
            candidates = [tile for tile in TIMES if is_valid_tile(board, pos, tile)]
            if len(candidates) == 1:
                updates[pos] = candidates[0]
                changed = True
        if updates:
            board.update(updates)
    return board

def is_single_full_cycle(board: dict[complex, str]) -> bool:
    traces = {pos: val for pos, val in board.items() if val in DIRS}
    n = len(traces)
    if n < 3:
        return False

    # Ogni traccia deve avere esattamente 2 connessioni valide e bidirezionali
    for pos, val in traces.items():
        valid_out = 0
        for d in DIRS[val]:
            dx, dy = DELTA[d]
            nb = pos + complex(dx, dy)
            nb_val = traces.get(nb)
            if nb_val is None or OPPOSITE[d] not in DIRS[nb_val]:
                return False
            valid_out += 1
        if valid_out != 2:
            return False

    start = next(iter(traces))
    first_dir = next(iter(DIRS[traces[start]]))
    dx, dy = DELTA[first_dir]
    nxt = start + complex(dx, dy)
    came_from = OPPOSITE[first_dir]

    visited = {start}
    curr = nxt
    steps = 1

    while curr != start:
        if curr in visited or steps > n:
            return False
        visited.add(curr)
        steps += 1

        tdirs = DIRS[traces[curr]]
        if came_from not in tdirs:
            return False
        out_dir = next(d for d in tdirs if d != came_from)
        dx, dy = DELTA[out_dir]
        curr = curr + complex(dx, dy)
        came_from = OPPOSITE[out_dir]

    return steps == n and came_from in DIRS[traces[start]]


def has_dead_end_or_conflict(board: dict[complex, str]) -> bool:
    for pos, val in board.items():
        if val == ".":
            possible = sum(
                1 for d, (dx, dy) in DELTA.items()
                if board.get(pos + complex(dx, dy)) is not None
                and (
                    board.get(pos + complex(dx, dy)) == "."
                    or OPPOSITE[d] in DIRS[board[pos + complex(dx, dy)]]
                )
            )
            if possible < 2:
                return True
        elif val in DIRS:
            for d in DIRS[val]:
                dx, dy = DELTA[d]
                nb = board.get(pos + complex(dx, dy))
                if nb is None:
                    return True
                if nb != "." and OPPOSITE[d] not in DIRS[nb]:
                    return True
    return False

def propagate_board(board: dict[complex, str]) -> dict[complex, str] | None:
    """Applica deduzioni deterministiche finché possibile. Restituisce None se c'è contraddizione."""
    b = dict(board)
    changed = True
    while changed:
        changed = False
        for pos, val in list(b.items()):
            if val == ".":
                candidates = [t for t in TIMES if is_valid_tile(b, pos, t)]
                if not candidates:
                    return None
                if len(candidates) == 1:
                    b[pos] = candidates[0]
                    changed = True
            elif val in DIRS:
                for d in DIRS[val]:
                    dx, dy = DELTA[d]
                    nb_pos = pos + complex(dx, dy)
                    nb = b.get(nb_pos)
                    if nb is None:
                        return None
                    if nb != "." and OPPOSITE[d] not in DIRS[nb]:
                        return None
    return b


def has_premature_subcycle(board: dict[complex, str], total_traces: int) -> bool:
    """Ritorna True se le connessioni già note formano un ciclo chiuso più corto di total_traces."""
    traces = {pos: val for pos, val in board.items() if val in DIRS}
    seen_global: set[complex] = set()

    for start, s_val in traces.items():
        if start in seen_global:
            continue
        # Seguiamo il cammino finché le uscite sono note e collegate
        for start_dir in DIRS[s_val]:
            dx, dy = DELTA[start_dir]
            nxt = start + complex(dx, dy)
            if nxt not in traces or OPPOSITE[start_dir] not in DIRS[traces[nxt]]:
                continue

            path = {start, nxt}
            prev = start
            curr = nxt
            came_from = OPPOSITE[start_dir]

            while True:
                tdirs = DIRS[traces[curr]]
                if came_from not in tdirs:
                    break
                out_dir = next(d for d in tdirs if d != came_from)
                odx, ody = DELTA[out_dir]
                after = curr + complex(odx, ody)

                if after == start:
                    # Ciclo chiuso: è valido SOLO se copre tutte le tracce
                    if len(path) < total_traces:
                        return True
                    break

                if after in path or after not in traces:
                    break
                if OPPOSITE[out_dir] not in DIRS[traces[after]]:
                    break

                path.add(after)
                prev, curr = curr, after
                came_from = OPPOSITE[out_dir]

            seen_global.update(path)

    return False

from collections import deque

EDGE_DIRS = [
    ("up", (0, -1), "down"),
    ("down", (0, 1), "up"),
    ("left", (-1, 0), "right"),
    ("right", (1, 0), "left"),
]

PAIR_TO_TILE = {
    frozenset({"up", "down"}): "|",
    frozenset({"left", "right"}): "-",
    frozenset({"down", "right"}): "F",
    frozenset({"down", "left"}): "7",
    frozenset({"up", "right"}): "L",
    frozenset({"up", "left"}): "J",
}


def _edge_key(a: complex, b: complex) -> tuple[tuple[int, int], tuple[int, int]]:
    pa = (int(a.real), int(a.imag))
    pb = (int(b.real), int(b.imag))
    return (pa, pb) if pa <= pb else (pb, pa)


def _trace_edges_from_board(board: dict[complex, str]):
    traces = {pos: val for pos, val in board.items() if val in TIMES or val == "."}
    # state: True = ON, False = OFF, None = undecided
    edge_state: dict[tuple[tuple[int, int], tuple[int, int]], bool | None] = {}
    incident: dict[complex, list[tuple[str, complex, tuple[tuple[int, int], tuple[int, int]]]]] = {
        pos: [] for pos in traces
    }

    for pos, val in traces.items():
        fixed_dirs = DIRS[val] if val in DIRS else None
        for d, (dx, dy), opp in EDGE_DIRS:
            nb = pos + complex(dx, dy)
            ek = _edge_key(pos, nb)
            incident[pos].append((d, nb, ek))

            if nb not in traces:
                edge_state[ek] = False
                continue

            if fixed_dirs is not None:
                if d in fixed_dirs:
                    if edge_state.get(ek) is False:
                        return None, None, None
                    edge_state[ek] = True
                else:
                    if edge_state.get(ek) is True:
                        return None, None, None
                    edge_state[ek] = False
            else:
                edge_state.setdefault(ek, None)

    return traces, edge_state, incident


def _propagate_edges(traces, edge_state, incident):
    es = dict(edge_state)
    changed = True
    while changed:
        changed = False
        for pos in traces:
            inc = incident[pos]
            on_count = sum(1 for _, _, ek in inc if es[ek] is True)
            open_count = sum(1 for _, _, ek in inc if es[ek] is not False)

            if on_count > 2 or open_count < 2:
                return None

            if on_count == 2:
                for _, _, ek in inc:
                    if es[ek] is None:
                        es[ek] = False
                        changed = True
            elif open_count == 2:
                for _, _, ek in inc:
                    if es[ek] is None:
                        es[ek] = True
                        changed = True
    return es


def _check_cycles_and_connectivity(traces, es, incident) -> str:
    """Ritorna 'invalid', 'solved', o 'ok'."""
    n = len(traces)
    adj_on: dict[complex, list[complex]] = {pos: [] for pos in traces}
    adj_any: dict[complex, list[complex]] = {pos: [] for pos in traces}

    for pos, inc in incident.items():
        for _, nb, ek in inc:
            st = es[ek]
            if st is True:
                adj_on[pos].append(nb)
                adj_any[pos].append(nb)
            elif st is None:
                adj_any[pos].append(nb)

    # Controlla cicli chiusi sui soli archi ON
    visited_on: set[complex] = set()
    for start in traces:
        if start in visited_on or not adj_on[start]:
            continue
        comp = []
        q = deque([start])
        visited_on.add(start)
        edge_on_count = 0
        while q:
            u = q.popleft()
            comp.append(u)
            edge_on_count += len(adj_on[u])
            for v in adj_on[u]:
                if v not in visited_on:
                    visited_on.add(v)
                    q.append(v)

        # Ogni arco ON appare due volte in adj_on
        distinct_edges = edge_on_count // 2
        if len(comp) == distinct_edges and len(comp) < n:
            return "invalid"

    # Controlla connessione globale usando archi ON + indecisi
    start = next(iter(traces))
    seen_any = {start}
    q = deque([start])
    while q:
        u = q.popleft()
        for v in adj_any[u]:
            if v not in seen_any:
                seen_any.add(v)
                q.append(v)

    if len(seen_any) < n:
        return "invalid"

    if all(len(adj_on[pos]) == 2 for pos in traces):
        return "solved" if len(visited_on) == n else "invalid"

    return "ok"



from collections import deque

EDGE_DIRS = [
    ("up", (0, -1), "down"),
    ("down", (0, 1), "up"),
    ("left", (-1, 0), "right"),
    ("right", (1, 0), "left"),
]

PAIR_TO_TILE = {
    frozenset({"up", "down"}): "|",
    frozenset({"left", "right"}): "-",
    frozenset({"down", "right"}): "F",
    frozenset({"down", "left"}): "7",
    frozenset({"up", "right"}): "L",
    frozenset({"up", "left"}): "J",
}

# Stati degli archi: -1 = OFF, 0 = UNDECIDED, 1 = ON


def _build_fast_graph(board: dict[complex, str]):
    traces = [pos for pos, val in board.items() if val in TIMES or val == "."]
    pos_to_id = {pos: i for i, pos in enumerate(traces)}
    n = len(traces)

    edge_map: dict[tuple[int, int], int] = {}
    edge_endpoints: list[tuple[int, int]] = []
    initial_state: list[int] = []

    # Per ogni nodo: lista di (dir_name, edge_id, neighbor_id)
    node_edges: list[list[tuple[str, int, int]]] = [[] for _ in range(n)]

    for u, pos in enumerate(traces):
        val = board[pos]
        fixed = DIRS[val] if val in DIRS else None

        for d, (dx, dy), _ in EDGE_DIRS:
            nb_pos = pos + complex(dx, dy)
            v = pos_to_id.get(nb_pos)
            if v is None:
                # Bordo o '#': se la traccia fissa punta qui, input incoerente
                if fixed is not None and d in fixed:
                    return None
                continue

            key = (u, v) if u < v else (v, u)
            eid = edge_map.get(key)
            if eid is None:
                eid = len(edge_endpoints)
                edge_map[key] = eid
                edge_endpoints.append(key)
                initial_state.append(0)

            node_edges[u].append((d, eid, v))

            if fixed is not None:
                req = 1 if d in fixed else -1
                if initial_state[eid] != 0 and initial_state[eid] != req:
                    return None
                initial_state[eid] = req

    return traces, node_edges, edge_endpoints, initial_state


def _propagate_fast(
    es: list[int],
    node_edges: list[list[tuple[str, int, int]]],
    edge_endpoints: list[tuple[int, int]],
) -> bool:
    """Propaga grado-2 e divieto di cicli corti in-place. Ritorna False se invalido."""
    n = len(node_edges)
    q = deque(range(n))
    in_q = [True] * n

    while q:
        u = q.popleft()
        in_q[u] = False

        inc = node_edges[u]
        on_c = 0
        open_c = 0
        for _, eid, _ in inc:
            st = es[eid]
            if st == 1:
                on_c += 1
                open_c += 1
            elif st == 0:
                open_c += 1

        if on_c > 2 or open_c < 2:
            return False

        if on_c == 2 and open_c > 2:
            for _, eid, v in inc:
                if es[eid] == 0:
                    es[eid] = -1
                    if not in_q[v]:
                        in_q[v] = True
                        q.append(v)
        elif open_c == 2 and on_c < 2:
            for _, eid, v in inc:
                if es[eid] == 0:
                    es[eid] = 1
                    if not in_q[v]:
                        in_q[v] = True
                        q.append(v)

    # Controllo cicli chiusi prematuri solo sui nodi con grado ON == 2
    visited = [False] * n
    for start in range(n):
        if visited[start]:
            continue
        # Seguiamo eventuali catene ON
        on_neighbors = [v for _, eid, v in node_edges[start] if es[eid] == 1]
        if not on_neighbors:
            continue

        visited[start] = True
        stack = [start]
        comp_nodes = 0
        comp_on_deg_sum = 0

        while stack:
            curr = stack.pop()
            comp_nodes += 1
            for _, eid, nxt in node_edges[curr]:
                if es[eid] == 1:
                    comp_on_deg_sum += 1
                    if not visited[nxt]:
                        visited[nxt] = True
                        stack.append(nxt)

        # In un ciclo chiuso ogni nodo ha grado 2 (somma gradi = 2 * comp_nodes)
        if comp_on_deg_sum == 2 * comp_nodes and comp_nodes < n:
            return False

    return True


def _is_connected_and_solved(
    es: list[int],
    node_edges: list[list[tuple[str, int, int]]],
) -> int:
    """Ritorna -1 se invalido, 1 se risolto completamente, 0 se valido ma incompleto."""
    n = len(node_edges)
    seen = [False] * n
    seen[0] = True
    q = deque([0])
    count = 1
    all_deg2 = True

    while q:
        u = q.popleft()
        on_c = 0
        for _, eid, v in node_edges[u]:
            st = es[eid]
            if st == 1:
                on_c += 1
            if st != -1 and not seen[v]:
                seen[v] = True
                count += 1
                q.append(v)
        if on_c != 2:
            all_deg2 = False

    if count < n:
        return -1
    return 1 if all_deg2 else 0


def _shaving_lookahead(
    es: list[int],
    node_edges: list[list[tuple[str, int, int]]],
    edge_endpoints: list[tuple[int, int]],
) -> bool:
    """
    1-step lookahead: per ogni arco indeciso, prova a fissarlo a ON o OFF;
    se un'ipotesi porta a contraddizione, forza l'ipotesi opposta.
    """
    m = len(es)
    while True:
        progress = False
        for eid in range(m):
            if es[eid] != 0:
                continue

            # Prova eid = 1 (ON)
            test_on = es[:]
            test_on[eid] = 1
            ok_on = _propagate_fast(test_on, node_edges, edge_endpoints) and (
                _is_connected_and_solved(test_on, node_edges) != -1
            )

            # Prova eid = -1 (OFF)
            test_off = es[:]
            test_off[eid] = -1
            ok_off = _propagate_fast(test_off, node_edges, edge_endpoints) and (
                _is_connected_and_solved(test_off, node_edges) != -1
            )

            if not ok_on and not ok_off:
                return False
            if not ok_on:
                es[eid] = -1
                if not _propagate_fast(es, node_edges, edge_endpoints):
                    return False
                progress = True
            elif not ok_off:
                es[eid] = 1
                if not _propagate_fast(es, node_edges, edge_endpoints):
                    return False
                progress = True

        if not progress:
            break
    return True


def solve_single_loop(board: dict[complex, str]) -> dict[complex, str] | None:
    built = _build_fast_graph(board)
    if built is None:
        return None
    traces, node_edges, edge_endpoints, init_es = built

    if not _propagate_fast(init_es, node_edges, edge_endpoints):
        return None
    if not _shaving_lookahead(init_es, node_edges, edge_endpoints):
        return None

    stack: list[list[int]] = [init_es]

    while stack:
        es = stack.pop()
        status = _is_connected_and_solved(es, node_edges)
        if status == -1:
            continue
        if status == 1:
            solved = dict(board)
            for u, pos in enumerate(traces):
                active_dirs = frozenset(d for d, eid, _ in node_edges[u] if es[eid] == 1)
                solved[pos] = PAIR_TO_TILE[active_dirs]
            return solved

        # Scegli un arco indeciso attaccato a un nodo che ha già 1 arco ON e solo 2 scelte rimaste
        chosen_eid = -1
        best_score = 99
        for u, inc in enumerate(node_edges):
            on_c = sum(1 for _, eid, _ in inc if es[eid] == 1)
            undec = [eid for _, eid, _ in inc if es[eid] == 0]
            if not undec:
                continue
            # Priorità massima ai nodi con grado ON == 1 (estensione diretta del percorso)
            score = len(undec) if on_c == 1 else len(undec) + 10
            if score < best_score:
                best_score = score
                chosen_eid = undec[0]
                if best_score == 2:
                    break

        if chosen_eid == -1:
            continue

        # Prova ON prima di OFF (tende a completare il loop più rapidamente)
        for val in (-1, 1):
            nxt = es[:]
            nxt[chosen_eid] = val
            if _propagate_fast(nxt, node_edges, edge_endpoints) and _shaving_lookahead(
                nxt, node_edges, edge_endpoints
            ):
                stack.append(nxt)

    return None

# def solve_single_loop(board: dict[complex, str]) -> dict[complex, str] | None:
#     traces, init_es, incident = _trace_edges_from_board(board)
#     if traces is None:
#         return None

#     prop0 = _propagate_edges(traces, init_es, incident)
#     if prop0 is None:
#         return None

#     status0 = _check_cycles_and_connectivity(traces, prop0, incident)
#     if status0 == "invalid":
#         return None

#     stack = [prop0]
#     while stack:
#         es = stack.pop()
#         status = _check_cycles_and_connectivity(traces, es, incident)
#         if status == "invalid":
#             continue
#         if status == "solved":
#             solved = dict(board)
#             for pos, inc in incident.items():
#                 active_dirs = {d for d, _, ek in inc if es[ek] is True}
#                 if len(active_dirs) != 2:
#                     solved = None
#                     break
#                 solved[pos] = PAIR_TO_TILE[frozenset(active_dirs)]
#             if solved is not None:
#                 return solved
#             continue

#         # Scegli la casella con meno lati ancora indecisi (oltre a quelli già ON)
#         best_pos = None
#         best_undecided = None
#         for pos, inc in incident.items():
#             on_c = sum(1 for _, _, ek in inc if es[ek] is True)
#             if on_c == 2:
#                 continue
#             undec = [ek for _, _, ek in inc if es[ek] is None]
#             if not undec:
#                 best_undecided = []
#                 break
#             if best_undecided is None or len(undec) < len(best_undecided):
#                 best_pos = pos
#                 best_undecided = undec

#         if not best_undecided or best_pos is None:
#             continue

#         ek = best_undecided[0]
#         for choice in (False, True):
#             nxt_es = dict(es)
#             nxt_es[ek] = choice
#             nxt_prop = _propagate_edges(traces, nxt_es, incident)
#             if nxt_prop is not None and _check_cycles_and_connectivity(traces, nxt_prop, incident) != "invalid":
#                 stack.append(nxt_prop)

#     return None

# def solve_single_loop(board: dict[complex, str]) -> dict[complex, str] | None:
#     total_traces = sum(1 for v in board.values() if v in TIMES or v == ".")
#     initial = propagate_board(board)
#     if initial is None or has_premature_subcycle(initial, total_traces):
#         return None

#     # Stack di stati (solo board quando serve ramificare)
#     stack: list[dict[complex, str]] = [initial]

#     while stack:
#         curr = stack.pop()

#         unknowns = [pos for pos, val in curr.items() if val == "."]
#         if not unknowns:
#             if is_single_full_cycle(curr):
#                 return curr
#             continue

#         # MRV: scegli la casella '.' con meno candidati validi
#         best_pos = None
#         best_cands: list[str] | None = None

#         dead_end = False
#         for pos in unknowns:
#             cands = [t for t in TIMES if is_valid_tile(curr, pos, t)]
#             if not cands:
#                 dead_end = True
#                 break
#             if best_cands is None or len(cands) < len(best_cands):
#                 best_pos = pos
#                 best_cands = cands
#                 if len(best_cands) == 1:
#                     break

#         if dead_end or best_pos is None or best_cands is None:
#             continue

#         for tile in reversed(best_cands):
#             nxt = dict(curr)
#             nxt[best_pos] = tile
#             prop = propagate_board(nxt)
#             if prop is not None and not has_premature_subcycle(prop, total_traces):
#                 stack.append(prop)

#     return None

# def solve_single_loop(board: dict[complex, str]) -> dict[complex, str] | None:
#     base = resolve_forced_tiles(board)
#     if has_dead_end_or_conflict(base):
#         return None

#     unknowns = [pos for pos, val in base.items() if val == "."]
#     if not unknowns:
#         return base if is_single_full_cycle(base) else None

#     # Stack iterativo: (index_in_unknowns, current_board_dict)
#     stack: list[tuple[int, dict[complex, str]]] = [(0, base)]

#     while stack:
#         idx, curr_board = stack.pop()

#         if idx == len(unknowns):
#             if is_single_full_cycle(curr_board):
#                 return curr_board
#             continue

#         pos = unknowns[idx]
#         candidates = [
#             tile for tile in TIMES
#             if is_valid_tile(curr_board, pos, tile)
#         ]

#         # Inseriamo in ordine inverso così il primo candidato valido viene esplorato per primo
#         for tile in reversed(candidates):
#             nxt_board = dict(curr_board)
#             nxt_board[pos] = tile
#             if not has_dead_end_or_conflict(nxt_board):
#                 stack.append((idx + 1, nxt_board))

#     return None

def compute_print_time(board: dict[complex, str]) -> int:
    return sum(
        TIMES[val] * (1 + int(pos.imag) + 1000 * int(pos.real))
        for pos, val in board.items()
        if val in TIMES
    )

def part2(motherboard: dict[complex, str]) -> int:
    partially_repaired = resolve_forced_tiles(motherboard)
    solved = solve_single_loop(partially_repaired)
    if solved is None:
        print("Nessun circuito singolo trovato.")
        return 0

    # plot_motherboard(solved)
    total_time = compute_print_time(solved)
    print(f"🎄🎅 Part 2: {total_time}")

def main():
    title = "Day 9: Playground"
    sub = "❄ "*(len(title)//2-1+2)
    print()
    print(f" {title} ")
    print(sub)

    t0 = time.perf_counter()
    inputs = loadInput(r"..\..\dart\inputs\2026\day09.txt")
    print ("Loding Time: {:.5f}".format(time.perf_counter()-t0))

    t0 = time.perf_counter()
    part1(dict(inputs))
    print ("Time: {:.5f}".format(time.perf_counter()-t0))

    t0 = time.perf_counter()
    part2(inputs)
    print ("Time: {:.5f}".format(time.perf_counter()-t0))

if __name__ == "__main__":
    main()
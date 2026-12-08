import 'dart:collection';

import '../../../base/day.dart';
import '../../utils/math_functions.dart';
import '../../utils/geometry.dart';

typedef GridCoordsResult = ({Map<int, Point> pos, List<List<int>> grid});

typedef PointTransform = Point Function(Point p);

final List<PointTransform> transforms = [
  (p) => p, // 0°
  (p) => p.rotate90Cw(), // 90° orario: (c, -r)
  (p) => Point(-p.x, -p.y), // 180°: (-r, -c)
  (p) => p.rotate90Ccw(), // 270° orario: (-c, r)
  (p) => Point(p.x, -p.y), // flip orizzontale: (r, -c)
  (p) => Point(-p.x, p.y), // flip verticale: (-r, c)
  (p) => Point(p.y, p.x), // trasposta: (c, r)
  (p) => Point(-p.y, -p.x), // anti-trasposta: (-c, -r)
];

const Map<int, Point> defaultTargets = {
  1: Point(47, 30),
  2: Point(29, 59),
  3: Point(56, 35),
};

class Day06 extends Day {
    Day06() : super(2026, 6);

    @override
    Map<int, List<int>> parser(dynamic rawInput) {
        final Map<int, List<int>> lights = {};

        for (final line in rawInput) {
            final parts = line.split('-');
            final int u = int.parse(parts[0].trim());
            final List<int> out = parts[1].split(',').map<int>((item) => int.parse(item.trim())).toList();
            lights.putIfAbsent(u, () => <int>[]).addAll(out);
            for (final int v in out) {
                lights.putIfAbsent(v, () => <int>[]).add(u);
            }
        }
        return lights;
    }

    Map<int, int> bfsDist(Map<int, Iterable<int>> adj, int start) {
        final Map<int, int> dist = {start: 0};
        final Queue<int> q = Queue<int>()..add(start);

        while (q.isNotEmpty) {
            final int u = q.removeFirst();
            final int nd = dist[u]! + 1;
            final Iterable<int>? neighbors = adj[u];
            if (neighbors == null) continue;

            for (final int v in neighbors) {
                if (!dist.containsKey(v)) {
                    dist[v] = nd;
                    q.add(v);
                }
            }
        }
        return dist;
    }

    GridCoordsResult? buildGridCoords(Map<int, List<int>> adj) {
        final int total = adj.length;
        final int n = isqrt(total);
        if (n * n != total || n == 0) return null;

        final List<int> deg2 = [for (final entry in adj.entries) if (entry.value.length == 2) entry.key,];
        final Map<int, Map<int, int>> dists = {for (final u in deg2) u: bfsDist(adj, u),};
        final List<(int, int)> edges = [for (final u in adj.keys) for (final v in adj[u]!) if (u < v) (u, v),];

        Map<int, Point>? bestPos;
        List<List<int>>? bestGrid;
        int bestBad = 1 << 60;

        for (final int a in deg2) {
            final Map<int, int>? da = dists[a];
            if (da == null || da.length != total) continue;

            for (final int b in deg2) {
                if (a == b) continue;
                final Map<int, int>? db = dists[b];
                if (db == null || db.length != total) continue;

                final List<List<int?>> grid = List.generate(n, (_) => List<int?>.filled(n, null),);
                final Map<int, Point> pos = {};
                bool valid = true;

                for (final int node in adj.keys) {
                    final int dA = da[node]!;
                    final int dB = db[node]!;
                    final int numR = dA + dB - (n - 1);
                    final int numC = dA - dB + (n - 1);

                    if (numR % 2 != 0 || numC % 2 != 0) {
                        valid = false;
                        break;
                    }

                    final int r = numR ~/ 2;
                    final int c = numC ~/ 2;

                    if (r < 0 || r >= n || c < 0 || c >= n || grid[r][c] != null) {
                        valid = false;
                        break;
                    }

                    grid[r][c] = node;
                    pos[node] = Point(r, c);
                }

                if (!valid) continue;

                final List<List<int>> fullGrid = [for (final row in grid) [for (final cell in row) cell!],];

                int bad = 0;
                for (final (int u, int v) in edges) {
                    final Point p1 = pos[u]!;
                    final Point p2 = pos[v]!;
                    if ((p1.x - p2.x).abs() + (p1.y - p2.y).abs() != 1) {
                        bad++;
                    }
                }

                if (bad < bestBad) {
                    bestBad = bad;
                    bestPos = pos;
                    bestGrid = fullGrid;
                }

                if (bad == 0) {
                    return (pos: bestPos!, grid: bestGrid!);
                }
            }
        }

        final posResult = bestPos;
        final gridResult = bestGrid;
        if (posResult != null && gridResult != null) {
            return (pos: posResult, grid: gridResult);
        }
        return null;
    }

    int findCenter(List<List<int>> grid) {
        final int n = grid.length;
        final int mid = n ~/ 2;
        return grid[mid][mid];
    }

    @override
    Object? part1(covariant Map<int, List<int>> lights) {
        final built = buildGridCoords(lights);
        if (built == null) return null;
        part1Result = built.pos;
        return findCenter(built.grid);
    }

    ({Map<int, Point> aligned, (int, int, int) meta}) alignGrid(Map<int, Point> coords, {Map<int, Point> targets = defaultTargets,}) {
        for (int idx = 0; idx < transforms.length; idx++) {
            final fn = transforms[idx];
            final Set<Point> uniqueOffsets = {};

            for (final entry in targets.entries) {
                final node = entry.key;
                final p = coords[node];
                if (p != null) {
                    uniqueOffsets.add(entry.value - fn(p));
                }
            }

            if (uniqueOffsets.length == 1) {
                final Point offset = uniqueOffsets.first;
                final Map<int, Point> aligned = {
                    for (final entry in coords.entries) entry.key: fn(entry.value) + offset,
                };
                return (aligned: aligned, meta: (idx, offset.x, offset.y));
            }
        }

        throw StateError('Nessuna trasformazione diedrale allinea i nodi target.');
    }

    @override
    Object? part2(covariant Map<int, List<int>> input) {
        final (:aligned, :meta) = alignGrid(part1Result as Map<int, Point>);
        return aligned[2026];
    }
}

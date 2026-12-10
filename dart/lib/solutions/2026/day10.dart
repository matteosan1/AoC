import 'dart:collection';

import '../../../base/day.dart';
import '../../../utils/geometry.dart';

const int kInf = 1000000000;

class ParsedInput {
    final List<Map<Point, String>> zones;
    final List<List<Point>> starts;
    final List<List<Point>> shelters;

    ParsedInput(this.zones, this.starts, this.shelters);
}

class _AStarNode {
    final int f;
    final int sumH;
    final int steps;
    final int order;
    final List<int> state;

    _AStarNode(this.f, this.sumH, this.steps, this.order, this.state);
}

class _MinHeap {
    final List<_AStarNode> _data = [];

    bool get isNotEmpty => _data.isNotEmpty;

    void push(_AStarNode node) {
        _data.add(node);
        _siftUp(_data.length - 1);
    }

    _AStarNode pop() {
        final top = _data.first;
        final last = _data.removeLast();
        if (_data.isNotEmpty) {
        _data[0] = last;
        _siftDown(0);
        }
        return top;
    }

    int _compare(_AStarNode a, _AStarNode b) {
        if (a.f != b.f) return a.f.compareTo(b.f);
        if (a.sumH != b.sumH) return a.sumH.compareTo(b.sumH);
        if (a.steps != b.steps) return a.steps.compareTo(b.steps);
        return a.order.compareTo(b.order);
    }

    void _siftUp(int idx) {
        var i = idx;
        while (i > 0) {
            final parent = (i - 1) >> 1;
            if (_compare(_data[i], _data[parent]) < 0) {
                final tmp = _data[i];
                _data[i] = _data[parent];
                _data[parent] = tmp;
                i = parent;
            } else {
                break;
            }
        }
    }

    void _siftDown(int idx) {
        var i = idx;
        final len = _data.length;
        while (true) {
            final left = (i << 1) + 1;
            final right = left + 1;
            var smallest = i;

            if (left < len && _compare(_data[left], _data[smallest]) < 0) {
                smallest = left;
            }

            if (right < len && _compare(_data[right], _data[smallest]) < 0) {
                smallest = right;
            }
      
            if (smallest != i) {
                final tmp = _data[i];
                _data[i] = _data[smallest];
                _data[smallest] = tmp;
                i = smallest;
            } else {
                break;
            }
        }
    }
}

String _encodeState(List<int> state) {
    final buf = StringBuffer();
    for (var i = 0; i < state.length; i++) {
        if (i > 0) buf.write(',');
        buf.write(state[i]);
    }
    return buf.toString();
}

class Day10 extends Day {
    Day10() : super(2026, 10);

    @override
    ParsedInput parser(dynamic rawInput) {
        final List<Map<Point, String>> zones = [];
        final List<List<Point>> starts = [];
        final List<List<Point>> shelters = [];

        Map<Point, String> zone = {};
        List<Point> start = [];
        List<Point> shelter = [];

        for (var y = 0; y < rawInput.length; y++) {
            final line = rawInput[y].replaceAll('\r', '');
            if (line.isEmpty) {
                zones.add(zone);
                starts.add(start);
                shelters.add(shelter);
                zone = {};
                start = [];
                shelter = [];
                continue;
            }

            for (var x = 0; x < line.length; x++) {
                final ch = line[x];
                final pos = Point(x, y);
                if (ch == 'S') {
                    shelter.add(pos);
                    zone[pos] = ch;
                } else if (ch == '@') {
                    start.add(pos);
                    zone[pos] = ch;
                } else if (ch == '.') {
                    zone[pos] = ch;
                }
            }
        }

        zones.add(zone);
        starts.add(start);
        shelters.add(shelter);
        return ParsedInput(zones, starts, shelters);
    }

    (int, List<Point>) bfsShortestPath(Map<Point, String> grid, Point start, List<Point> goals) {
        final goalSet = goals.toSet();
        final queue = Queue<Point>()..add(start);
        final parent = <Point, Point?>{start: null};
        final dist = <Point, int>{start: 0};

        while (queue.isNotEmpty) {
            final pos = queue.removeFirst();

            if (goalSet.contains(pos)) {
                final path = <Point>[];
                Point? curr = pos;
                while (curr != null) {
                    path.add(curr);
                    curr = parent[curr];
                }
                return (dist[pos]!, path.reversed.toList());
            }

            for (final dir in directions) {
                final nxt = pos + dir;
                if (grid.containsKey(nxt) && !parent.containsKey(nxt)) {
                    parent[nxt] = pos;
                    dist[nxt] = dist[pos]! + 1;
                    queue.add(nxt);
                }
            }
        }

        return (0, const []);
    }

    @override
    Object? part1(covariant ParsedInput input) {
        final lengths = <int>[];

        for (var i = 0; i < input.zones.length; i++) {
            var zoneSum = 0;
            for (var j = 0; j < input.starts[i].length; j++) {
                final (steps, _) = bfsShortestPath(input.zones[i], input.starts[i][j], input.shelters[i],);
                zoneSum += steps;
            }
            lengths.add(zoneSum);
        }

        return lengths.fold<int>(1, (acc, v) => acc * v);
    }

    Map<Point, int> shelterDistances(Map<Point, String> grid, List<Point> goals) {
        final dist = <Point, int>{};
        final queue = Queue<Point>();

        for (final g in goals) {
            if (grid.containsKey(g) && !dist.containsKey(g)) {
                dist[g] = 0;
                queue.add(g);
            }
        }

        while (queue.isNotEmpty) {
            final pos = queue.removeFirst();
            final nd = dist[pos]! + 1;
            for (final d in directions) {
                final prev = pos - d;
                if (grid.containsKey(prev) && !dist.containsKey(prev)) {
                    dist[prev] = nd;
                    queue.add(prev);
                }
            }
        }

        return dist;
    }
    
    int bfsBroadcastFast(List<Map<Point, String>> grids, List<Point> starts, List<Point> goals, 
                         List<Map<Point, int>> heuristics,) {
        final nRobots = starts.length;
  
        final goalSet = goals.toSet();
        if (starts.every(goalSet.contains)) return 0;

        final nDirs = directions.length;
        final robotStep = <List<List<int>>>[];
        final robotH = <List<int>>[];
        final startIds = <int>[];
    
        for (var j = 0; j < nRobots; j++) {
            final grid = grids[j];
            final Map<Point, int> hMap = heuristics[j];

            final posToId = <Point, int>{};
            final idToPos = <Point>[const Point(0, 0)]; // indice 0 dummy
            final hArr = <int>[kInf];

            hMap.forEach((pos, hVal) {
                if (hVal < kInf && grid.containsKey(pos)) {
                    final idx = idToPos.length;
                    posToId[pos] = idx;
                    idToPos.add(pos);
                    hArr.add(hVal);
                }
            });

            final sId = posToId[starts[j]] ?? 0;
            if (sId == 0) return 0;
            startIds.add(sId);

            final stepTable = List.generate(
                idToPos.length,
                (_) => List<int>.filled(nDirs, 0),
            );

            for (var u = 1; u < idToPos.length; u++) {
                final pos = idToPos[u];
                for (var dIdx = 0; dIdx < nDirs; dIdx++) {
                    final nxt = pos + directions[dIdx];
                    final v = posToId[nxt] ?? 0;
                    stepTable[u][dIdx] = v != 0 ? v : u;
                }
            }

            robotStep.add(stepTable);
            robotH.add(hArr);
        }

        var h0 = 0;
        var s0 = 0;
        for (var j = 0; j < nRobots; j++) {
            final hv = robotH[j][startIds[j]];
            s0 += hv;
            if (hv > h0) h0 = hv;
        }

        var orderCounter = 0;
        final pq = _MinHeap()..push(_AStarNode(h0, s0, 0, orderCounter++, List<int>.from(startIds)));

        final bestG = <String, int>{_encodeState(startIds): 0};
        final closed = <String>{};

        while (pq.isNotEmpty) {
            final current = pq.pop();
            final stateKey = _encodeState(current.state);

            if (closed.contains(stateKey)) continue;
            closed.add(stateKey);

            final nxtSteps = current.steps + 1;

            for (var dIdx = 0; dIdx < nDirs; dIdx++) {
                final nxtState = List<int>.filled(nRobots, 0);
                var maxH = 0;
                var sumH = 0;

                for (var j = 0; j < nRobots; j++) {
                    final nxtId = robotStep[j][current.state[j]][dIdx];
                    nxtState[j] = nxtId;
                    final hv = robotH[j][nxtId];
                    sumH += hv;
                    if (hv > maxH) maxH = hv;
                }

                if (maxH == 0) return nxtSteps;

                final nxtKey = _encodeState(nxtState);
                final prevBest = bestG[nxtKey] ?? kInf;
                if (!closed.contains(nxtKey) && nxtSteps < prevBest) {
                    bestG[nxtKey] = nxtSteps;
                    pq.push(_AStarNode(nxtSteps + maxH, sumH, nxtSteps, orderCounter++, nxtState,),);
                }
            }
        }

        return 0;
    }

    @override
    Object? part2(covariant ParsedInput input) {
        final lengths = <int>[];

        for (var i = 0; i < input.zones.length; i++) {
            final nRobots = input.starts[i].length;
            final robotGrids = List<Map<Point, String>>.filled(nRobots, input.zones[i]);
            final sharedH = shelterDistances(input.zones[i], input.shelters[i]);
            final heuristics = List.filled(nRobots, sharedH);

            final steps = bfsBroadcastFast(robotGrids, input.starts[i], input.shelters[i], heuristics,);
            lengths.add(steps);
        }

        return lengths.fold<int>(1, (acc, v) => acc * v);
    }
}

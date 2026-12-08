import 'dart:math' as math;

import '../../../base/day.dart';

typedef Instruction = (String, Object?, Object?, Object?, Object?);

class _CsrMatrix {
    final int rows;
    final int cols;
    final List<int> rowPtr;
    final List<int> colIdx;
    final List<double> values;

    _CsrMatrix({
        required this.rows,
        required this.cols,
        required this.rowPtr,
        required this.colIdx,
        required this.values,
    });

    factory _CsrMatrix.fromCoo(
        int rows,
        int cols,
        List<int> rList,
        List<int> cList,
        List<double> vList,
    ) {
        final rowPtr = List<int>.filled(rows + 1, 0);
        for (final r in rList) {
        rowPtr[r + 1]++;
        }
        for (var i = 0; i < rows; i++) {
        rowPtr[i + 1] += rowPtr[i];
        }

        final nnz = vList.length;
        final colIdx = List<int>.filled(nnz, 0);
        final values = List<double>.filled(nnz, 0.0);
        final cursor = List<int>.from(rowPtr);

        for (var k = 0; k < nnz; k++) {
        final dest = cursor[rList[k]]++;
        colIdx[dest] = cList[k];
        values[dest] = vList[k];
        }

        return _CsrMatrix(
        rows: rows,
        cols: cols,
        rowPtr: rowPtr,
        colIdx: colIdx,
        values: values,
        );
    }

    List<double> matVec(List<double> x) {
        final y = List<double>.filled(rows, 0.0);
        for (var r = 0; r < rows; r++) {
        var sum = 0.0;
        for (var idx = rowPtr[r]; idx < rowPtr[r + 1]; idx++) {
            sum += values[idx] * x[colIdx[idx]];
        }
        y[r] = sum;
        }
        return y;
    }

    List<double> matTransVec(List<double> y) {
        final x = List<double>.filled(cols, 0.0);
        for (var r = 0; r < rows; r++) {
        final yr = y[r];
        if (yr == 0.0) continue;
        for (var idx = rowPtr[r]; idx < rowPtr[r + 1]; idx++) {
            x[colIdx[idx]] += values[idx] * yr;
        }
        }
        return x;
    }
}

double _norm2(List<double> v) {
    var s = 0.0;
    for (final x in v) {
        s += x * x;
    }
    return math.sqrt(s);
}

List<double> _solveLsqr(
    _CsrMatrix a,
    List<double> b, {
    double tol = 1e-12,
    int maxIter = 100000,
    }) {
    final m = a.rows;
    final n = a.cols;
    final x = List<double>.filled(n, 0.0);

    var u = List<double>.from(b);
    var beta = _norm2(u);
    if (beta == 0.0) return x;

    for (var i = 0; i < m; i++) {
        u[i] /= beta;
    }

    var v = a.matTransVec(u);
    var alpha = _norm2(v);
    if (alpha > 0.0) {
        for (var j = 0; j < n; j++) {
        v[j] /= alpha;
        }
    }

    var w = List<double>.from(v);
    var rhobar = alpha;
    var phibar = beta;

    for (var iter = 0; iter < maxIter; iter++) {
        final av = a.matVec(v);
        for (var i = 0; i < m; i++) {
        u[i] = av[i] - alpha * u[i];
        }
        beta = _norm2(u);
        if (beta > 0.0) {
        for (var i = 0; i < m; i++) {
            u[i] /= beta;
        }
        }

        final atu = a.matTransVec(u);
        for (var j = 0; j < n; j++) {
        v[j] = atu[j] - beta * v[j];
        }
        alpha = _norm2(v);
        if (alpha > 0.0) {
        for (var j = 0; j < n; j++) {
            v[j] /= alpha;
        }
        }

        final rho = math.sqrt(rhobar * rhobar + beta * beta);
        if (rho == 0.0) break;

        final c = rhobar / rho;
        final s = beta / rho;
        final theta = s * alpha;
        rhobar = -c * alpha;
        final phi = c * phibar;
        phibar = s * phibar;

        final invRho = 1.0 / rho;
        for (var j = 0; j < n; j++) {
        x[j] += (phi * invRho) * w[j];
        w[j] = v[j] - (theta * invRho) * w[j];
        }

        if (phibar.abs() < tol && alpha < tol) break;
    }

    return x;
}

class Day07 extends Day {
    Day07() : super(2026, 7);

    @override
    (Map<String, int>, List<Instruction>) parser(dynamic rawInput) {
        final Map<String, int> points = {};
        final List<Instruction> parsed = [];
        int idx(String name) => points.putIfAbsent(name, () => points.length);
        
        final atRegex = RegExp(r'^(\S+)\s+is at\s+(-?\d+),(-?\d+)$');
        final fromRegex = RegExp(r'^(\S+)\s+is\s+([+-]?\d+),([+-]?\d+)\s+from\s+(\S+)$');
        final betweenRegex = RegExp(r'^(\S+)\s+is between\s+(\S+)\s+and\s+(\S+)$');

        for (final rawLine in rawInput) {
            final line = rawLine.trim();
           
            if (atRegex.firstMatch(line) case final m?) {
                final p = m.group(1)!;
                final px = int.parse(m.group(2)!);
                final py = int.parse(m.group(3)!);
                idx(p);
                parsed.add(('at', p, px, py, ''));
            } else if (fromRegex.firstMatch(line) case final m?) {
                final dst = m.group(1)!;
                final dx = int.parse(m.group(2)!);
                final dy = int.parse(m.group(3)!);
                final src = m.group(4)!;
                idx(dst);
                idx(src);
                parsed.add(('from', dst, dx, dy, src));
            } else if (betweenRegex.firstMatch(line) case final m?) {
                final mid = m.group(1)!;
                final a = m.group(2)!;
                final b = m.group(3)!;
                idx(mid);
                idx(a);
                idx(b);
                parsed.add(('between', mid, a, b, ''));
            } else {
                throw FormatException('Unrecognized instruction: $line');
            }
        }

        return (points, parsed);
    }

    @override
    Object? part1(covariant Object input) {
        final (Map<String, int> points, List<Instruction> parsed) = input as (Map<String, int>, List<Instruction>);
        final Map<String, (double, double)> coords = {};
        final List<Instruction> remaining = List<Instruction>.from(parsed);

        while (remaining.isNotEmpty && !coords.containsKey('SHOVEL')) {
            final List<int> toRemove = [];

            for (var i = 0; i < remaining.length; i++) {
                // final (kind, a, bVal, cVal, d) = remaining[i];
                switch (remaining[i]) {
                case ('at', final String p, final int px, final int py, _):
                    coords[p] = (px.toDouble(), py.toDouble());
                    toRemove.add(i);

                case ('from', final String dst, final int dx, final int dy, final String src):
                    if (coords[src] case final srcCoord?) {
                    coords[dst] = (srcCoord.$1 + dx, srcCoord.$2 + dy);
                    toRemove.add(i);
                    }

                case ('between', final String mid, final String p1, final String p2, _):
                    if (coords[p1] case final c1?) {
                    if (coords[p2] case final c2?) {
                        coords[mid] = ((c1.$1 + c2.$1) / 2.0, (c1.$2 + c2.$2) / 2.0);
                        toRemove.add(i);
                    }
                    }

                default:
                    break;
                }
            }

            if (toRemove.isEmpty) break;

            for (var k = toRemove.length - 1; k >= 0; k--) {
                remaining.removeAt(toRemove[k]);
            }
        }

        // final shovel = coords['SHOVEL'];
        if (coords['SHOVEL'] case (final x, final y)) return '${x.round()},${y.round()}';
        return "";
    }

    @override
    Object? part2(covariant Object input) {
        final (Map<String, int> points, List<Instruction> parsed) = input as (Map<String, int>, List<Instruction>);
        const target = 'X';
        final tIdx = points[target];
        if (tIdx == null) {
            throw StateError('Target "$target" not found in instructions');
        }

        final n = points.length;
        final rx = <int>[], cx = <int>[], vx = <double>[], bx = <double>[];
        final ry = <int>[], cy = <int>[], vy = <double>[], by = <double>[];

        void addTerm(
            List<int> rList,
            List<int> cList,
            List<double> vList,
            int row,
            int col,
            double val,
        ) {
            rList.add(row);
            cList.add(col);
            vList.add(val);
        }

        var rowI = 0;
        for (final line in parsed) {
            switch (line) {
                case ('at', final String p1, final int v1, final int v2, final String p2):
                    final i = points[p1]!;
                    addTerm(rx, cx, vx, rowI, i, 1.0);
                    addTerm(ry, cy, vy, rowI, i, 1.0);
                    bx.add(v1.toDouble());
                    by.add(v2.toDouble());
                    rowI++;
                case ('from', final String p1, final int v1, final int v2, final String p2):
                    final iDst = points[p1]!;
                    final iSrc = points[p2]!;
                    addTerm(rx, cx, vx, rowI, iDst, 1.0);
                    addTerm(rx, cx, vx, rowI, iSrc, -1.0);
                    addTerm(ry, cy, vy, rowI, iDst, 1.0);
                    addTerm(ry, cy, vy, rowI, iSrc, -1.0);
                    bx.add(v1.toDouble());
                    by.add(v2.toDouble());
                    rowI++;
                case ('between', final String p1, final int v1, final int v2, final String p2):
                    final iMid = points[p1]!;
                    final iA = points[v1.toString()]!;
                    final iB = points[v2.toString()]!;
                    addTerm(rx, cx, vx, rowI, iMid, 2.0);
                    addTerm(rx, cx, vx, rowI, iA, -1.0);
                    addTerm(rx, cx, vx, rowI, iB, -1.0);
                    addTerm(ry, cy, vy, rowI, iMid, 2.0);
                    addTerm(ry, cy, vy, rowI, iA, -1.0);
                    addTerm(ry, cy, vy, rowI, iB, -1.0);
                    bx.add(0.0);
                    by.add(0.0);
                    rowI++;                    
            }
        }

        final ax = _CsrMatrix.fromCoo(rowI, n, rx, cx, vx);
        final ay = _CsrMatrix.fromCoo(rowI, n, ry, cy, vy);

        final solX = _solveLsqr(ax, bx, tol: 1e-12, maxIter: 100000);
        final solY = _solveLsqr(ay, by, tol: 1e-12, maxIter: 100000);

        final x = solX[tIdx].round();
        final y = solY[tIdx].round();
        return '$x,$y';
    }
}
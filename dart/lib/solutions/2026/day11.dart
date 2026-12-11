import '../../../base/day.dart';

typedef Instruction = ({String type, int value, String? cond, int? condVal});
typedef _Range = ({int lo, int hi});

class Day11 extends Day {
    Day11() : super(2026, 11);

    @override
    List<Instruction> parser(dynamic rawInput) {
        List<Instruction> instr = [];
        for (final line in rawInput) {
            final parts = line.split(" ");
            late Instruction i;
            if (parts.length > 5) {
                if (parts[3] == '+') {
                    i = (type: parts[3], value: int.parse(parts[4]), cond: parts[7], condVal: int.parse(parts.last));
                } else {
                    i = (type: parts[3], value: int.parse(parts[2]), cond: parts[7], condVal: int.parse(parts.last));
                }
            } else {
                if (parts[3] == '+') {
                    i = (type: parts[3], value: int.parse(parts[4]), cond: null, condVal: null);
                } else {
                    i = (type: parts[3], value: int.parse(parts[2]), cond: null, condVal: null);
                }
            }
            instr.add(i);
        }
        return instr;
    }

    int _eval(int a, Instruction i) => i.type == '+' ? a + i.value : i.value - a;
    int _inv(int y, Instruction i) => i.type == '+' ? y - i.value : i.value - y;

    _Range _invRange(_Range r, Instruction i) {
        final a = _inv(r.lo, i);
        final b = _inv(r.hi, i);
        return a < b ? (lo: a, hi: b) : (lo: b, hi: a);
    }

    _Range? _intersect(_Range r, int minVal, int maxVal) {
        final lo = r.lo > minVal ? r.lo : minVal;
        final hi = r.hi < maxVal ? r.hi : maxVal;
        return lo <= hi ? (lo: lo, hi: hi) : null;
    }

    List<_Range> _merge(List<_Range> ranges) {
        if (ranges.length <= 1) return ranges;
        ranges.sort((a, b) => a.lo.compareTo(b.lo));
        final out = <_Range>[ranges.first];
        for (var k = 1; k < ranges.length; k++) {
            final cur = ranges[k];
            final last = out.last;
            if (cur.lo <= last.hi + 1) {
                out[out.length - 1] = (lo: last.lo, hi: cur.hi > last.hi ? cur.hi : last.hi);
            } else {
                out.add(cur);
            }
        }
        return out;
    }

    @override
    Object? part1(covariant List<Instruction> instr) {
        var acc = 2026;
        for (final i in instr) {
            final cond = i.cond;
            if (cond == null || (cond == '<' ? acc < i.condVal! : acc > i.condVal!)) {
                acc = _eval(acc, i);
            }
        }
        return acc;
    }

    @override
    Object? part2(covariant List<Instruction> instr) {
        const inf = 1 << 60;
        var ranges = <_Range>[(lo: 2026, hi: 2026)];

        for (var idx = instr.length - 1; idx >= 0; idx--) {
            final i = instr[idx];
            final next = <_Range>[];

            for (final r in ranges) {
                if (i.cond == null) {
                    next.add(_invRange(r, i));
                    continue;
                }

                final y = i.condVal!;
                final (trueMin, trueMax, falseMin, falseMax) = i.cond == '<'
                    ? (-inf, y - 1, y, inf)
                    : (y + 1, inf, -inf, y);

                final falseBranch = _intersect(r, falseMin, falseMax);
                if (falseBranch != null) next.add(falseBranch);

                final trueBranch = _intersect(_invRange(r, i), trueMin, trueMax);
                if (trueBranch != null) next.add(trueBranch);
            }
            ranges = _merge(next);
        }
        return ranges.fold<int>(0, (sum, r) => sum + (r.hi - r.lo + 1));
    }
}

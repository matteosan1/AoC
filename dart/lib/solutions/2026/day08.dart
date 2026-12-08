import '../../../base/day.dart';
import '../../utils/math_functions.dart';

typedef Input = ({String seed, int start, int length});

class Day08 extends Day {
    Day08() : super(2026, 8);

    @override
    Input parser(dynamic rawInput) {
        final String seed = rawInput[0].split(' ').last;
        final int start = int.parse(rawInput[1].split(' ').last);
        final int length = int.parse(rawInput[2].split(' ').last);

        return (seed: seed, start: start, length: length);
    }

    int findIter(int i, int l0) {
        final diff = i - l0;
        if (diff <= 0) return 1;
        final m = isqrt(8 * diff + 1);
        int n = (m - 1) ~/ 2;
        while (n * (n+1)~/ 2 < diff) {
            n += 1;
        }
        return n;
    }

    String findPwd(final String seed, final int start, final int length) {
        final int l0 = seed.length;
        String pwd = "";
        for (int d=0; d < length; d++) {
            int i = start + d;
            while (i > l0) {
                final nIter = findIter(i, l0);
                i = 2*nIter - i + l0 + nIter*(nIter-1)~/2;
            }
            pwd += seed[i-1];
        }
        return pwd;
    }

    @override
    Object? part1(covariant Input input) {
        return findPwd(input.seed, input.start, input.length);
    }

    @override
    Object? part2(covariant Input input) {
        final int offset = 100_000_000_000_000;        
        return findPwd(input.seed, input.start + offset, input.length);
    }
}

import '../../../base/day.dart';

class Day01 extends Day {
  Day01() : super(2026, 1);

  @override
  dynamic parser(dynamic rawInput) {
    return rawInput.map<int>((id) => int.parse(id)).toList();
  }

  @override
  Object? part1(covariant List<int> input) {
    final counts = <int, int>{};
    for (final n in input) {
      final prev = counts[n];
      counts[n] = prev == null ? 1 : prev + 1;
    }

    int k1 = 0, c1 = -1;
    int k2 = 0, c2 = -1;
    int k3 = 0, c3 = -1;
    
    counts.forEach((key, count) {
      if (count > c1) {
        k3 = k2; c3 = c2;
        k2 = k1; c2 = c1;
        k1 = key; c1 = count;
      } else if (count > c2) {
        k3 = k2; c3 = c2;
        k2 = key; c2 = count;
      } else if (count > c3) {
        k3 = key; c3 = count;
      }
    });
    
    return k1*k2*k3;
  }

  @override
  Object? part2(covariant List<int> input) {
    final counts = <int, int>{};
    for (final n in input) {
      counts[n] = (counts[n] ?? 0) + 1;
    }

    final sorted = counts.entries.toList()
      ..sort((a, b) {
        final freqCmp = a.value.compareTo(b.value);
        return freqCmp != 0 ? freqCmp : a.key.compareTo(b.key);
      });

    return sorted[0].key * sorted[1].key *sorted[2].key;
  }
}

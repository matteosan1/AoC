import '../../../base/day.dart';

class Day04 extends Day {
  Day04() : super(2026, 4);

  bool isValidPeriod(String barcode, int k) {
    for (int i = 0; i < k; i++) {
      final Set<String> group = <String>{};
      for (int idx = i; idx < barcode.length; idx += k) {
        final String ch = barcode[idx];
        if (ch != '?') group.add(ch);
      }
      if (group.length > 1) return false;
    }
    return true;
  }

  @override
  Object? part1(covariant List<String> barcodes) {
    int minimumInstructions = 0;
    for (final barcode in barcodes) {
      for (int k = 1; k <= barcode.length; k++) {
        if (isValidPeriod(barcode, k)) {
          minimumInstructions += k;
          break;
        }
      }
    }
    return minimumInstructions;
  }

  @override
  Object? part2(covariant List<String> barcodes) {
    final String barcode = barcodes.join();
    for (int k = 1; k <= barcode.length; k++) {
      if (isValidPeriod(barcode, k)) {
        return k;
      }
    }
    return 0;
  }
}    

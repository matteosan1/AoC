import '../../../base/day.dart';
import '../../utils/input_loader.dart';

const Map<String, int> mapping = {'r':0, 'o':1, 'y':2, 'g':3, 'b':4, 'v':5};

class Day02 extends Day {
  Day02() : super(2026, 2);

  @override
  dynamic loadInputData() {
    return loadInput(inputFilePath, (lines) => lines);
  }

  @override
  List<int> parser(dynamic rawInput) {
    List<int> program = [0];
    for (final code in rawInput.codeUnits) {
      program.add(mapping[String.fromCharCode(code)]!);
    }
    return program;
  }

  @override
  Object? part1(covariant List<int> program) {    
    int distance = program[0];
    
    for (int i=1; i<program.length; i++) {
      final diff = program[i] - program[i-1];
      if (diff <= 0) distance += mapping.length;
      distance += diff;
    }
    return distance;
  }

  @override
  Object? part2(covariant List<int> program) {
    final int k = mapping.length;
    List<int> occurrencies = List<int>.filled(k, 0);
    
    for (final n in program) {
      occurrencies[n] += 1;
    }
    
    int current = 0;    
    occurrencies[0]--;
    int distance = current;
    int prev = current;

    for (int i=1; i<program.length; i++) {
      while (occurrencies[current] == 0) {
        current = (current - 1) % k;
      }
      occurrencies[current]--;

      int diff = current - prev;
      if (diff <= 0) diff += k;
      distance += diff;
      prev = current;
    }
    return distance;
  }
}

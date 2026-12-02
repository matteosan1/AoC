import '../../../base/day.dart';
import '../../utils/input_loader.dart';
import '../../utils/geometry.dart';
import '../../utils/search_algo.dart';

class Day13 extends Day {
  Day13() : super(2016, 13);

  @override
  dynamic loadInputData() {
    return loadInput(inputFilePath, (lines) => lines);
  }
  
  @override
  int parser(dynamic rawInput) {
    return int.parse(rawInput);
  }

  int countSetBits(int n) {
    int count = 0;
    while (n > 0) {
      count += n & 1;
      n >>= 1;
    }
    return count;
  }

  bool isWall(Point p, int constant) {
    final x = p.x;
    final y = p.y;

    final val = x*x + 3*x + 2*x*y + y + y*y + constant;
    final nOnes = countSetBits(val);
    if (nOnes % 2 != 0) return true;
    return false;
  }

  @override
  Object? part1(covariant int input) {
    // final start = Point(1, 1);
    // final end = Point(31, 39);
    // final path = PathFindingBFS.findPath()
     
    //  static List<Point>? findPath(Point start, 
    //                            Point goal, 
    //                            bool Function(Point current, Point neighbor) isWalkable, 
    //                            {List<Point> allowedDirections=directions}) 
    // List<Point> minima = [];
    // for (final MapEntry(:key, :value) in input.entries) {
    //   bool isMin = directions.every((d) {
    //     final neighborKey = key + d;
    //     return !input.containsKey(neighborKey) || input[neighborKey]! >= value;
    //   });
    //   if (isMin) {
    //     riskFactor += value+1;
    //     minima.add(key);
    //   }
    // }
    // part1Result = minima;
    // return riskFactor;
  }

  @override
  Object? part2(covariant Map<Point, int> input) {
    List<int> basinSize = [];
    final floodFill = FloodFill(input);

    for (final start in part1Result as List<Point>) {
      basinSize.add(floodFill.getBasinSize(start, (neighbor) => input[neighbor] != 9));
    }

    basinSize.sort((a, b) => b.compareTo(a));
    return basinSize[0] * basinSize[1] * basinSize[2];
  }
}

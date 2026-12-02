import '../../../base/day.dart';
import '../../utils/geometry.dart';
import '../../utils/search_algo.dart';

typedef HeatMap = ({Map<Point, int> grid, Point start, Point end, List<Point> lowers});

class Day12 extends Day {
  Day12() : super(2022, 12);

  @override
  HeatMap parser(dynamic rawInput) {
    Map<Point, int> grid = {};
    late Point start;
    late Point end;
    List<Point> lowers = [];

    for (final (y, line) in rawInput.indexed) {
      for (int x=0; x<line.length; x++) {
        if (line[x] == 'S' || line[x] == 'a') {
          grid[Point(x, y)] = 'a'.codeUnitAt(0);
          lowers.add(Point(x, y));
          if (line[x] == 'S') start = Point(x, y);
        } else if (line[x] == 'E') {
          grid[Point(x, y)] = 'z'.codeUnitAt(0);
          end = Point(x, y);        
        } else {
          grid[Point(x, y)] = line.codeUnitAt(x);
        }        
      }
    }
    return (grid: grid, start: start, end: end, lowers: lowers);
  }

  @override
  Object? part1(covariant HeatMap input) {
    final path = PathFindingBFS.findPath(input.start, input.end, 
      (current, neighbor) {
        if (!input.grid.containsKey(neighbor)) return false;
        final currentHeight = input.grid[current]!;
        final neighborHeight = input.grid[neighbor]!;
        return neighborHeight <= currentHeight + 1;
      },
    );

    return path?.length;
  }

  @override
  Object? part2(covariant HeatMap input) {
    int minLength = 100000000;
    for (final start in input.lowers) {
      final path = PathFindingBFS.findPath(start, input.end, 
        (current, neighbor) {
          if (!input.grid.containsKey(neighbor)) return false;
          final currentHeight = input.grid[current]!;
          final neighborHeight = input.grid[neighbor]!;
          return neighborHeight <= currentHeight + 1;
        },
      );

      if (path != null && path.length < minLength) {
        minLength = path.length;
      }
    }

    return minLength;
  }
}

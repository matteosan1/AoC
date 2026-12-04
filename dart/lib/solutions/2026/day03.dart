import '../../../base/day.dart';
import '../../utils/geometry.dart';

class Day03 extends Day {
  Day03() : super(2026, 3);

  @override
  Set<Point> parser(dynamic rawInput) {
    final Set<Point> forest = {};

    for (var y=0; y<rawInput.length; y++) {
      for (var x=0; x<rawInput[y].length; x++) {
        if (rawInput[y][x] == '#') {
          forest.add(Point(x, y));
        }
      }
    }

    return forest;
  }

  int countAllSquares(Set<Point> points, {bool includeRotated = false}) {    
    final pts = points.toList();
    final squares = <(Point, Point, Point, Point)>{};

    void addIfSquare(Point a, Point b, Point c, Point d) {
      if (!points.contains(c) || !points.contains(d)) return;
      final s = [a, b, c, d]..sort();
      squares.add((s[0], s[1], s[2], s[3]));
    }

    for (var i = 0; i < pts.length; i++) {
      for (var j = i + 1; j < pts.length; j++) {
        final p1 = pts[i], p2 = pts[j];
        final v = p2 - p1;
        if (!includeRotated) {
          if (v.y == 0) addIfSquare(p1, p2, Point(p2.x, p2.y + v.x), Point(p1.x, p1.y + v.x));
          continue;
        }

        addIfSquare(p1, p2, p2 + Point(-v.y, v.x), p1 + Point(-v.y, v.x));
        addIfSquare(p1, p2, p2 + Point(v.y, -v.x), p1 + Point(v.y, -v.x));        
      }
    }

    return squares.length;
  }

  @override
  Object? part1(covariant Set<Point> forest) {    
    return countAllSquares(forest);
  }

  @override
  Object? part2(covariant Set<Point> forest) {
    return countAllSquares(forest, includeRotated: true);
  }
}

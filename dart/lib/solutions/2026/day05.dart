import 'dart:collection';

import '../../../base/day.dart';

class Day05 extends Day {
    Day05() : super(2026, 5);

    @override
    List<(String, Object?)> parser(dynamic rawInput) {
        final regExp = RegExp(r'\[([^\]]+)\]');
        final List<(String, Object?)> keypads = [];
        for (final match in regExp.allMatches((rawInput[0]))) {
            final item = match.group(1)!;

            if (item == 'bksp') {
                keypads.add(('bksp', null));
            } else if (item == 'oct') {
                keypads.add(('oct', null));
            } else if (item.contains('/')) {
                final vals = item.split('/');
                keypads.add(('/', int.parse(vals[1])));
            } else if (item.contains('*')) {
                final vals = item.split('*');
                keypads.add(('*', int.parse(vals[1])));
            } else if (item.contains('->')) {
                final vals = item.split('->');
                keypads.add(('->', (vals[0], vals[1])));
            } else {
                keypads.add(('add', int.parse(item)));
            }
        }
        return keypads;
    }

    int pressed(int display, (String, Object?) key) {
        switch(key) {
            case ('add', final int arg):
                if (display == 0) return arg;
                return display * 10 + arg;
            case ('->', (final String src, final String dst)):
                if (display == 0) return int.parse(dst);
                return int.parse(display.toString().replaceAll(src, dst));
            case ('oct', _):
                return int.parse(display.toRadixString(8));
            case ('bksp', _):
                return display ~/ 10;
            case('/', final int arg):
                return display ~/ arg;
            case('*', final int arg):
                return display * arg;
            default:
                return display;
        }
    }

    void addKey(List<(String, Object?)> keypads, int display, Set<int> times, int nKeys) {
        if (nKeys > 3) return;
        times.add(display);
        for (final key in keypads) {
            final nextDisplay = pressed(display, key);
            addKey(keypads, nextDisplay, times, nKeys + 1);
        }
    }

    @override
    int part1(covariant List<(String, Object?)> keypads) {
        Set<int> times = {0};
        addKey(keypads, 0, times, 0);
        return times.fold<int>(0, (int a, int b) => a + b);
    }

    @override
    int part2(covariant List<(String, Object?)> keypads) {
        final Set<int> visited = {0};
        final Queue<int> queue = Queue<int>()..add(0);

        while (queue.isNotEmpty) {
            final int display = queue.removeFirst();

            for (final key in keypads) {
                int nextVal = pressed(display, key);

                if (nextVal > 9999) nextVal = display;
                if (visited.add(nextVal)) queue.addLast(nextVal);
            }
        }

        return visited.fold<int>(0, (int sum, int value) => sum + value);
    }
}

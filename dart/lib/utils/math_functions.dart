int isqrt(int x) {
    if (x <= 1) return x < 0 ? 0 : x;
    int r = x;
    int y = (r + x ~/ r) ~/ 2;
    while (y < r) {
        r = y;
        y = (r + x ~/ r) ~/ 2;
    }
    return y;
}

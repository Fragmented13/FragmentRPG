"""The Watch Ruin's layers in letters (rows north to south, columns west to east), printed as JSON for sites.json: a tower of nine by nine.
The long way winds inside along the walls; the short way goes up the fallen south-east corner. Heights: ledge 4, loft 8, top 12."""
import json
N, H = 9, 14
C = [[[" "] * (N + 3) for _ in range(N + 2)] for _ in range(H)]      # [layer][row][col]; three columns and two rows of rubble outside
def put(l, r, c, ch):
    if 0 <= l < H and 0 <= r < N + 2 and 0 <= c < N + 3: C[l][r][c] = ch
top = {}                                                            # how high the wall still stands, by its place round the tower
for r in range(N):
    for c in range(N):
        if r in (0, N - 1) or c in (0, N - 1):
            h = 13
            if r >= 5 and c >= 6: h = 13 - 3 * ((r - 4) + (c - 5)) // 2          # the fallen corner
            if r == N - 1 and c == N - 1: h = 1
            if c == 0 and r in (3, 6): h = 12
            top[(r, c)] = max(1, h)
for l in range(H):
    for r in range(N):
        for c in range(N):
            if (r, c) in top:
                if l < top[(r, c)]: put(l, r, c, "W" if l % 4 != 3 else "S")
            else:
                put(l, r, c, ".")
for l in range(3):                                                   # the door, south, and a window over it; one to the north on each floor
    for c in (3, 4): put(l, N - 1, c, ".")
for (l, r, c) in [(6, 0, 4), (6, 0, 5), (10, 0, 3), (10, 0, 4), (6, 4, 0), (10, 5, 0), (5, 3, 8), (6, 3, 8)]: put(l, r, c, " ")
# the floors: planks on beams, layer = height - 1
def floor(h, rows, cols, miss=()):
    for r in rows:
        for c in cols:
            if (r, c) not in miss: put(h - 1, r, c, "P")
floor(4, range(1, 3), range(1, 8), {(1, 6)})
floor(8, range(6, 8), range(1, 8), {(7, 6), (7, 7), (6, 7)})
floor(12, range(1, 4), range(1, 8), {(3, 6), (3, 7), (1, 7)})
# the long way: up the west wall, along the ledge, up the east wall, along the loft, up the west wall again (stairs face the way they climb)
for k, r in enumerate(range(6, 2, -1)):                              # 1 to 4 by rows 6 to 3
    for l in range(k): put(l, r, 1, "W")
    put(k, r, 1, "N")
for k, r in enumerate(range(3, 6)):                                  # 5 to 7 by rows 3 to 5, then the loft at 8
    put(4 + k, r, 7, "s")
    if k: put(3 + k, r, 7, "B")
for k, r in enumerate(range(5, 3, -1)):                              # 9 to 11
    put(8 + k, r, 1, "N"); put(7 + k, r, 1, "B")
put(10, 4, 2, "P"); put(10, 4, 1, "N"); put(9, 4, 1, "B")
# the short way: the fallen corner as a heap outside, with gaps
for (r, c, h) in [(9, 9, 1), (9, 8, 1), (10, 7, 1), (8, 10, 2), (7, 10, 3), (7, 9, 2), (5, 10, 4), (5, 9, 4), (4, 9, 5), (2, 9, 6), (2, 10, 5)]:
    for l in range(h): put(l, r, c, "R" if l < h - 1 else "H" if (r + c) % 3 == 0 else "R")
put(3, 3, 3, " ")
put(4, 1, 2, "L"); put(12, 1, 5, "L"); put(8, 7, 2, "L"); put(0, 6, 5, "L"); put(12, 2, 2, "F")
rows = [["".join(r).rstrip() for r in l] for l in C]
LAYERS = "[\n" + ",\n".join("        " + json.dumps(l) for l in rows) + "\n      ]"
if __name__ == "__main__": print("[\n" + ",\n".join("        " + json.dumps(l) for l in rows) + "\n      ]")

"""64-Maze Blitz solver: hybrid bidirectional / single-direction BFS.

Reads a batch of mazes from /input/<id>.in, writes one shortest-path length
per maze to /output/<id>.out (or stdin/stdout when run as the sample check).

Method: breadth-first search over a wall-padded flat grid. Walls are
pre-marked in each side's visited bytearray, so a neighbour test is a single
bytearray lookup; distances live in plain int lists. Both searches expand
one level at a time from the side whose current depth is smaller, and stop
as soon as depth_front + depth_back reaches the best meeting distance found,
or as soon as either side's frontier empties (which proves unreachable).

Corridor shortcut: in a one-cell-wide corridor the frontiers stay tiny for
hundreds of levels, and the second search only adds overhead there. If both
frontiers hold at most 4 nodes for 25 levels in a row, the maze is
corridor-like, so the search continues single-direction from the front side
only, resuming from its exact current frontier and depths.
"""

import os
import sys

_WALL_TABLE = bytes(1 if i == 35 else 0 for i in range(256))  # '#' -> 1
_SMALL = 4    # frontier size that still counts as "tiny"
_STREAK = 25  # consecutive tiny levels before switching to single-direction


def solve_one(rows, sr, sc, er, ec, R, C):
    """Shortest S->E steps in one maze. rows: list of bytes, each C long."""
    stride = C + 2
    N = stride * (R + 2)
    # Padded grid: wall border, rows copied in (C-level slice assignment).
    grid = bytearray(b"#" * N)
    for r in range(R):
        grid[(r + 1) * stride + 1:(r + 1) * stride + 1 + C] = rows[r]
    wall = grid.translate(_WALL_TABLE)
    seenF = bytearray(wall)
    seenB = bytearray(wall)
    distF = [-1] * N
    distB = [-1] * N
    s = (sr + 1) * stride + sc + 1
    t = (er + 1) * stride + ec + 1
    qf = [s]
    qb = [t]
    seenF[s] = 1
    seenB[t] = 1
    distF[s] = 0
    distB[t] = 0
    hf = 0
    hb = 0
    df = 0
    db = 0
    best = -1
    streak = 0
    W = stride
    # ---- bidirectional phase ----
    while True:
        if df <= db:
            start = hf
            end = len(qf)
            if start >= end:
                return best
            d1 = df + 1
            ap = qf.append
            while hf < end:
                u = qf[hf]
                hf += 1
                v = u - W
                if not seenF[v]:
                    seenF[v] = 1
                    distF[v] = d1
                    ap(v)
                    dd = distB[v]
                    if dd >= 0:
                        c = d1 + dd
                        if best < 0 or c < best:
                            best = c
                v = u + W
                if not seenF[v]:
                    seenF[v] = 1
                    distF[v] = d1
                    ap(v)
                    dd = distB[v]
                    if dd >= 0:
                        c = d1 + dd
                        if best < 0 or c < best:
                            best = c
                v = u - 1
                if not seenF[v]:
                    seenF[v] = 1
                    distF[v] = d1
                    ap(v)
                    dd = distB[v]
                    if dd >= 0:
                        c = d1 + dd
                        if best < 0 or c < best:
                            best = c
                v = u + 1
                if not seenF[v]:
                    seenF[v] = 1
                    distF[v] = d1
                    ap(v)
                    dd = distB[v]
                    if dd >= 0:
                        c = d1 + dd
                        if best < 0 or c < best:
                            best = c
            df = d1
            if best < 0:
                if end - start <= _SMALL:
                    streak += 1
                    if streak >= _STREAK:
                        break
                else:
                    streak = 0
        else:
            start = hb
            end = len(qb)
            if start >= end:
                return best
            d1 = db + 1
            ap = qb.append
            while hb < end:
                u = qb[hb]
                hb += 1
                v = u - W
                if not seenB[v]:
                    seenB[v] = 1
                    distB[v] = d1
                    ap(v)
                    dd = distF[v]
                    if dd >= 0:
                        c = d1 + dd
                        if best < 0 or c < best:
                            best = c
                v = u + W
                if not seenB[v]:
                    seenB[v] = 1
                    distB[v] = d1
                    ap(v)
                    dd = distF[v]
                    if dd >= 0:
                        c = d1 + dd
                        if best < 0 or c < best:
                            best = c
                v = u - 1
                if not seenB[v]:
                    seenB[v] = 1
                    distB[v] = d1
                    ap(v)
                    dd = distF[v]
                    if dd >= 0:
                        c = d1 + dd
                        if best < 0 or c < best:
                            best = c
                v = u + 1
                if not seenB[v]:
                    seenB[v] = 1
                    distB[v] = d1
                    ap(v)
                    dd = distF[v]
                    if dd >= 0:
                        c = d1 + dd
                        if best < 0 or c < best:
                            best = c
            db = d1
            if best < 0:
                if end - start <= _SMALL:
                    streak += 1
                    if streak >= _STREAK:
                        break
                else:
                    streak = 0
        if best >= 0 and df + db >= best:
            return best
    # ---- single-direction continuation from the front side ----
    # best is still -1 here, so the front side has not reached E yet;
    # its queue and depths are a valid BFS state, just keep expanding it.
    while True:
        end = len(qf)
        if hf >= end:
            return -1
        d1 = df + 1
        ap = qf.append
        while hf < end:
            u = qf[hf]
            hf += 1
            v = u - W
            if not seenF[v]:
                if v == t:
                    return d1
                seenF[v] = 1
                ap(v)
            v = u + W
            if not seenF[v]:
                if v == t:
                    return d1
                seenF[v] = 1
                ap(v)
            v = u - 1
            if not seenF[v]:
                if v == t:
                    return d1
                seenF[v] = 1
                ap(v)
            v = u + 1
            if not seenF[v]:
                if v == t:
                    return d1
                seenF[v] = 1
                ap(v)
        df = d1


def solve_all(data):
    lines = data.split(b"\n")
    n = len(lines)
    i = 0
    # First line: T. Skip any leading empty lines defensively.
    while i < n and not lines[i]:
        i += 1
    T = int(lines[i])
    i += 1
    out = []
    for _ in range(T):
        while i < n and not lines[i]:
            i += 1
        R, C = lines[i].split()
        R = int(R)
        C = int(C)
        i += 1
        rows = lines[i:i + R]
        i += R
        sr = sc = er = ec = -1
        for r in range(R):
            row = rows[r]
            j = row.find(83)  # 'S'
            if j >= 0:
                sr, sc = r, j
            j = row.find(69)  # 'E'
            if j >= 0:
                er, ec = r, j
        out.append(str(solve_one(rows, sr, sc, er, ec, R, C)))
    return ("\n".join(out) + "\n").encode()


def main():
    in_path = None
    out_path = None
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    for name in names:
        if name.endswith(".in"):
            in_path = "/input/" + name
            out_path = "/output/" + name[:-3] + ".out"
            break
    if in_path is None:
        data = sys.stdin.buffer.read()
        sys.stdout.buffer.write(solve_all(data))
        return
    with open(in_path, "rb") as f:
        data = f.read()
    result = solve_all(data)
    os.makedirs("/output", exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(result)


if __name__ == "__main__":
    main()

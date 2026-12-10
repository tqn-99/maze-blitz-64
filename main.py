"""64-Maze Blitz — exact shortest path (4-directional) for up to 64 mazes.

Reads one batch from /input/<id>.in, writes one answer per maze to
/output/<id>.out. (Standard input is closed in grading, so file I/O is the
only channel; stdin is used only as a local fallback when /input is absent.)

Method: bidirectional breadth-first search over a flat grid padded with a
wall border, so neighbours need no bounds checks. The two searches expand
strictly one layer at a time, alternating sides; the first meeting of the
frontiers gives the exact shortest distance. Alternating (rather than
expanding the smaller frontier) is what keeps the first meeting optimal.
A wall-free maze is answered directly by the Manhattan distance, with no
search at all. Distances live in two array('i') tables and visited flags in
one bytearray, so per-cell work stays small.

Python 3.13, standard library only, deterministic: same input, same output.
"""

import os
import sys
from array import array

# '.' '#' 'S' 'E' -> 0 wall-free / 1 wall
_TRANS = bytes.maketrans(b".#SE", b"\x00\x01\x00\x00")


def find_case():
    """Return (input_path, output_path) for the graded case, or (None, None)
    when /input is absent (local runs fall back to stdin/stdout)."""
    try:
        names = os.listdir("/input")
    except OSError:
        return None, None
    if not names:
        return None, None
    name = names[0]
    stem = name[:-3] if name.endswith(".in") else os.path.splitext(name)[0]
    return os.path.join("/input", name), os.path.join("/output", stem + ".out")


def solve_maze(rows, r, c):
    """rows: list of R bytes objects, each C chars. Returns min steps S->E
    or -1."""
    w = c + 2
    n = (r + 2) * w
    grid = bytearray(b"\x01") * n
    s = -1
    e = -1
    walls = 0
    for i in range(r):
        row = rows[i]
        walls += row.count(b"#")
        j = row.find(b"S")
        if j >= 0:
            s = (i + 1) * w + 1 + j
        j = row.find(b"E")
        if j >= 0:
            e = (i + 1) * w + 1 + j
        grid[(i + 1) * w + 1:(i + 1) * w + 1 + c] = row.translate(_TRANS)
    if walls == 0:
        # open grid: shortest path is the Manhattan distance
        return abs(s // w - e // w) + abs(s % w - e % w)

    # bidirectional BFS, one layer per side per round
    seen = bytearray(n)  # 0 unvisited, 1 from S, 2 from E
    ds = array("i", [-1]) * n
    de = array("i", [-1]) * n
    seen[s] = 1
    ds[s] = 0
    seen[e] = 2
    de[e] = 0
    front_s = [s]
    front_e = [e]
    depth_s = 0
    depth_e = 0
    while front_s and front_e:
        # expand one layer from S
        depth_s += 1
        nxt = []
        ap = nxt.append
        for u in front_s:
            for v in (u - 1, u + 1, u - w, u + w):
                if grid[v]:
                    continue
                sv = seen[v]
                if sv == 0:
                    seen[v] = 1
                    ds[v] = depth_s
                    ap(v)
                elif sv == 2:
                    return depth_s + de[v]
        front_s = nxt
        if not front_s:
            break
        # expand one layer from E
        depth_e += 1
        nxt = []
        ap = nxt.append
        for u in front_e:
            for v in (u - 1, u + 1, u - w, u + w):
                if grid[v]:
                    continue
                sv = seen[v]
                if sv == 0:
                    seen[v] = 2
                    de[v] = depth_e
                    ap(v)
                elif sv == 1:
                    return depth_e + ds[v]
        front_e = nxt
    return -1


def solve(data):
    toks = data.split()
    t = int(toks[0])
    pos = 1
    out = []
    for _ in range(t):
        r = int(toks[pos])
        c = int(toks[pos + 1])
        pos += 2
        rows = toks[pos:pos + r]
        pos += r
        out.append(str(solve_maze(rows, r, c)))
    return out


def main():
    in_path, out_path = find_case()
    if in_path is None:
        data = sys.stdin.buffer.read()
    else:
        with open(in_path, "rb") as f:
            data = f.read()
    out = "\n".join(solve(data)) + "\n"
    if out_path is None:
        sys.stdout.write(out)
    else:
        os.makedirs("/output", exist_ok=True)
        with open(out_path, "wb") as f:
            f.write(out.encode())


if __name__ == "__main__":
    main()

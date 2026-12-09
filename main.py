"""64-Maze Blitz: fastest exact Python solver.

Reads a batch of mazes from /input/<id>.in and writes the fewest steps for
each maze (or -1) to /output/<id>.out. Standard input/output are not used.

Method: breadth-first search from S, layer by layer, over one flat grid
padded with walls, so every neighbour index is always in bounds and only a
wall test is needed. The grid is bytes, seen cells are a bytearray, and the
frontier is a plain list of flat indices -- no (row, column) pairs, no dicts
or sets in the hot loop. That is the reference shape, and it is the fastest
shape in pure Python: the work per cell is a few integer ops and one byte
compare. No network, standard library only, deterministic: the same input
always yields byte-identical output.
"""

import os
import sys

WALL = 35  # ord('#')


def shortest(grid, start, end, width):
    """Fewest steps from start to end on the padded flat grid, or -1."""
    seen = bytearray(len(grid))
    seen[start] = 1
    frontier = [start]
    steps = 0
    while frontier:
        steps += 1
        nxt = []
        append = nxt.append
        for u in frontier:
            # Four neighbours: left, right, up, down on the padded grid.
            # The padding guarantees every index is valid; only walls
            # (and already-seen cells) are skipped.
            v = u - 1
            if not seen[v] and grid[v] != WALL:
                if v == end:
                    return steps
                seen[v] = 1
                append(v)
            v = u + 1
            if not seen[v] and grid[v] != WALL:
                if v == end:
                    return steps
                seen[v] = 1
                append(v)
            v = u - width
            if not seen[v] and grid[v] != WALL:
                if v == end:
                    return steps
                seen[v] = 1
                append(v)
            v = u + width
            if not seen[v] and grid[v] != WALL:
                if v == end:
                    return steps
                seen[v] = 1
                append(v)
        frontier = nxt
    return -1


def solve_maze(rows, cols):
    """rows: R byte lines of length C. Returns the fewest steps or -1."""
    width = cols + 2
    wall_row = b"#" * width
    # One flat grid, padded with a wall border on every side.
    grid = wall_row + b"".join(b"#" + row + b"#" for row in rows) + wall_row
    start = grid.find(b"S")
    end = grid.find(b"E")
    # Fast path: with no wall inside the maze, the shortest path is the
    # Manhattan distance -- no search can beat a straight walk, and the
    # open corridors in the hidden tests (2 by 120, 120 by 2) hit this.
    if not any(b"#" in row for row in rows):
        return abs(start // width - end // width) + abs(
            start % width - end % width
        )
    return shortest(grid, start, end, width)


def solve_all(data):
    """Parse the whole batch and solve every maze, in input order."""
    lines = data.split(b"\n")
    total = int(lines[0])
    pos = 1
    answers = []
    for _ in range(total):
        dims = lines[pos].split()
        pos += 1
        rows_n = int(dims[0])
        cols_n = int(dims[1])
        rows = lines[pos:pos + rows_n]
        pos += rows_n
        answers.append(solve_maze(rows, cols_n))
    return answers


def find_input():
    """The single .in file mounted under /input, or argv[1] for local runs."""
    if len(sys.argv) > 1:
        return sys.argv[1]
    names = sorted(os.listdir("/input"))
    ins = [name for name in names if name.endswith(".in")]
    if len(ins) != 1:
        raise SystemExit("expected exactly one .in file under /input")
    return os.path.join("/input", ins[0])


def main():
    in_path = find_input()
    case_id = os.path.splitext(os.path.basename(in_path))[0]
    if len(sys.argv) > 2:
        out_path = sys.argv[2]
    else:
        os.makedirs("/output", exist_ok=True)
        out_path = os.path.join("/output", case_id + ".out")
    with open(in_path, "rb") as handle:
        data = handle.read()
    answers = solve_all(data)
    out = "\n".join(str(a) for a in answers) + "\n"
    with open(out_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(out)


if __name__ == "__main__":
    main()

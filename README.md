# 64-Maze Blitz solver

Fast Python 3.13 exact shortest-path solver for batches of 2D grid mazes
(Make.fun bounty `u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142`).

`main.py` reads a batch from `/input/<id>.in` and writes one line per maze to
`/output/<id>.out`: the minimum number of 4-directional steps from `S` to
`E`, or `-1` if unreachable. Run with piped stdin/stdout it also answers the
public sample the same way.

Method: hybrid breadth-first search over a wall-padded flat grid. Walls are
pre-marked in each side's visited bytearray, so a neighbour test is a single
bytearray lookup; distances live in plain int lists. The search runs
bidirectionally, expanding one level at a time from the shallower side, and
stops when the two depths reach the best meeting distance found. If both
frontiers stay tiny (at most 4 nodes) for 25 levels in a row the maze is a
corridor, and the search continues single-direction from the front side only.

Standard library only, no network.

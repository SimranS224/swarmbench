# Bounded search on agent-core

The Ramsey task fixes 40 vertices by deleting each pair from each of 328 [published graphs](https://users.cecs.anu.edu.au/~bdm/data/ramsey.html). Compile extend.cpp with g++ -O3 -std=c++17 and feed the original graph6 file on stdin. Each DONE row reports nodes, total compatible single-guest choices and peak choices per deletion. The program checks triples with repetition, testing all eight colorings of their mutual edges. Any FOUND line requires independent verification. Deleted pairs may give equivalent cores. This cannot settle the full Ramsey question by exclusion.

The second task tries to improve the [OEIS A399138 witness file](https://oeis.org/A399138/a399138_1.txt) for sides 8–11. CP-SAT searches symmetry-restricted point sets. The program checks all triples in each candidate by integer cross products. Solver bounds apply only to a symmetry family. A timeout establishes no impossibility. Recheck the literature before making novelty claims.

The service assumes the agent-core directory layout, an installed ortools 9.15.6755 environment and the pinned parent swarm-r55.g6. It checkpoints each graph and cube run. Use systemctl --user status swarm-frontier or stop swarm-frontier.service. Limits are 24 hours plus the last in-flight solve, 240 rounds and 350 MB free storage.

# Can a 43rd guest join these 328 parties?

We independently recomputed a narrow consequence of known Ramsey graph work. This is not a new bound. [Exoo, McKay and Radziszowski examples](https://users.cecs.anu.edu.au/~bdm/data/ramsey.html) · [Bounds and references](https://www.ramseygraphs.org/cell/5/5)

The source file lists 328 known 42-vertex graphs, one from each listed complementary pair. Swapping the roles of friends and strangers preserves the extension question. This collection does not establish that every possible graph is represented.

Download the [graph6 file](https://users.cecs.anu.edu.au/~bdm/data/r55_42some.g6) as input.g6. Its SHA-256 is 067902e853d87b49bcef0d1d4c0e3bbadd238ee18bc65341b079a3ca4780eccb.

    c++ -O3 -std=c++17 ramsey.cpp -o ramsey
    ./ramsey < input.g6 > new-search.csv
    uv run --no-project --with networkx --with pycosat python verify.py < input.g6 > new-sat.csv

Both methods first reject any graph that already contains five mutual friends or five mutual strangers. They then hold every existing relationship fixed.

The C++ search assigns one relationship at a time. If three assigned friends all know each other, the new guest cannot befriend any common neighbor of those three. The same rule applies to strangers in the complement. Every unforced relationship branches both ways. A contradiction rules out the entire branch. The output columns are input row, recursive nodes visited, valid extensions.

The Python implementation constructs a separate Boolean formula. For every four mutual friends the guest must be a stranger to at least one. For every four mutual strangers the guest must know at least one. Together these conditions are necessary and sufficient because any new forbidden five includes the guest. Output columns are input row, number of constraints, solver verdict.

[Direct search](search.csv) and [logic solver](sat.csv) agree on all 328 rows. No extension exists within this collection. No claim of a new theorem, independent peer review or distributed performance.

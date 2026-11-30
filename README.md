# Largest Common Induced Subgraph via SAT
## 1. The problem

**Input.** Two simple undirected graphs G1 = (V1, E1) and G2 = (V2, E2), and a integer k >= 1.

**Common induced subgraph.** A subset S of V1 together with an injective map f : S -> V2 such that
for all distinct u, v ∈ S
    
    {u, v} ∈ E1   <=>   {f(u), f(v)} ∈ E2

So the subgraph of G1 induced by S is isomorphic (via f) to the subgraph of G2 induced by f(S).
"Induced" means that not only edges must map to edges, but also non-edges to non-edges.
Its size is |S|.

* (`-k K`): is there a common induced subgraph with |S| ≥ K?
* find a common induced subgraph with the largest |S|.

## 2. The CNF encoding

Write n1 = |V1|, n2 = |V2|, vertices are 0 … n−1.

### Variables

| Variable | Number (DIMACS) | Meaning |
|---|---|---|
| x(u, a), u ∈ V1, a ∈ V2 | `u*n2 + a + 1` | vertex u of G1 is mapped to vertex a of G2 |
| s(u), u ∈ V1 | `n1*n2 + u + 1` | u is counted, i.e. belongs to S |
| r(i, j) | after the s variables | auxiliary variables of the cardinality counter |

### Clauses

| nr | Constraint | Clauses
|---|---|---|
| 1 | a counted vertex is mapped | ¬s(u) ∨ x(u,0) ∨ … ∨ x(u,n2−1) |
| 2 | at most one image per vertex | ¬x(u,a) ∨ ¬x(u,b) for a < b |
| 3 | f is injective | ¬x(u,a) ∨ ¬x(v,a) for u < v |
| 4 | edges <-> edges, non-edges <-> non-edges | ¬x(u,a) ∨ ¬x(v,b) for u < v, a != b, [uv ∈ E1] != [ab ∈ E2] |
| 5 | at least k vertices are counted | sequential counter

In (4) only u < v is needed, since a and b range over all *ordered* pairs: the clause for (v, u, b, a)
is the same clause as for (u, v, a, b).

**Cardinality constraint (5).** "At least k of s(0..n1−1)" is written as "at most n1−k of
¬s(0..n1−1)": auxiliary variable r(i, j) is forced true
when at least j+1 of the first i+1 literals are true, and a clause forbids exceeding the bound.
Special cases: k = n1 gives unit clauses s(u); k ≤ 0 gives nothing.

Besides the solver, the script checks every solution with an independent function (`verify`) before
accepting it.

### Finding the optimum

After a SAT answer with a solution of size m, the next question is k = m + 1. The first UNSAT proves that the last solution is optimal. This
makes exactly one UNSAT call, which is usually the most expensive one.

Clauses (1)–(4) do not depend on k, so they are built and converted to DIMACS text once; for each k
only the counter (5) is regenerated.

## 3. User documentation

### Running

    python LargestCommonSubgraph.py [-i INPUT] [-o OUTPUT] [-s SOLVER] [-v {0,1}] [-k K]

| Option | Default | Meaning |
|---|---|---|
| `-i`, `--input` | `input.in` | instance file (format below) |
| `-o`, `--output` | `formula.cnf` | where the DIMACS formula is written; holds the last formula solved |
| `-s`, `--solver` | `glucose-syrup` | name of the solver executable
| `-v`, `--verb` | `1` | verbosity passed to the solver (0 or 1) |
| `-k` | - | Is there a common induced subgraph with >= K vertices? Without "-k", the largest one is computed|

### Input format

Graph G1 followed by graph G2. Each graph is

    n m
    u1 v1
    ...
    um vm

i.e. the number of vertices n and of edges m, followed by m undirected edges. Vertices are numbered
0 … n−1. Line breaks and spacing do not matter, `#` starts a comment until the end of the line.
Self-loops and duplicate edges are ignored. An edge with a vertex outside 0 … n−1, a wrong edge count
or extra numbers after G2 are reported as an error.

### Output format

One line per solver call, e.g. `k >= 3: SAT, found 3 vertices` or `k >= 4: UNSAT`.
With `-k` one more line: `SATISFIABLE: …` or `UNSATISFIABLE: …`. For a found subgraph then:

    #######[ Largest common induced subgraph: 3 vertices, 2 edges ]
    vertex mapping  G1 -> G2
      1 -> 0
      2 -> 2
      3 -> 3
    edges           G1 <-> G2
      1-2 <-> 0-2
      2-3 <-> 2-3

The mapping lists S and f; the edge list shows the edges of the common subgraph in both graphs.
The formula itself is in the `-o` file.

### Functions

#### `load_instance(input_file_name)`
* reads and validates the two graphs, returns their adjacency matrices; sets the globals `N1`, `N2`, `NR_X_VAR`, `NR_BASE_VAR`

#### `encode(g1, g2)`
* clauses (1)–(4), which do not depend on k

#### `encode_bound(k)`
* the sequential counter (5) for "≥ k vertices"; returns its clauses and the total number of variables

#### `x_ID(u, a)`, `s_ID(u)`
* variable numbers of x(u, a) and s(u)

#### `call_solver(fixed_text, nr_fixed, cnf, nr_vars, output_name, solver_name, verbosity)`
* writes the DIMACS file (fixed part as prepared text + counter clauses) and runs the solver

#### `decode(result)`
* parses the `v` lines of the solver output into the list of pairs (u, f(u))

#### `verify(g1, g2, mapping)`
* independent check that a mapping is an injective, edge- and non-edge-preserving map

#### `print_result(g1, mapping)`
* human-readable output

## 4. Included instances

**`sat_small.in` (human-analyzable, satisfiable).** G1 = path 0-1-2-3, G2 = triangle 0-1-2 with tail
2-3, k = 3. Solution: 1→0, 2→2, 3→3; both {1,2,3} in G1 and {0,2,3} in G2 induce a path of length 2.

**`unsat_small.in` (human-analyzable, unsatisfiable).** G1 = triangle 0-1-2, G2 = 4-cycle
0-1-2-3-0, k = 3. G1 has only 3 vertices, so a solution would have to map the whole triangle into G2,
i.e. G2 would need 3 pairwise adjacent vertices. The 4-cycle has no triangle: any 3 of its vertices
contain two opposite ones (0, 2 or 1, 3), which are not adjacent. (The largest common induced subgraph
is a single edge, 2 vertices.)

**`hard_sat.in` (satisfiable, ≥ 10 s).** Found with `gen_instance.py`:

    python gen_instance.py N K SEED OUT

creates two random graphs G(N, 0.5) and *plants* a common induced subgraph on K vertices (K random
vertices of G1 are matched to K random vertices of G2, and G2's edges between them are copied from G1),
so the instance with `-k K` is guaranteed satisfiable.

### Experiment: how large an instance can the script solve?

**Setup.** Two random graphs, created with
`python gen_instance.py n 0 SEED exp.in` for n = 10, 12, …, 20 and seeds 1–5.
The script was run in optimisation mode (`python LargestCommonSubgraph.py -i exp.in`, no `-k`), so every
run asks k = 1, 2, … until the first UNSAT. Time limit 300 s per run.
The formula size is that of the last formula, i.e. the UNSAT call for k = optimum + 1.

| n | optimum | median time | min – max time | variables | clauses (median) | solved |
|---|---|---|---|---|---|---|
| 10 | 6 – 8 | 1.2 s | 1.2 – 1.6 s | 119 – 137 | 5,456 | 5 / 5 |
| 12 | 8 – 9 | 2.7 s | 2.3 – 2.9 s | 178 – 189 | 11,153 | 5 / 5 |
| 14 | 9 | 6.4 s | 6.0 – 8.7 s | 262 | 20,567 | 5 / 5 |
| 16 | 9 – 10 | 24.1 s | 19.0 – 37.5 s | 347 – 362 | 34,960 | 5 / 5 |
| 18 | 10 – 11 | 92.9 s | 55.6 – 148.9 s | 444 – 461 | 55,533 | 5 / 5 |
| 20 | – | > 300 s | – | – | – | 0 / 2 (timeout) |

* All instances up to **n = 14 are solved in under 10 s**, up to **n = 16 in under a minute**, and
  up to **n = 18 within about 2.5 minutes**. For **n = 20 both tried seeds exceeded 300 s**, so the
  practical limit for random G(n, 0.5) graphs is about n = 18 vertices per graph.

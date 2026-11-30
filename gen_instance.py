import random, sys
n, k, seed, out, = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]

rng = random.Random(seed)
g1 = {(u,v) for u in range(n) for v in range(u+1, n) if rng.random() < .5}
g2 = {(u,v) for u in range(n) for v in range(u+1, n) if rng.random() < .5}
S, T = rng.sample(range(n), k), rng.sample(range(n), k)

for i in range(k):
    for j in range(i+1,k):
        e = (min(T[i], T[j]), max(T[i], T[j]))
        if (min(S[i], S[j]), max(S[i], S[j])) in g1: g2.add(e)
        else: g2.discard(e)

with open(out, "w") as f:
    for g in (g1, g2):
        f.write(f"{n} {len(g)}\n" + "".join(f"{u} {v}\n" for u, v in sorted(g)))
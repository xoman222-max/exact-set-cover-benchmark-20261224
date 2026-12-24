import itertools, random, subprocess, sys, time
sys.path.insert(0, '.')
from main import solve_one

def brute(U, masks):
    full = (1 << U) - 1
    for r in range(len(masks) + 1):
        for comb in itertools.combinations(masks, r):
            u = 0
            for m in comb: u |= m
            if u == full: return r
    return -1

# sample via CLI
inp = "2\n5 4\n3 0 1 2\n2 2 3\n2 3 4\n3 0 2 4\n4 3\n2 0 1\n2 1 2\n1 0\n"
out = subprocess.run([sys.executable, 'main.py'], input=inp, capture_output=True, text=True)
assert out.stdout == "2\n-1\n", repr(out.stdout)

# edges
assert solve_one(1, [1]) == 1
assert solve_one(1, [0]) == -1
assert solve_one(1, []) == -1
assert solve_one(3, [0, 0, 0b111]) == 1
assert solve_one(3, [0b011, 0b011, 0b110, 0b101]) == 2
assert solve_one(4, [0b0011, 0b1100, 0b1111]) == 1
assert solve_one(4, [0b0001, 0b0010, 0b0100]) == -1
assert solve_one(2, [0b01, 0b01, 0b10, 0b10]) == 2  # equal-signature elements

rng = random.Random(42)
for trial in range(3000):
    U = rng.randint(1, 12)
    M = rng.randint(0, 14)
    masks = []
    for _ in range(M):
        m = 0
        for e in range(U):
            if rng.random() < rng.choice([0.15, 0.3, 0.5]):
                m |= 1 << e
        masks.append(m)
    a, b = solve_one(U, masks), brute(U, masks)
    assert a == b, (U, masks, a, b)
print("random small vs brute: 3000 OK")

# stress U=40 M=64 various densities / structures
def gen(kind, rng):
    U, M = 40, 64
    masks = []
    if kind == 'planted':
        # plant 6-set cover, add random sets
        perm = list(range(U)); rng.shuffle(perm)
        for i in range(6):
            m = 0
            for e in perm[i::6]: m |= 1 << e
            masks.append(m)
        while len(masks) < M:
            m = 0
            for e in rng.sample(range(U), rng.randint(4, 12)): m |= 1 << e
            masks.append(m)
    elif kind.startswith('uniform'):
        k = int(kind[7:])
        for _ in range(M):
            m = 0
            for e in rng.sample(range(U), k): m |= 1 << e
            masks.append(m)
        # ensure coverable
        u = 0
        for m in masks: u |= m
        for e in range(U):
            if not u >> e & 1: masks[rng.randrange(M)] |= 1 << e
    elif kind == 'vertexcover':
        # sets = vertices, elements = edges of random graph (U=40 edges)
        edges = rng.sample([(i, j) for i in range(16) for j in range(i+1, 16)], 40)
        masks = [0]*16
        for idx, (i, j) in enumerate(edges):
            masks[i] |= 1 << idx; masks[j] |= 1 << idx
        masks = [m for m in masks if m]
        while len(masks) < M: masks.append(rng.choice(masks))
    return U, masks

for kind in ['planted', 'uniform3', 'uniform5', 'uniform8', 'uniform12', 'vertexcover']:
    times, answers = [], []
    for s in range(20):
        U, masks = gen(kind, random.Random(1000 + s))
        t0 = time.perf_counter(); ans = solve_one(U, masks); times.append(time.perf_counter() - t0)
        answers.append(ans)
    print(f"{kind}: avg {sum(times)/len(times)*1000:.1f}ms max {max(times)*1000:.1f}ms answers {sorted(set(answers))}")

# batch: T=64 mixed
cases = [gen(k, random.Random(7 + i)) for i, k in enumerate(['planted','uniform5','uniform8','uniform12']*16)]
t0 = time.perf_counter(); [solve_one(U, m) for U, m in cases]
print(f"batch64 mixed: {(time.perf_counter()-t0)*1000:.1f}ms total")

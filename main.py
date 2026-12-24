import sys
sys.setrecursionlimit(10000)
bc = int.bit_count


def greedy(uncovered, masks, noise=0, seed=1, limit=10 ** 9):
    # returns count; noise>0 perturbs gains deterministically (LCG)
    cnt = 0
    unc = uncovered
    s = seed
    while unc:
        if cnt + 1 >= limit:
            return limit
        best = 0
        best_score = -1.0
        for m in masks:
            g = bc(m & unc)
            if not g:
                continue
            if noise:
                s = (s * 1103515245 + 12345) & 0x7FFFFFFF
                score = g + noise * ((s >> 8) & 1023) / 1024.0
            else:
                score = g
            if score > best_score:
                best_score = score
                best = m
        if not best:
            return 10 ** 9
        unc &= ~best
        cnt += 1
    return cnt


def solve_component(uncovered, masks):
    """Exact minimum set cover of `uncovered` by masks (all subsets of it)."""
    if not uncovered:
        return 0
    # element -> sets covering it, and union of those sets (for packing)
    elems = []
    u = uncovered
    while u:
        b = u & -u
        elems.append(b.bit_length() - 1)
        u ^= b
    elem_sets = {}
    elem_union = {}
    for e in elems:
        bit = 1 << e
        lst = [m for m in masks if m & bit]
        elem_sets[e] = lst
        un = 0
        for m in lst:
            un |= m
        elem_union[e] = un
    # branch element: smallest degree first (bit, candidate sets)
    branch_order = [(1 << e, elem_sets[e])
                    for e in sorted(elems, key=lambda e: len(elem_sets[e]))]
    # packing order: smallest blocking union first (bit, union)
    pack_order = [(1 << e, elem_union[e])
                  for e in sorted(elems, key=lambda e: bc(elem_union[e]))]
    max_size = max(bc(m) for m in masks)

    def packing_lb(unc, cap=10 ** 9):
        cnt = 0
        blocked = 0
        for bit, un in pack_order:
            if unc & bit and not blocked & bit:
                cnt += 1
                if cnt >= cap:
                    return cnt
                blocked |= un
                if blocked & unc == unc:
                    break
        return cnt

    ub = greedy(uncovered, masks)
    lb0 = packing_lb(uncovered)
    if ub <= lb0:
        return ub
    # perturbed greedy tries to close the gap before searching
    if bc(uncovered) >= 12:
        for i in range(24):  # perturbed greedy restarts
            g = greedy(uncovered, masks, noise=1.5,
                       seed=1234567 + i * 99991, limit=ub)
            if g < ub:
                ub = g
                if ub <= lb0:
                    return ub
    best = [ub]
    memo = {}

    def dfs(unc, depth):
        if not unc:
            if depth < best[0]:
                best[0] = depth
            return
        seen = memo.get(unc)
        if seen is not None and seen <= depth:
            return
        memo[unc] = depth
        # cheap bound first
        rem = best[0] - depth
        if rem <= 1:
            return
        bits = bc(unc)
        if (bits + max_size - 1) // max_size >= rem:
            return
        if packing_lb(unc, rem) >= rem:
            return
        # branch on uncovered element with fewest covering sets
        cand = None
        for bit, lst in branch_order:
            if unc & bit:
                cand = lst
                break
        # order candidates by gain, drop dominated ones
        scored = []
        for m in cand:
            sub = m & unc
            scored.append((bc(sub), sub))
        scored.sort(reverse=True)
        tried = []
        for gain, sub in scored:
            dominated = False
            for t in tried:
                if sub | t == t:
                    dominated = True
                    break
            if dominated:
                continue
            tried.append(sub)
            dfs(unc & ~sub, depth + 1)
            if depth + 1 >= best[0]:
                return

    dfs(uncovered, 0)
    return best[0]


def solve_one(U, raw_masks):
    full = (1 << U) - 1
    masks = []
    seen = set()
    union = 0
    for m in raw_masks:
        m &= full
        union |= m
        if m and m not in seen:
            seen.add(m)
            masks.append(m)
    if union != full:
        return -1
    if full in seen:
        return 1
    # keep only maximal (non-dominated) sets
    masks.sort(key=bc, reverse=True)
    kept = []
    for m in masks:
        for k in kept:
            if m | k == k:
                break
        else:
            kept.append(m)
    masks = kept

    total = 0
    uncovered = full
    # iterative root reductions: essential sets + redundant elements
    while True:
        # restrict masks to uncovered, re-dedupe / re-dominate cheaply
        cur = []
        seen = set()
        for m in masks:
            r = m & uncovered
            if r and r not in seen:
                seen.add(r)
                cur.append(r)
        cur.sort(key=bc, reverse=True)
        kept = []
        for m in cur:
            for k in kept:
                if m | k == k:
                    break
            else:
                kept.append(m)
        masks = kept
        if not uncovered:
            return total
        if uncovered in seen:
            return total + 1
        # element degrees
        deg = {}
        only = {}
        u = uncovered
        while u:
            b = u & -u
            e = b.bit_length() - 1
            deg[e] = 0
            u ^= b
        for m in masks:
            mm = m
            while mm:
                b = mm & -mm
                e = b.bit_length() - 1
                deg[e] += 1
                only[e] = m
                mm ^= b
        forced = None
        for e, d in deg.items():
            if d == 1:
                forced = only[e]
                break
        if forced is not None:
            total += 1
            uncovered &= ~forced
            continue
        # redundant element: every set covering some other element f also
        # covers e  =>  e is covered whenever f is; drop e.
        # covering-set signature per element as a bitmask over mask index
        sig = {e: 0 for e in deg}
        for i, m in enumerate(masks):
            mm = m
            while mm:
                b = mm & -mm
                sig[b.bit_length() - 1] |= 1 << i
                mm ^= b
        drop = 0
        sig_items = list(sig.items())
        for e, se in sig_items:
            for f, sf in sig_items:
                if f != e and sf | se == se and (sf != se or f < e):
                    drop |= 1 << e
                    break
        if drop:
            uncovered &= ~drop
            continue
        break

    # split into connected components (elements linked by a set)
    remaining = uncovered
    while remaining:
        seed_bit = remaining & -remaining
        comp = seed_bit
        frontier = seed_bit
        comp_masks = []
        used = [False] * len(masks)
        while frontier:
            new_frontier = 0
            for i, m in enumerate(masks):
                if not used[i] and m & frontier:
                    used[i] = True
                    comp_masks.append(m)
                    new_frontier |= m & ~comp
                    comp |= m
            frontier = new_frontier & remaining
        comp &= remaining
        total += solve_component(comp, [m & comp for m in comp_masks])
        remaining &= ~comp
    return total


def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    t = data[0]
    pos = 1
    out = []
    n = len(data)
    for _ in range(t):
        if pos + 1 >= n + 1:
            break
        U = data[pos]
        M = data[pos + 1]
        pos += 2
        masks = []
        for _ in range(M):
            k = data[pos]
            pos += 1
            m = 0
            for _ in range(k):
                m |= 1 << data[pos]
                pos += 1
            masks.append(m)
        out.append(str(solve_one(U, masks)))
    sys.stdout.write("\n".join(out) + ("\n" if out else ""))


if __name__ == "__main__":
    main()

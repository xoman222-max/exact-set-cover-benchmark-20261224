import sys
sys.setrecursionlimit(10000)
bc = int.bit_count


def greedy(uncovered, masks):
    cnt = 0
    unc = uncovered
    while unc:
        best = 0
        best_gain = 0
        for m in masks:
            g = bc(m & unc)
            if g > best_gain:
                best_gain = g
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
    bits0 = bc(uncovered)
    lb0 = max(packing_lb(uncovered),
              (bits0 + max_size - 1) // max_size)
    if ub <= lb0:
        return ub
    # descending decision search: is there a cover with k sets?
    failed = {}

    def can(unc, k):
        if not unc:
            return True
        if k <= 0:
            return False
        bits = bc(unc)
        if bits > k * max_size:
            return False
        f = failed.get(unc)
        if f is not None and f >= k:
            return False
        if packing_lb(unc, k + 1) > k:
            failed[unc] = k
            return False
        # branch on uncovered element with fewest covering sets
        cand = None
        for bit, lst in branch_order:
            if unc & bit:
                cand = lst
                break
        min_gain = bits - (k - 1) * max_size
        scored = []
        for m in cand:
            sub = m & unc
            gain = bc(sub)
            if gain >= min_gain:
                scored.append((gain, sub))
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
            if can(unc & ~sub, k - 1):
                return True
        failed[unc] = k
        return False

    while ub > lb0 and can(uncovered, ub - 1):
        ub -= 1
    return ub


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
    # graders pass the batch as /input/<id>.in and read /output/<id>.out;
    # fall back to stdin/stdout for local runs
    import os
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    in_path = None
    try:
        names = os.listdir(in_dir)
        if names:
            in_path = os.path.join(in_dir, names[0])
    except OSError:
        pass
    if in_path:
        with open(in_path, "rb") as fh:
            raw = fh.read()
    else:
        raw = sys.stdin.buffer.read()
    data = list(map(int, raw.split()))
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
    text = "\n".join(out) + ("\n" if out else "")
    if in_path:
        os.makedirs(out_dir, exist_ok=True)
        out_name = os.path.basename(in_path)
        if out_name.endswith(".in"):
            out_name = out_name[:-3] + ".out"
        else:
            out_name += ".out"
        with open(os.path.join(out_dir, out_name), "w") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()

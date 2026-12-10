"""0/1 Knapsack Blitz entry: exact solver picking DP, meet-in-the-middle, or Pareto per case."""
import os
from bisect import bisect_right


def solve_case(items, cap):
    items = [(w, v) for w, v in items if w <= cap and v > 0]
    if not items:
        return 0
    total_w = sum(w for w, _ in items)
    if total_w <= cap:
        return sum(v for _, v in items)
    n = len(items)
    total_v = sum(v for _, v in items)
    # Meet in the middle for small n with huge weights/values.
    if n <= 34 and n * min(cap, total_v) > 4000000:
        half = n // 2
        def subsets(part):
            out = [(0, 0)]
            for w, v in part:
                out += [(a + w, b + v) for a, b in out if a + w <= cap]
            return out
        left = subsets(items[:half])
        right = subsets(items[half:])
        right.sort()
        rw = []
        rv = []
        best = -1
        for w, v in right:
            if v > best:
                rw.append(w); rv.append(v); best = v
        ans = 0
        for w, v in left:
            i = bisect_right(rw, cap - w) - 1
            if i >= 0 and v + rv[i] > ans:
                ans = v + rv[i]
        return ans
    # DP over capacity when that is the cheap dimension.
    if cap <= total_v and n * cap <= 6000000:
        dp = [0] * (cap + 1)
        for w, v in items:
            row = dp
            for c in range(cap, w - 1, -1):
                nv = row[c - w] + v
                if nv > row[c]:
                    row[c] = nv
        return dp[cap]
    # DP over value when that is cheaper.
    if n * total_v <= 6000000:
        inf = cap + 1
        dp = [inf] * (total_v + 1)
        dp[0] = 0
        for w, v in items:
            for val in range(total_v - v, -1, -1):
                nw = dp[val] + w
                if nw < dp[val + v]:
                    dp[val + v] = nw
        for val in range(total_v, -1, -1):
            if dp[val] <= cap:
                return val
        return 0
    # Pareto frontier fallback: keep non-dominated (weight, value) pairs.
    frontier = [(0, 0)]
    for w, v in items:
        cand = [(a + w, b + v) for a, b in frontier if a + w <= cap]
        merged = []
        i = j = 0
        best = -1
        a_list, b_list = frontier, cand
        while i < len(a_list) or j < len(b_list):
            if j >= len(b_list) or (i < len(a_list) and a_list[i][0] <= b_list[j][0]):
                p = a_list[i]; i += 1
            else:
                p = b_list[j]; j += 1
            if p[1] > best:
                merged.append(p); best = p[1]
        frontier = merged
    return frontier[-1][1]


def main():
    in_dir = os.environ.get("INPUT_DIR", "/input")
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = list(map(int, f.read().split()))
    it = iter(data)
    t = next(it, 0)
    out = []
    for _ in range(t):
        n = next(it); cap = next(it)
        items = [(next(it), next(it)) for _ in range(n)]
        out.append(str(solve_case(items, cap)))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
        f.write("\n".join(out) + ("\n" if out else ""))


if __name__ == "__main__":
    main()

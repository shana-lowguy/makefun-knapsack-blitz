"""Exact 0/1 knapsack solver for batches of cases.

Reads the single batch file in /input, writes answers to /output.
Standard library only. Picks the cheapest exact method per case:
all items fit -> sum; n <= 30 -> meet-in-the-middle;
n*W small -> DP over capacity; n*total_value small -> DP over value.
"""

import os
from bisect import bisect_right

LIMIT = 2000000


def dp_cap(items, W):
    """Max value with capacity W. items are (weight, value), weight <= W."""
    dp = [0] * (W + 1)
    for w, v in items:
        dp[w:] = [a if a >= b + v else b + v for a, b in zip(dp[w:], dp)]
    return dp[W]


def dp_val(items, total_v, W):
    """Min weight to reach each value; answer is the largest value with
    weight <= W. total_v is the sum of the items' values."""
    INF = 1 << 62
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        dp[v:] = [a if a <= b + w else b + w for a, b in zip(dp[v:], dp)]
    ans = 0
    for val in range(total_v, -1, -1):
        if dp[val] <= W:
            ans = val
            break
    return ans


def mitm(items, W):
    """Meet in the middle for n <= 30."""
    h = len(items) // 2
    left = [(0, 0)]
    for w, v in items[:h]:
        left += [(sw + w, sv + v) for sw, sv in left if sw + w <= W]
    right = [(0, 0)]
    for w, v in items[h:]:
        right += [(sw + w, sv + v) for sw, sv in right if sw + w <= W]
    right.sort()
    rw = []
    rv = []
    best = -1
    for w, v in right:
        if v > best:
            best = v
            rw.append(w)
            rv.append(v)
    ans = 0
    for w, v in left:
        i = bisect_right(rw, W - w) - 1
        if i >= 0:
            tot = v + rv[i]
            if tot > ans:
                ans = tot
    return ans


def solve_case(items, W, total_w, total_v):
    n = len(items)
    if n == 0 or W == 0:
        return 0
    if total_w <= W:
        return total_v
    cap_cost = n * W
    val_cost = n * total_v
    method = None
    cost = None
    if cap_cost <= LIMIT:
        method = 0
        cost = cap_cost
    if val_cost <= LIMIT and (cost is None or val_cost < cost):
        method = 1
        cost = val_cost
    if n <= 30:
        mc = 1 << (n // 2 + 2)
        if cost is None or mc < cost:
            method = 2
            cost = mc
    if method == 0:
        return dp_cap(items, W)
    if method == 1:
        return dp_val(items, total_v, W)
    return mitm(items, W)


def main():
    inp_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    names = [n for n in os.listdir(inp_dir) if n.endswith('.in')]
    name = names[0]
    with open(inp_dir + '/' + name, 'rb') as f:
        nums = list(map(int, f.read().split()))
    pos = 0
    t = nums[pos]
    pos += 1
    answers = []
    for _ in range(t):
        n = nums[pos]
        W = nums[pos + 1]
        pos += 2
        items = []
        total_w = 0
        total_v = 0
        for _ in range(n):
            w = nums[pos]
            v = nums[pos + 1]
            pos += 2
            if w <= W and v > 0:
                items.append((w, v))
                total_w += w
                total_v += v
        answers.append(str(solve_case(items, W, total_w, total_v)))
    os.makedirs(out_dir, exist_ok=True)
    stem = name[:-3] if name.endswith('.in') else name
    with open(out_dir + '/' + stem + '.out', 'w') as f:
        f.write('\n'.join(answers))
        f.write('\n')


if __name__ == '__main__':
    main()

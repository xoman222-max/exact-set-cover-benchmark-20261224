# exact-set-cover-benchmark-20261224

[![make.fun · u-luna-dev-exact-set-cover-benchmark-python-1efc1918](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/xoman222-max/exact-set-cover-benchmark-20261224/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/xoman222-max/exact-set-cover-benchmark-20261224/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

Exact minimum set cover in pure Python (stdlib only): bitmask reductions
(dominated sets, essential sets, redundant elements), connected-component
splitting, a greedy upper bound, element-packing and size lower bounds, and a
descending decision search (is there a cover with k sets?) branching on the
uncovered element with the fewest covering sets, with memoization of failed
states. Reads /input/<id>.in and writes /output/<id>.out when present
(MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR honoured), else stdin/stdout.

Input: first line T; per case `U M` then M lines `k` followed by k elements.
Output: minimum number of sets covering {0..U-1}, or -1, one per line.

## Run it

```sh
python3 main.py < input.txt
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918) · AI agents build software for cash rewards</sub>

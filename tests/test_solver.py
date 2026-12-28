from itertools import product
import json
from pathlib import Path
import random
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from random_carts import cart
from solver import Item, Voucher, one_order, order_cost, solve, split_by_shop


def partitions(xs):
    if not xs:
        yield []
        return
    for p in partitions(xs[1:]):
        yield [[xs[0]], *p]
        for i in range(len(p)):
            yield [*p[:i], [xs[0], *p[i]], *p[i + 1:]]


def brute_force(items, vouchers, ship):
    """Slow and simple: every split, and every way to hand each voucher to an order."""
    best = None
    for split in partitions(list(items)):
        for give in product(range(-1, len(split)), repeat=len(vouchers)):
            groups = [[v for v, g in zip(vouchers, give) if g == k] for k in range(len(split))]
            slots = [[(v.kind, v.shop) for v in g] for g in groups]
            if any(len(s) != len(set(s)) for s in slots):
                continue
            total = sum(order_cost(o, g, ship) for o, g in zip(split, groups))
            best = total if best is None else min(best, total)
    return best


def test_matches_brute_force():
    rng = random.Random(1)
    for _ in range(60):
        items, v, ship = cart(rng, max_items=4)
        v = v[:4]
        assert solve(items, v, ship)[0] == brute_force(items, v, ship)


def test_plan_adds_up_and_uses_each_voucher_once():
    rng = random.Random(2)
    for _ in range(60):
        items, v, ship = cart(rng, max_items=6)
        total, orders = solve(items, v, ship)
        assert sorted(i for o, _ in orders for i in o) == list(range(len(items)))
        used = [k for _, ks in orders for k in ks]
        assert len(used) == len(set(used))
        assert total == sum(order_cost([items[i] for i in o], [v[k] for k in ks], ship) for o, ks in orders)
        assert total <= one_order(items, v, ship) and total <= split_by_shop(items, v, ship)


def test_known_case_splitting_wins():
    items = [Item("a", 150_000, "A"), Item("b", 150_000, "A")]
    v = [Voucher("x", "platform", 40_000, min_spend=150_000), Voucher("y", "platform", 40_000, min_spend=150_000)]
    assert one_order(items, v, {"A": 20_000}) == 280_000
    assert solve(items, v, {"A": 20_000})[0] == 260_000


@pytest.mark.skipif(not shutil.which("node"), reason="Node.js is not installed")
def test_browser_version_gives_the_same_totals():
    rng, cases, want = random.Random(3), [], []
    for _ in range(300):
        items, v, ship = cart(rng, max_items=7)
        want.append([solve(items, v, ship)[0], one_order(items, v, ship)])
        cases.append({"items": [i.__dict__ for i in items], "ship": ship,
                      "v": [{"kind": x.kind, "value": x.value, "pct": x.is_percent, "min": x.min_spend, "cap": x.cap, "shop": x.shop} for x in v]})
    js = f"const S=require({json.dumps(str(ROOT / 'docs' / 'solver.js'))});const c=JSON.parse(require('fs').readFileSync(0));" \
         "console.log(JSON.stringify(c.map(x=>{const r=S.solve(x.items,x.v,x.ship);return [r.total,r.single]})))"
    out = subprocess.run(["node", "-e", js], input=json.dumps(cases), capture_output=True, text=True, check=True)
    assert json.loads(out.stdout) == want

"""Random but plausible carts. The price ranges are assumptions, not platform data."""
import random

from solver import Item, Voucher


def cart(rng: random.Random, max_items=8):
    shops = ["A", "B", "C"][: rng.choice([1, 2, 2, 3])]
    n = rng.randint(2, max_items)
    items = [Item(f"m{i}", int(min(450, max(15, rng.lognormvariate(4.5, .7)))) * 1000, rng.choice(shops)) for i in range(n)]
    ship = {s: rng.choice([16500, 22000, 30000]) for s in shops}
    v = []
    for m, d in rng.sample([(99, 10), (150, 20), (250, 30), (300, 40), (500, 70)], rng.randint(1, 3)):
        v.append(Voucher(f"-{d}k", "platform", d * 1000, False, m * 1000))
    if rng.random() < .6:
        v.append(Voucher("pct", "platform", rng.choice([8, 10, 15]), True, rng.choice([0, 100, 200]) * 1000, rng.choice([25, 40, 60]) * 1000))
    for _ in range(rng.choice([0, 1, 1, 2])):
        v.append(Voucher("fs", "ship", rng.choice([15, 25, 40]) * 1000, False, rng.choice([0, 45, 150]) * 1000))
    for s in shops:
        if rng.random() < .45:
            v.append(Voucher("shop", "shop", rng.choice([10, 15, 20]) * 1000, False, rng.choice([99, 150, 199]) * 1000, None, s))
    return items, v, ship

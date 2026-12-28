"""Find the cheapest way to split a shopping cart into orders, using each voucher once.

Rules modelled (stated in the README, because real platforms differ):
  * one order can hold items from several shops, and each shop charges shipping once per order
  * per order: at most one platform voucher, one shipping voucher, and one voucher per shop
  * shop vouchers come off first; minimum spends of the others look at what is left
All money is whole VND.
"""
from dataclasses import dataclass
from itertools import product


@dataclass(frozen=True)
class Item:
    name: str
    price: int
    shop: str


@dataclass(frozen=True)
class Voucher:
    name: str
    kind: str                 # "platform", "shop" or "ship"
    value: int                # percent if is_percent, else VND
    is_percent: bool = False
    min_spend: int = 0
    cap: int | None = None    # largest discount for percent vouchers
    shop: str | None = None   # only for kind "shop"

    def discount(self, base: int, limit: int) -> int:
        """Discount on `limit` when the goods are worth `base`. Zero if below the minimum."""
        if base < self.min_spend:
            return 0
        d = limit * self.value // 100 if self.is_percent else self.value
        return min(d, limit, self.cap if self.cap is not None else d)


def order_cost(items, chosen, ship_fee) -> int:
    """Price of ONE order with the given vouchers."""
    goods = 0
    for shop in {i.shop for i in items}:
        part = sum(i.price for i in items if i.shop == shop)
        v = next((v for v in chosen if v.kind == "shop" and v.shop == shop), None)
        goods += part - (v.discount(part, part) if v else 0)
    ship = sum(ship_fee[s] for s in {i.shop for i in items})
    platform = next((v for v in chosen if v.kind == "platform"), None)
    freeship = next((v for v in chosen if v.kind == "ship"), None)
    return goods - (platform.discount(goods, goods) if platform else 0) \
        + ship - (freeship.discount(goods, ship) if freeship else 0)


def order_options(items, vouchers, ship_fee):
    """Every sensible voucher combination for one order: [(cost, voucher bitmask)]."""
    shops = {i.shop for i in items}
    slots = [[None] + [k for k, v in enumerate(vouchers) if v.kind == "platform"],
             [None] + [k for k, v in enumerate(vouchers) if v.kind == "ship"]]
    slots += [[None] + [k for k, v in enumerate(vouchers) if v.kind == "shop" and v.shop == s] for s in sorted(shops)]
    found = {}
    for combo in product(*slots):
        used = [k for k in combo if k is not None]
        found[sum(1 << k for k in used)] = order_cost(items, [vouchers[k] for k in used], ship_fee)
    # Drop a combination if using fewer of the same vouchers is just as cheap
    return [(c, m) for m, c in found.items()
            if not any(o != m and o & m == o and oc <= c for o, oc in found.items())]


def solve(items, vouchers, ship_fee):
    """Exact answer by dynamic programming over (items bought, vouchers used)."""
    n, full = len(items), (1 << len(items)) - 1
    options = [None] + [order_options([items[i] for i in range(n) if s >> i & 1], vouchers, ship_fee)
                        for s in range(1, full + 1)]
    best = [dict() for _ in range(full + 1)]     # best[bought][used] = (cost, orders, previous)
    best[0][0] = (0, 0, None)
    for done in range(full):
        rest = full ^ done
        first = rest & -rest                     # always place the lowest item next: no duplicates
        others = rest ^ first
        sub = others
        while True:
            order = sub | first
            for used, (cost, count, _) in best[done].items():
                for c, m in options[order]:
                    if used & m:
                        continue
                    new, key = (cost + c, count + 1), used | m
                    old = best[done | order].get(key)
                    if old is None or new < old[:2]:
                        best[done | order][key] = (*new, (done, used, order, m))
            if sub == 0:
                break
            sub = (sub - 1) & others
    used = min(best[full], key=lambda u: best[full][u][:2])
    total, _, prev = best[full][used]
    orders = []
    while prev:
        done, u, order, m = prev
        orders.append(([i for i in range(n) if order >> i & 1], [k for k in range(len(vouchers)) if m >> k & 1]))
        prev = best[done][u][2]
    return total, orders[::-1]


def one_order(items, vouchers, ship_fee) -> int:
    return min(c for c, _ in order_options(items, vouchers, ship_fee))


def split_by_shop(items, vouchers, ship_fee) -> int:
    """The common habit: one order per shop, each taking the best vouchers still left."""
    left, total = list(vouchers), 0
    groups = sorted(({s: [i for i in items if i.shop == s] for s in {i.shop for i in items}}).values(),
                    key=lambda g: (-sum(i.price for i in g), g[0].shop))
    for g in groups:
        c, m = min(order_options(g, left, ship_fee))
        total += c
        left = [v for k, v in enumerate(left) if not m >> k & 1]
    return total

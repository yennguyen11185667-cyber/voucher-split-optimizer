"""How much do common habits cost? Compare them with the exact best plan on random carts."""
from pathlib import Path
import random

import pandas as pd

from random_carts import cart
from solver import one_order, solve, split_by_shop

OUT = Path(__file__).resolve().parents[1] / "reports"

if __name__ == "__main__":
    rng, rows = random.Random(2026), []
    for _ in range(3000):
        items, v, ship = cart(rng)
        total, orders = solve(items, v, ship)
        rows.append({"items": len(items), "shops": len({i.shop for i in items}), "vouchers": len(v), "goods": sum(i.price for i in items),
                     "best": total, "orders": len(orders), "one_order": one_order(items, v, ship), "by_shop": split_by_shop(items, v, ship)})
    d = pd.DataFrame(rows)
    d.to_csv(OUT / "carts.csv", index=False)
    s = {"carts": len(d), "best plan has 2+ orders (%)": (d.orders > 1).mean() * 100}
    for h in ("one_order", "by_shop"):
        gap = d[h] - d.best
        s[f"{h}: not the cheapest (%)"] = (gap > 0).mean() * 100
        s[f"{h}: average overpaid (VND)"] = gap.mean()
        s[f"{h}: overpaid when wrong (VND)"] = gap[gap > 0].mean()
        s[f"{h}: overpaid (% of best)"] = gap.sum() / d.best.sum() * 100
    s = pd.Series(s).round(1)
    s.to_csv(OUT / "summary.csv", header=["value"], index_label="metric")
    print(s.to_string())
    print(d.assign(p=(d.orders > 1) * 100).groupby(pd.cut(d["items"], [1, 3, 5, 8])).p.mean().round(0).to_string())

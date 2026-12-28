# How should you split an online order to pay the least?

You have a cart, a platform voucher, a shop voucher and two free-shipping codes. One order or three? Would adding a small item make the total **cheaper**?

**Try it with your own cart (in Vietnamese):** https://yennguyen11185667-cyber.github.io/voucher-split-optimizer/

[![One order costs 729,500 VND; the same cart split into three orders costs 684,000 VND](images/split.svg)](https://yennguyen11185667-cyber.github.io/voucher-split-optimizer/)

## What I found

I compared common habits with the exact best plan on 3,000 random carts:

| Habit | Not the cheapest | Extra paid when wrong |
|---|---|---|
| Put everything in one order | **41%** of carts | about 19,600 VND |
| One order per shop | **48%** of carts | about 19,700 VND |

- **Neither habit is safe.** "One order per shop" feels tidy, but does slightly worse than one big order.
- **Splitting matters more as carts grow:** it is the best plan in 11% of carts with 2–3 items, and 65% of carts with 6–8 items.
- **Spending more can cost less.** When a cart is just under a minimum spend, a small extra item can lower the total. The page checks this for you.

**For a shop or platform,** the same maths shows when a minimum spend makes customers add items, and when it only makes them split orders and raises delivery costs.

## How it works

![The page: cart and vouchers on the left, the cheapest plan as receipts](images/demo.png)

Every way to split the cart is considered, using dynamic programming over *(items already bought, vouchers already used)*. The answer is exact, not a guess.

- [`src/solver.py`](src/solver.py): the algorithm, in plain Python
- [`docs/solver.js`](docs/solver.js): the same algorithm for the browser, fast enough for a phone
- [`src/study.py`](src/study.py): the comparison above

## How I know it is right

- Matches a slow "try everything" check on 60 small carts
- The Python and browser versions give the same totals on 300 carts
- Every plan is re-priced from scratch, and no voucher is used twice

## Rules and limits

- Per order: one platform voucher, one shipping voucher, one voucher per shop. Each voucher is used once.
- Shop vouchers come off first. Other minimum spends look at what is left. **Real platforms may use different rules,** so check at checkout.
- The 3,000 carts are **random, with assumed prices and vouchers**. The percentages show the size of the effect, not real customer behaviour.
- The page handles up to 10 items and 8 vouchers.

## Run it

```bash
pip install -r requirements.txt
python src/study.py
python -m pytest tests
```

Open `docs/index.html` to use the page offline. Nothing you type leaves your browser.

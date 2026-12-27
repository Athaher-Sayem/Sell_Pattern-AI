# SmartCart customer groups

Finds groups in 2,236 customers by how they shop, and shows them on a page where you can enter your own numbers.

**Live page:** https://athaher-sayem.github.io/Sell_Pattern-AI/

[![CI](https://github.com/Athaher-Sayem/Sell_Pattern-AI/actions/workflows/ci.yml/badge.svg)](https://github.com/Athaher-Sayem/Sell_Pattern-AI/actions/workflows/ci.yml)

## The groups

| | Occasional shoppers | Deal-hunting families | Big spenders |
|---|---|---|---|
| Customers | 931 | 639 | 666 |
| Average income a year | 33,160 | 55,786 | 74,544 |
| Spent in two years | 77 | 719 | 1,238 |
| Children at home | 1.2 | 1.3 | 0.3 |
| Purchases with a discount | 1.9 | 4.1 | 1.2 |
| Accepted the last offer | 9% | 14% | 24% |

"Accepted the last offer" was not used to make the groups. They still differ in it, so they say something useful about customers.

## What I learned

My first version ([notebook](BuyPattern_AI.ipynb)) used every column and found four groups. They looked good in the plot, but they were mostly low or high spending, with or without a partner. Partner status was in the data twice, as two opposite columns, so it counted double.

`segments.py` uses only income, children and six values about shopping. I chose three groups because they are easy to explain and stable: made again from half of the customers, they agree 98% (adjusted Rand index). Their silhouette score is 0.34, so the groups overlap. Customers do not fall into three clean boxes.

This does not predict what somebody will buy.

## How it fits together

```mermaid
flowchart TD
    C[2,236 customers] --> P[Income, children, six shopping values]
    P --> K[segments.py: three groups]
    K --> J[segments.json]
    J --> W[index.html]
    Y[Your own numbers] --> W
    W --> G[The closest group]
    T[Test: Python and JavaScript agree] --> K
    T --> W
```

## Run it

```bash
pip install -r requirements.txt
python segments.py              # makes segments.json again
python -m http.server           # then open http://localhost:8000
pip install pytest && pytest
```

A test sends all customers through both the Python code and the page's JavaScript, and checks that every one gets the same group.

The notebooks also need `matplotlib`, `seaborn`, `kneed` and `jupyter`.

## Licence

[MIT](LICENSE).

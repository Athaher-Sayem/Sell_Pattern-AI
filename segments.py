"""Group the customers by how they shop, and write segments.json for the web page.

    python segments.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import StandardScaler

HERE = Path(__file__).parent
SPENDING = ["MntWines", "MntFruits", "MntMeatProducts", "MntFishProducts", "MntSweetProducts", "MntGoldProds"]
# Only shopping behaviour, income and children. With age, education and partner
# status too, the groups mostly repeated who lives with a partner.
FEATURES = ["Income", "Spending", "Children", "Web", "Catalog", "Store", "Deals", "Visits"]
LOG = ["Spending"]  # a few customers spend very much
ROOT = ["Catalog", "Deals"]
GROUPS = 3
SEED = 42


def load(path=HERE / "smartcart_customers.csv"):
    raw = pd.read_csv(path)
    data = pd.DataFrame({
        "Income": raw["Income"].fillna(raw["Income"].median()),
        "Spending": raw[SPENDING].sum(axis=1),
        "Children": raw["Kidhome"] + raw["Teenhome"],
        "Web": raw["NumWebPurchases"],
        "Catalog": raw["NumCatalogPurchases"],
        "Store": raw["NumStorePurchases"],
        "Deals": raw["NumDealsPurchases"],
        "Visits": raw["NumWebVisitsMonth"],
        # Not used to make the groups. It checks afterwards whether they mean anything.
        "Response": raw["Response"],
    }).astype(float)
    # Three birth years around 1900 and one income of 666,666 are typing mistakes.
    return data[(raw["Year_Birth"] > 1930) & (data["Income"] < 600_000)].reset_index(drop=True)


def flatten(data):
    """Make the long tails shorter, so that a few big numbers do not decide everything."""
    result = data[FEATURES].copy()
    result[LOG] = np.log1p(result[LOG])
    result[ROOT] = np.sqrt(result[ROOT])
    return result


def cluster(points, count, seed=SEED):
    return KMeans(n_clusters=count, n_init=10, random_state=seed).fit(points)


def fit(data):
    """Scaler, centers and one group number per customer, from low to high spending."""
    flat = flatten(data)
    scaler = StandardScaler().fit(flat)
    model = cluster(scaler.transform(flat), GROUPS)
    order = list(data["Spending"].groupby(model.labels_).mean().sort_values().index)
    labels = np.array([order.index(label) for label in model.labels_])
    return scaler, model.cluster_centers_[order], labels


def stability(points, count, repeats=10):
    """Make the groups again from half of the customers. 1 means the same groups every time."""
    whole = cluster(points, count).labels_
    rng = np.random.default_rng(SEED)
    scores = []
    for seed in range(repeats):
        half = rng.choice(len(points), len(points) // 2, replace=False)
        scores.append(adjusted_rand_score(whole, cluster(points[half], count, seed).predict(points)))
    return float(np.mean(scores))


def build():
    data = load()
    scaler, centers, labels = fit(data)
    points = scaler.transform(flatten(data))
    sample = data.assign(group=labels).sample(600, random_state=SEED)
    return {
        "customers": len(data),
        "choices": [
            {"groups": k, "silhouette": round(float(silhouette_score(points, cluster(points, k).labels_)), 2),
             "stability": round(stability(points, k), 2)}
            for k in range(2, 7)
        ],
        "groups": [
            {"size": int((labels == g).sum()), **data[labels == g].mean().round(3).to_dict()} for g in range(GROUPS)
        ],
        "points": sample[["Income", "Spending", "group"]].astype(int).to_numpy().tolist(),
        "model": {
            "features": FEATURES, "log": LOG, "root": ROOT, "mean": scaler.mean_.tolist(),
            "scale": scaler.scale_.tolist(), "centers": centers.tolist(),
        },
    }


if __name__ == "__main__":
    result = build()
    (HERE / "segments.json").write_text(json.dumps(result), encoding="utf-8")
    print(pd.DataFrame(result["choices"]).to_string(index=False))
    print(pd.DataFrame(result["groups"]).T.to_string())

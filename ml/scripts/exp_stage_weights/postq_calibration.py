"""Task 2: post-qualifying overconfidence. Walk-forward test of
  T: temperature p^a (normalised), a fitted on earlier races only
  G: grid prior p^a * exp(-b * (grid - 1)), (a, b) fitted on earlier races only
against the raw model, on model-only win chances and on the pooled forecast (current weight).

    uv run python scripts/exp_stage_weights/postq_calibration.py
"""

import numpy as np

from data import FLOOR, load_rows, logloss, pool

A_GRID = np.round(np.arange(0.4, 1.31, 0.05), 2)
B_GRID = np.round(np.arange(0.0, 0.61, 0.05), 2)
MIN_TRAIN = 15


def adjust(row, a, b):
    v = np.exp(a * np.log(row["p"]) - b * (row["grid"] - 1))
    v = np.maximum(v / v.sum(), FLOOR)
    return v / v.sum()


def fit(train, with_grid):
    best, best_loss = (1.0, 0.0), np.inf
    for a in A_GRID:
        for b in (B_GRID if with_grid else [0.0]):
            loss = np.mean([logloss(adjust(r, a, b), r) for r in train])
            if loss < best_loss:
                best, best_loss = (a, b), loss
    return best


def summary(name, rows, probs):
    ll = np.mean([logloss(p, r) for p, r in zip(probs, rows)])
    acc = np.mean([int(np.argmax(p) == r["win"]) for p, r in zip(probs, rows)])
    pw = np.mean([p[r["win"]] for p, r in zip(probs, rows)])
    print(f"  {name:28} logloss {ll:.3f}  winner acc {acc:.3f}  mean P(winner) {pw:.3f}")


def main():
    rows = sorted([r for r in load_rows() if r["stage"] == "post-qualifying"], key=lambda r: r["raceId"])
    test = rows[MIN_TRAIN:]
    out = {"raw": [], "T": [], "G": [], "grid only": []}
    fitted = []
    for i in range(MIN_TRAIN, len(rows)):
        r = rows[i]
        ta, _ = fit(rows[:i], False)
        ga, gb = fit(rows[:i], True)
        fitted.append((ta, ga, gb))
        out["raw"].append(r["p"])
        out["T"].append(adjust(r, ta, 0.0))
        out["G"].append(adjust(r, ga, gb))
        g = np.exp(-0.5 * (r["grid"] - 1))
        out["grid only"].append(g / g.sum())
    print(f"post-qualifying walk-forward, {len(test)} races {test[0]['raceId']}..{test[-1]['raceId']}")
    print(f"  last fit: temperature a={fitted[-1][0]}, grid prior a={fitted[-1][1]} b={fitted[-1][2]}")
    for name, probs in out.items():
        summary(name, test, probs)
    for label, sel in (("2026", lambda r: r["season"] == 2026),
                       ("2026 R11+", lambda r: r["raceId"] >= 202611)):
        idx = [k for k, r in enumerate(test) if sel(r)]
        print(f" {label} ({len(idx)} races)")
        for name, probs in out.items():
            summary(name, [test[k] for k in idx], [probs[k] for k in idx])
    idx = [k for k, r in enumerate(test) if r["q"] is not None]
    print(f" pooled with market at w=0.35 ({len(idx)} races)")
    for name in ("raw", "T", "G"):
        summary(name, [test[k] for k in idx], [pool(out[name][k], test[k]["q"], 0.35) for k in idx])
    summary("market", [test[k] for k in idx], [test[k]["q"] for k in idx])


if __name__ == "__main__":
    main()

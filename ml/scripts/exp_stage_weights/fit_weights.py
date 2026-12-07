"""Task 1: model weight per stage in the logarithmic pool with Polymarket.

    uv run python scripts/exp_stage_weights/fit_weights.py

Scores pooled winner log loss on every race with both a walk-forward model forecast and an
archived market price. Reports the in-sample optimum, a walk-forward weight (fitted on earlier
races only, scored on the next) and a race bootstrap of the optimum."""

import numpy as np

from data import STAGES, load_rows, logloss, pool

GRID = np.round(np.arange(0.0, 1.0001, 0.05), 2)


def mean_loss(rows, w):
    return float(np.mean([logloss(pool(r["p"], r["q"], w), r) for r in rows]))


def best(rows):
    losses = [mean_loss(rows, w) for w in GRID]
    return float(GRID[int(np.argmin(losses))])


def main():
    rows = [r for r in load_rows() if r["q"] is not None]
    rng = np.random.default_rng(0)
    for stage in STAGES:
        sr = sorted([r for r in rows if r["stage"] == stage], key=lambda r: r["raceId"])
        if not sr:
            continue
        table = {w: mean_loss(sr, w) for w in (0.0, 0.2, 0.35, 0.5, 1.0)}
        opt = best(sr)
        boots = [best([sr[i] for i in rng.integers(0, len(sr), len(sr))]) for _ in range(300)]
        wf = []
        for i in range(8, len(sr)):
            w = best(sr[:i])
            wf.append((logloss(pool(sr[i]["p"], sr[i]["q"], w), sr[i]),
                       logloss(pool(sr[i]["p"], sr[i]["q"], {"pre-weekend": 0.2}.get(stage, 0.35)), sr[i])))
        wf = np.array(wf)
        print(f"{stage}: races {len(sr)} ({sr[0]['raceId']}..{sr[-1]['raceId']})")
        print("  loss by w: " + ", ".join(f"{w}: {v:.3f}" for w, v in table.items()))
        print(f"  in-sample best w {opt}, loss {mean_loss(sr, opt):.3f}; bootstrap w p10/p50/p90 "
              f"{np.percentile(boots, 10):.2f}/{np.percentile(boots, 50):.2f}/{np.percentile(boots, 90):.2f}")
        print(f"  walk-forward ({len(wf)} races): refit w {wf[:, 0].mean():.3f} vs current w {wf[:, 1].mean():.3f}")
        for season in sorted({r["season"] for r in sr}):
            s = [r for r in sr if r["season"] == season]
            print(f"    {season} n={len(s)} best w {best(s)} loss@cur {mean_loss(s, {'pre-weekend': 0.2}.get(stage, 0.35)):.3f}")


if __name__ == "__main__":
    main()

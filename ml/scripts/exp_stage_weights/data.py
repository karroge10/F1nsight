"""Shared loader: walk-forward backtest win chances per race and stage, joined with archived
Polymarket prices (reports/exp/market/matched_probabilities.json) and the actual winner."""

import json
from pathlib import Path

import numpy as np

ML = Path(__file__).resolve().parents[2]
HISTORY = ML.parent / "data" / "predictions" / "history"
MARKET = ML / "reports" / "exp" / "market" / "matched_probabilities.json"
STAGES = ["pre-weekend", "post-practice", "post-qualifying"]
FLOOR = 1e-6


def load_rows():
    """One dict per (race, stage): ids, model pWin, grid (post-qualifying), winner, market or None."""
    market = {}
    for row in json.loads(MARKET.read_text(encoding="utf-8")):
        market[(row["raceId"], row["stage"])] = dict(zip(row["driverIds"], row["market"]))
    rows = []
    for path in sorted(HISTORY.glob("*.json")):
        doc = json.loads(path.read_text(encoding="utf-8"))
        season, rnd = doc["race"]["season"], doc["race"]["round"]
        race_id = season * 100 + rnd
        winner = (doc.get("actual") or {}).get("winner")
        if not winner:
            continue
        grid = {d["driverId"]: d.get("grid") for d in doc["drivers"]}
        stages = {doc["race"]["stage"]: doc["drivers"], **{k: v["drivers"] for k, v in doc["otherStages"].items()}}
        for stage in STAGES:
            drivers = stages.get(stage)
            if not drivers:
                continue
            ids = [d["driverId"] for d in drivers]
            if winner not in ids:
                continue
            p = np.maximum(np.array([d["pWin"] for d in drivers], float), FLOOR)
            mk = market.get((race_id, stage))
            q = None
            if mk and winner in mk and sum(i in mk for i in ids) >= 0.8 * len(ids):
                q = np.array([mk.get(i, 0.0) for i in ids], float)
                q = np.maximum(q, FLOOR)
                q = q / q.sum()
            rows.append({"raceId": race_id, "season": season, "stage": stage, "ids": ids,
                         "p": p / p.sum(), "q": q, "win": ids.index(winner),
                         "grid": np.array([grid.get(i) or 25 for i in ids], float)})
    return rows


def pool(p, q, w):
    v = p ** w * q ** (1 - w)
    return v / v.sum()


def logloss(prob, row):
    return -float(np.log(max(prob[row["win"]], FLOOR)))

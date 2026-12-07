import pytest

from scripts import retrain_if_better as gate


def _backtest(post_q_loss, post_q_spearman, pre_loss, race_ids=(202601, 202602)):
    races = []
    for race_id in race_ids:
        stages = {"post-qualifying": {"logLossWin": post_q_loss, "spearman": post_q_spearman},
                  "pre-weekend": {"logLossWin": pre_loss}}
        races.append({"raceId": race_id, "stages": stages})
    return {"races": races}


CURRENT = _backtest(1.221, 0.706, 1.781)


@pytest.mark.parametrize(
    ("candidate", "better_or_equal", "worse"),
    [
        # the R20 rejection: spearman 0.0014 lower, the rest level
        (_backtest(1.221, 0.7046, 1.7815), True, []),
        (_backtest(1.200, 0.708, 1.770), True, []),
        # one criterion far past the noise blocks even when the others improve
        (_backtest(1.150, 0.700, 1.770), False, ["post-qualifying spearman"]),
        # every criterion a bit worse: no single one is a wide regression, the sum is
        (_backtest(1.260, 0.7045, 1.788), False, ["combined score -1.19"]),
    ],
)
def test_gate_weighs_criteria_together(candidate, better_or_equal, worse):
    comparison = gate.compare_backtests(CURRENT, candidate)
    assert comparison["better_or_equal"] is better_or_equal
    assert comparison["worse"] == worse


def test_gate_compares_only_races_both_backtests_cover():
    candidate = _backtest(1.221, 0.706, 1.781, race_ids=(202601, 202602, 202603))
    candidate["races"][2]["stages"]["post-qualifying"]["spearman"] = 0.0
    comparison = gate.compare_backtests(CURRENT, candidate)
    assert comparison["races"] == 2
    assert comparison["better_or_equal"] is True

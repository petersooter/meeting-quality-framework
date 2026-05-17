"""Tests for the meeting quality framework."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from mqf import score_quick, score_detailed, build_trend, check_alerts, MeetingScore
from mqf.tracker import compute_trend, compute_streak


def test_quick_score_clamps():
    assert score_quick("Test", 15).score == 10
    assert score_quick("Test", -5).score == 0


def test_quick_score_rating():
    assert score_quick("Test", 10).rating == "You rock"
    assert score_quick("Test", 7).rating == "Still impressed"
    assert score_quick("Test", 3).rating == "Good start"
    assert score_quick("Test", 0).rating == "Was this a CS meeting?"


def test_quick_low_value():
    assert score_quick("Test", 4).is_low_value is True
    assert score_quick("Test", 5).is_low_value is False


def test_detailed_counts_yes():
    responses = [True] * 7 + [False] * 3
    result = score_detailed("Test", responses)
    assert result.score == 7


def test_detailed_all_yes():
    result = score_detailed("Test", [True] * 10)
    assert result.score == 10
    assert result.rating == "You rock"


def test_detailed_requires_10():
    try:
        score_detailed("Test", [True] * 9)
        assert False, "Should have raised"
    except ValueError:
        pass


def test_detailed_dimension_scores():
    responses = [True, False] * 5
    result = score_detailed("Test", responses)
    assert result.dimension_scores is not None
    assert len(result.dimension_scores) == 10


def test_trend_up():
    assert compute_trend([3, 4, 5, 7, 8]) == "up"


def test_trend_down():
    assert compute_trend([8, 7, 5, 4, 3]) == "down"


def test_trend_stable():
    assert compute_trend([6, 6, 7, 6, 6]) == "stable"


def test_streak():
    assert compute_streak([8, 7, 3, 2, 4]) == 3
    assert compute_streak([8, 7, 8]) == 0
    assert compute_streak([3, 3, 3]) == 3


def test_intervention_trigger():
    meetings = [MeetingScore("X", s, "", "", None, None) for s in [7, 3, 2, 1]]
    trend = build_trend("X", meetings)
    assert trend.needs_intervention is True
    assert trend.low_value_streak == 3


def test_no_intervention_needed():
    meetings = [MeetingScore("X", s, "", "", None, None) for s in [6, 7, 8]]
    trend = build_trend("X", meetings)
    assert trend.needs_intervention is False


def test_check_alerts():
    good = build_trend("Good", [MeetingScore("Good", s, "", "", None, None) for s in [7, 8, 6]])
    bad  = build_trend("Bad",  [MeetingScore("Bad",  s, "", "", None, None) for s in [3, 2, 1]])
    alerts = check_alerts([good, bad])
    assert len(alerts) == 1
    assert alerts[0].account_name == "Bad"


if __name__ == "__main__":
    tests = [v for k, v in globals().items() if k.startswith("test_")]
    passed = failed = 0
    for t in tests:
        try:
            t()
            print(f"  PASS  {t.__name__}")
            passed += 1
        except AssertionError as e:
            print(f"  FAIL  {t.__name__}  {e}")
            failed += 1
    print(f"\n{passed} passed, {failed} failed")

"""
Tracks meeting quality trends over time for an account.
Computes rolling averages, trend direction, and low-value streaks.
"""

from dataclasses import dataclass, field
from typing import List, Optional
from .scorer import MeetingScore


@dataclass
class AccountTrend:
    account_name: str
    scores: List[int]
    avg_30d: float
    trend: str                  # up | down | stable
    low_value_streak: int
    meetings_30d: int
    needs_intervention: bool

    @property
    def summary(self) -> str:
        direction = {"up": "improving", "down": "declining", "stable": "stable"}.get(self.trend, self.trend)
        streak_note = f" ({self.low_value_streak} consecutive low-value meetings)" if self.low_value_streak >= 2 else ""
        return f"avg {self.avg_30d:.1f}/10 over {self.meetings_30d} meetings, {direction}{streak_note}"


def compute_trend(scores: List[int]) -> str:
    """Determine trend from a list of recent scores (oldest first)."""
    if len(scores) < 2:
        return "stable"
    recent   = scores[-3:] if len(scores) >= 3 else scores
    earlier  = scores[:-len(recent)] if len(scores) > len(recent) else []
    if not earlier:
        diff = recent[-1] - recent[0]
        if diff >= 2:
            return "up"
        if diff <= -2:
            return "down"
        return "stable"
    avg_recent  = sum(recent) / len(recent)
    avg_earlier = sum(earlier) / len(earlier)
    if avg_recent > avg_earlier + 0.5:
        return "up"
    if avg_recent < avg_earlier - 0.5:
        return "down"
    return "stable"


def compute_streak(scores: List[int], threshold: int = 5) -> int:
    """Count consecutive low-value meetings from the end of the list."""
    streak = 0
    for s in reversed(scores):
        if s < threshold:
            streak += 1
        else:
            break
    return streak


def build_trend(account_name: str, meeting_scores: List[MeetingScore]) -> AccountTrend:
    """Build an AccountTrend from a list of MeetingScore objects (chronological order)."""
    scores = [m.score for m in meeting_scores]
    avg = round(sum(scores) / len(scores), 1) if scores else 0.0
    trend = compute_trend(scores)
    streak = compute_streak(scores)
    return AccountTrend(
        account_name=account_name,
        scores=scores,
        avg_30d=avg,
        trend=trend,
        low_value_streak=streak,
        meetings_30d=len(scores),
        needs_intervention=(streak >= 3),
    )

"""
Low-value streak alerts and intervention options.
Triggered when 3+ consecutive meetings score below the threshold.
"""

from typing import List
from .tracker import AccountTrend


INTERVENTION_OPTIONS = [
    "Run /strategize for full recovery plan",
    "Skip next meeting — break the pattern",
    "Restructure agenda: single high-impact topic only",
    "Acknowledge — conscious choice to continue as-is",
]


def check_alerts(trends: List[AccountTrend]) -> List[AccountTrend]:
    """Return accounts that need immediate intervention (streak >= 3)."""
    return [t for t in trends if t.needs_intervention]


def format_alert(trend: AccountTrend) -> str:
    options = "\n".join(f"  {i+1}. {o}" for i, o in enumerate(INTERVENTION_OPTIONS))
    return (
        f"LOW-VALUE STREAK ALERT: {trend.account_name}\n"
        f"{trend.low_value_streak} consecutive meetings below threshold.\n"
        f"Recent scores: {trend.scores[-trend.low_value_streak:]}\n"
        f"\nDecide how to proceed:\n{options}"
    )

"""
Meeting quality scoring engine.
Scores meetings on a 0-10 scale via either quick mode (single number)
or detailed mode (10 yes/no questions).
"""

from dataclasses import dataclass, field
from datetime import date
from typing import Dict, List, Optional


QUESTIONS = [
    "Did I deliver real value, or just talk a lot?",
    "Did the customer leave clearer than they entered?",
    "Did I ask uncomfortable questions, or avoid them?",
    "Did I steer toward outcomes, not features?",
    "Did I tie anything back to their KPIs or business goals?",
    "Did I spot risks, or pretend they don't exist?",
    "Did I push back where needed, or play nice CSM?",
    "Did we lock in clear owners and next steps?",
    "Could the customer explain to their boss why this meeting mattered?",
    "If renewal was tomorrow, did this meeting help?",
]

DIMENSIONS = [
    "Substance over volume",
    "Clarity creation",
    "Courage",
    "Business focus",
    "Strategic alignment",
    "Honesty",
    "Backbone",
    "Accountability",
    "Value articulation",
    "Renewal impact",
]


@dataclass
class MeetingScore:
    account_name: str
    score: int                          # 0-10
    rating: str
    icon: str
    responses: Optional[List[bool]]     # None if quick mode
    dimension_scores: Optional[Dict[str, bool]]
    scored_at: date = field(default_factory=date.today)

    @property
    def is_low_value(self) -> bool:
        return self.score < 5

    def as_dict(self) -> dict:
        return {
            "account_name":   self.account_name,
            "score":          self.score,
            "rating":         self.rating,
            "icon":           self.icon,
            "scored_at":      str(self.scored_at),
            "is_low_value":   self.is_low_value,
        }


def _classify(score: int) -> tuple:
    if score == 10:
        return "You rock", "⚡"
    if score >= 5:
        return "Still impressed", "⚡"
    if score >= 1:
        return "Good start", "⚠️"
    return "Was this a CS meeting?", "💤"


def score_quick(account_name: str, score: int, today: Optional[date] = None) -> MeetingScore:
    """Score a meeting with a single number (0-10)."""
    score = max(0, min(10, int(score)))
    rating, icon = _classify(score)
    return MeetingScore(
        account_name=account_name,
        score=score,
        rating=rating,
        icon=icon,
        responses=None,
        dimension_scores=None,
        scored_at=today or date.today(),
    )


def score_detailed(
    account_name: str,
    responses: List[bool],
    today: Optional[date] = None,
) -> MeetingScore:
    """
    Score a meeting from 10 yes/no responses.
    responses: list of 10 booleans corresponding to QUESTIONS.
    """
    if len(responses) != 10:
        raise ValueError(f"Expected 10 responses, got {len(responses)}")
    score = sum(responses)
    rating, icon = _classify(score)
    dimension_scores = {dim: val for dim, val in zip(DIMENSIONS, responses)}
    return MeetingScore(
        account_name=account_name,
        score=score,
        rating=rating,
        icon=icon,
        responses=responses,
        dimension_scores=dimension_scores,
        scored_at=today or date.today(),
    )

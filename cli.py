#!/usr/bin/env python3
"""
meeting-quality-framework CLI

Usage:
  python cli.py score                        # Interactive quick score
  python cli.py score --detailed             # 10-question mode
  python cli.py trend --account "Acme Corp"  # Show trend for an account
  python cli.py report                       # Full portfolio report
"""

import argparse
import csv
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from mqf import (
    score_quick, score_detailed, build_trend,
    check_alerts, format_alert, QUESTIONS, MeetingScore,
)

HISTORY_FILE = "data/meeting_history.csv"


def load_history(path: str = HISTORY_FILE) -> dict:
    """Load meeting history from CSV. Returns {account_name: [MeetingScore, ...]}."""
    history = {}
    p = Path(path)
    if not p.exists():
        return history
    with open(p, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            name  = row["account_name"]
            score = MeetingScore(
                account_name=name,
                score=int(row["score"]),
                rating=row.get("rating", ""),
                icon=row.get("icon", ""),
                responses=None,
                dimension_scores=None,
                scored_at=date.fromisoformat(row.get("scored_at", str(date.today()))),
            )
            history.setdefault(name, []).append(score)
    return history


def save_score(score: MeetingScore, path: str = HISTORY_FILE) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    write_header = not p.exists()
    with open(p, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["account_name", "score", "rating", "icon", "scored_at"])
        if write_header:
            writer.writeheader()
        writer.writerow(score.as_dict())


def cmd_score(args) -> None:
    account = input("Account name: ").strip()
    if args.detailed:
        print(f"\nRate each question Y/N for: {account}\n")
        responses = []
        for i, q in enumerate(QUESTIONS, 1):
            ans = input(f"  {i:2}. {q}\n      Y/N: ").strip().upper()
            responses.append(ans == "Y")
        result = score_detailed(account, responses)
    else:
        raw = input(f"Score for {account} (0-10): ").strip()
        result = score_quick(account, int(raw))

    print(f"\n  {result.icon}  {result.account_name}: {result.score}/10 — {result.rating}")
    if result.is_low_value:
        print("  Warning: Low-value meeting. Check streak trend.")

    save_score(result)
    print(f"  Saved to {HISTORY_FILE}\n")


def cmd_trend(args) -> None:
    history = load_history()
    if args.account not in history:
        print(f"No history found for '{args.account}'")
        return
    trend = build_trend(args.account, history[args.account])
    print(f"\n  {trend.account_name}")
    print(f"  {trend.summary}")
    print(f"  Scores: {trend.scores}")
    if trend.needs_intervention:
        print(f"\n{format_alert(trend)}")
    print()


def cmd_report(args) -> None:
    history = load_history()
    if not history:
        print("No meeting history found. Run 'python cli.py score' first.")
        return

    trends = [build_trend(name, scores) for name, scores in history.items()]
    trends.sort(key=lambda t: t.avg_30d)

    print(f"\n  {'ACCOUNT':<28} {'AVG':>5}  {'TREND':>8}  {'STREAK':>6}")
    print(f"  {'-'*55}")
    for t in trends:
        trend_icon = {"up": "↑", "down": "↓", "stable": "→"}.get(t.trend, "→")
        streak_flag = " ⚠️" if t.needs_intervention else ""
        print(f"  {t.account_name:<28} {t.avg_30d:>5.1f}  {trend_icon:>8}  {t.low_value_streak:>6}{streak_flag}")

    alerts = check_alerts(trends)
    if alerts:
        print(f"\n  {len(alerts)} account(s) need intervention:\n")
        for a in alerts:
            print(format_alert(a))
    print()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Meeting Quality Framework CLI")
    sub = parser.add_subparsers(dest="command")

    p_score = sub.add_parser("score", help="Score a meeting")
    p_score.add_argument("--detailed", action="store_true", help="Answer all 10 questions")
    p_score.set_defaults(func=cmd_score)

    p_trend = sub.add_parser("trend", help="Show trend for an account")
    p_trend.add_argument("--account", required=True)
    p_trend.set_defaults(func=cmd_trend)

    p_report = sub.add_parser("report", help="Full portfolio report")
    p_report.set_defaults(func=cmd_report)

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
    else:
        args.func(args)

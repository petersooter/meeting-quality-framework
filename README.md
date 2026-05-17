# meeting-quality-framework

A self-assessment system for evaluating CS meeting effectiveness. Tracks quality trends, detects low-value streaks, and triggers intervention alerts before relationship deterioration becomes visible in health scores.

The core insight: most CSMs know when a meeting went well. The problem is they don't track it systematically, so the signal never aggregates into a trend. By the time the health score turns red, the meeting quality has been declining for two months.

Part of the [leaf-brain](https://github.com/petersooter/leaf-brain) intelligence layer, running after every customer call via the `/process-meeting` skill.

---

## Quickstart

```bash
git clone https://github.com/petersooter/meeting-quality-framework.git
cd meeting-quality-framework

# Score a meeting (interactive)
python cli.py score

# Full portfolio report from sample data
python cli.py report --input data/sample_history.csv
```

---

## The 10 Questions

After each meeting, score how many of these applied (0-10):

| # | Question | What It Measures |
|---|----------|-----------------|
| 1 | Did I deliver real value, or just talk a lot? | Substance over volume |
| 2 | Did the customer leave clearer than they entered? | Clarity creation |
| 3 | Did I ask uncomfortable questions, or avoid them? | Courage |
| 4 | Did I steer toward outcomes, not features? | Business focus |
| 5 | Did I tie anything back to their KPIs or business goals? | Strategic alignment |
| 6 | Did I spot risks, or pretend they don't exist? | Honesty |
| 7 | Did I push back where needed, or play nice CSM? | Backbone |
| 8 | Did we lock in clear owners and next steps? | Accountability |
| 9 | Could the customer explain to their boss why this meeting mattered? | Value articulation |
| 10 | If renewal was tomorrow, did this meeting help? | Renewal impact |

### Score Tiers

| Score | Rating | Icon |
|-------|--------|------|
| 10 | You rock | ⚡ |
| 5-9 | Still impressed | ⚡ |
| 1-4 | Good start | ⚠️ |
| 0 | Was this a CS meeting? | 💤 |

---

## CLI Usage

### Score a meeting

```bash
# Quick mode — single number
python cli.py score
# Account name: Acme Corp
# Score for Acme Corp (0-10): 7

# Detailed mode — answer all 10 questions Y/N
python cli.py score --detailed
```

### View trend for an account

```bash
python cli.py trend --account "Acme Corp"
# Acme Corp
# avg 3.0/10 over 3 meetings, declining (3 consecutive low-value meetings)
#
# LOW-VALUE STREAK ALERT: Acme Corp
# 3 consecutive meetings below threshold.
# Decide how to proceed:
#   1. Run /strategize for full recovery plan
#   2. Skip next meeting — break the pattern
#   3. Restructure agenda: single high-impact topic only
#   4. Acknowledge — conscious choice to continue as-is
```

### Portfolio report

```bash
python cli.py report
#   ACCOUNT                       AVG   TREND  STREAK
#   -------------------------------------------------------
#   Delta Logistics              2.8       ↓       3 ⚠️
#   Acme Corp                    3.0       ↓       3 ⚠️
#   Bright Systems               8.0       ↑       0
#   Granite Financial            9.0       ↑       0
```

---

## Python API

```python
from mqf import score_quick, score_detailed, build_trend, check_alerts, MeetingScore

# Quick score
result = score_quick("Acme Corp", 6)
print(result.score, result.rating, result.is_low_value)

# Detailed score
result = score_detailed("Acme Corp", [True, True, False, True, True, False, True, True, False, True])
print(result.score)                  # 7
print(result.dimension_scores)       # {"Substance over volume": True, ...}

# Build trend from history
meetings = [
    MeetingScore("Acme Corp", 7, "Still impressed", "⚡", None, None),
    MeetingScore("Acme Corp", 4, "Good start",      "⚠️", None, None),
    MeetingScore("Acme Corp", 3, "Good start",      "⚠️", None, None),
    MeetingScore("Acme Corp", 2, "Good start",      "⚠️", None, None),
]
trend = build_trend("Acme Corp", meetings)
print(trend.avg_30d)             # 4.0
print(trend.trend)               # "down"
print(trend.low_value_streak)    # 3
print(trend.needs_intervention)  # True

# Check which accounts need intervention
alerts = check_alerts([trend])
```

---

## Low-Value Streak Alerts

When an account accumulates 3 or more consecutive meetings scoring below 5, the system surfaces a forcing function with four options:

1. **Run a strategy session** — full recovery plan for the account
2. **Skip the next meeting** — break the pattern deliberately
3. **Restructure the agenda** — single high-impact topic only
4. **Acknowledge** — conscious choice to continue, with awareness

The point is not to penalise low scores. It is to surface the pattern before it becomes invisible background noise.

### Run tests

```bash
python tests/test_scorer.py
# 14 passed, 0 failed
```

---

## Part of leaf-brain

This framework runs inside [leaf-brain](https://github.com/petersooter/leaf-brain) via `/process-meeting`. After every customer call, Granola transcripts are processed, a meeting quality score is recorded, and frontmatter is updated with the new average, trend, and streak. Accounts with declining trends surface in the morning briefing. Accounts hitting the 3-meeting streak threshold trigger an intervention prompt in `/today`.

---

## License

MIT

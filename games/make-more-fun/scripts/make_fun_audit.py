#!/usr/bin/env python3
"""Scaffold a blank make_more_fun audit for a named thing.

Usage:
    python3 make_fun_audit.py "Thing name" [-o OUT.md]

Prints to stdout unless -o is given. The template mirrors
references/audit-worksheet.md and the Required output in SKILL.md.
"""
import argparse
import datetime
import sys

TEMPLATE = """# Fun audit — {name}

Thing being audited: {name}
Who plays/uses it, and for how long at a time:
Date / build / link: {date}

Method: Yasuhara — fun occurs when tension is released
(forecast -> practice -> result). Every recommendation must name
its lever: moving / uniqueness / restriction, or competition /
chance / role play / vertigo.

## 1. Verdict

Where does tension build and release today — or why doesn't it? (1-2 lines)

## 2. Mechanics gate (Step 0)

Core action (jump / tap / drag / ...):
Can a first-time user forecast its result before acting? Pass / Fail — evidence:
If Fail, the feel/feedback fix that outranks everything below:

## 3. Loop map (Step 1)

| Phase | In this thing (one line) | Empty? |
|---|---|---|
| Recognition + desire (distinct target, invitation, mandatory condition) | | |
| Forecast (imagined result; time to picture it; tension) | | |
| Practice (repeatable action; consistent rules/physics) | | |
| Result (readable match/miss vs. forecast) | | |
| Release (excitement / security / joy; the exhale) | | |
| Next desire handed over (keep giving goals) | | |

Simultaneous loops stacked here (if any), and whether each result is visible:

## 4. Human habits (Step 2)

| Habit | Present? | Evidence | Smallest fix if missing |
|---|---|---|---|
| Moving (eyes pursue; next position to forecast) | | | |
| Uniqueness (one thing stands out; sort/match/collect/tidy) | | | |
| Restriction (pressure, not punishment) | | | |

Hard-ball check: which restriction punishes instead of pressuring?
What is the softer throw?

## 5. Four categories (Step 3) — not all four required

| Category | Present? | Evidence | Lean on it? Why? |
|---|---|---|---|
| Competition (compare: rival, rank, past self) | | | |
| Chance (one uncontrolled element) | | | |
| Role play (becoming; scene in the head) | | | |
| Vertigo (speed, height, fall, spin, scale) | | | |

The 1-2 categories this thing lives on:

## 6. Slide ladder (smallest rung first; one lever per rung)

| Rung | Change | Lever | New forecast/practice enabled | Risk |
|---|---|---|---|---|
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |
| 4 | | | | |
| 5 | | | | |

## 7. Remove / keep

Remove (blocks forecasting, second chaos, punishes, metric with no motive):
Keep untouched (carries the release):
Reason to run — what makes *now* matter, beyond score/timer?

## 8. Smallest test

One fresh player, no coaching. Record:
- Notice: found the distinct target unaided?
- Predict: could say what they expected before acting?
- Retry: after a miss — another try, or put it down?
- Exhale: where did they laugh / lean in / relax / say "yes"?

Result / decision (keep, adjust the throw, cut and save for next project):
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Scaffold a make_more_fun audit.")
    parser.add_argument("name", help='Name of the thing being audited, e.g. "Onboarding v2"')
    parser.add_argument("-o", "--out", help="Write to this file instead of stdout")
    args = parser.parse_args()

    text = TEMPLATE.format(name=args.name, date=datetime.date.today().isoformat())
    if args.out:
        with open(args.out, "w", encoding="utf-8") as handle:
            handle.write(text)
        print(f"wrote {args.out}", file=sys.stderr)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

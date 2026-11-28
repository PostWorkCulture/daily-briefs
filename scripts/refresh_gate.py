from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo


LONDON = ZoneInfo("Europe/London")
PROFILES = ("pete", "sofia")

# 28 Nov 2026 (Pete): three full editions a day. The fact of the day and TV Picks
# stay fixed for the whole day; everything else is refreshed in each edition.
EDITIONS = (
    ("morning", (5, 0), "Morning edition"),
    ("afternoon", (12, 30), "Afternoon edition"),
    ("evening", (17, 30), "Evening edition"),
)


def edition_for(now: datetime) -> dict | None:
    """The edition slot due at `now` (Europe/London); None before 05:00."""
    local = now.astimezone(LONDON)
    due = [e for e in EDITIONS if (local.hour, local.minute) >= e[1]]
    if not due:
        return None
    slot, _, label = due[-1]
    return {"date": local.date().isoformat(), "slot": slot, "label": label}


def published_edition(path: Path) -> tuple[str, str]:
    """(date, slot) of the published edition; older files count as a morning edition."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return "", ""
    edition = data.get("edition") or {}
    if edition.get("date") and edition.get("slot"):
        return str(edition["date"]), str(edition["slot"])
    return str((data.get("worldFact") or {}).get("date") or ""), "morning"


def published_date(path: Path) -> str:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return ""
    return str((data.get("worldFact") or {}).get("date") or "")


def should_run_refresh(event_name: str, now: datetime, root: Path) -> tuple[bool, str]:
    if event_name != "schedule":
        return True, f"{event_name or 'manual'} event"

    london_now = now.astimezone(LONDON)
    due = edition_for(london_now)
    if due is None:
        return False, f"before 05:00 Europe/London ({london_now:%H:%M})"

    stale = [
        profile
        for profile in PROFILES
        if published_edition(root / "data" / f"{profile}.json") != (due["date"], due["slot"])
    ]
    if stale:
        return True, f"{due['label']} for {due['date']} not yet published: {', '.join(stale)}"
    return False, f"today's {due['date']} {due['label'].lower()} is already published"


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    now = datetime.now(LONDON)
    should_run, reason = should_run_refresh(os.environ.get("EVENT_NAME", ""), now, root)
    output = os.environ.get("GITHUB_OUTPUT")
    if output:
        with Path(output).open("a", encoding="utf-8") as handle:
            handle.write(f"should_run={'true' if should_run else 'false'}\n")
    print(f"Refresh gate: {'run' if should_run else 'skip'} because {reason}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

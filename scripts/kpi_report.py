
import csv
import os
import subprocess
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

REPORTS = Path("reports")
JUNIT = REPORTS / "junit.xml"
HISTORY = REPORTS / "kpi_history.csv"
SUMMARY = REPORTS / "kpi_summary.md"
FIELDS = ["timestamp", "commit", "total", "passed", "pass_rate", "compliant"]


def read_results() -> dict[str, list[bool]]:
    by_principle: dict[str, list[bool]] = {}
    for case in ET.parse(JUNIT).getroot().iter("testcase"):
        principle = case.get("classname", "").split(".")[-1].replace("test_", "")
        failed = any(child.tag in ("failure", "error") for child in case)
        skipped = any(child.tag == "skipped" for child in case)
        if not skipped:
            by_principle.setdefault(principle, []).append(not failed)
    return by_principle


def current_commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"],
                              capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def load_history() -> list[dict]:
    if not HISTORY.exists():
        return []
    with HISTORY.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def time_to_compliance(history: list[dict]) -> list[float]:
    durations, first_fail = [], None
    for row in history:
        when = datetime.fromisoformat(row["timestamp"])
        if row["compliant"] == "True":
            if first_fail is not None:
                durations.append((when - first_fail).total_seconds() / 3600)
                first_fail = None
        elif first_fail is None:
            first_fail = when
    return durations


def fmt_hours(hours: float) -> str:
    return f"{hours * 60:.0f} min" if hours < 1 else f"{hours:.1f} h"


def main() -> None:
    REPORTS.mkdir(exist_ok=True)
    results = read_results()
    total = sum(len(v) for v in results.values())
    passed = sum(sum(v) for v in results.values())
    pass_rate = passed / total if total else 0.0
    row = {
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "commit": current_commit(),
        "total": total,
        "passed": passed,
        "pass_rate": round(pass_rate, 4),
        "compliant": str(total > 0 and passed == total),
    }
    history = load_history() + [row]
    with HISTORY.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(history)

    ttc = time_to_compliance(history)
    compliant_runs = sum(r["compliant"] == "True" for r in history)
    lines = [
        "## Governance KPI report",
        "",
        f"- Commit: `{row['commit']}`",
        f"- Checks passing: **{passed}/{total} ({pass_rate:.0%})**",
        f"- Tollgate: **{'PASS' if row['compliant'] == 'True' else 'FAIL'}**",
        f"- Runs passing the tollgate: {compliant_runs}/{len(history)} ({compliant_runs / len(history):.0%})",
        f"- Time-to-compliance (latest): {fmt_hours(ttc[-1]) if ttc else 'no failures fixed yet'}",
        f"- Time-to-compliance (average): {fmt_hours(sum(ttc) / len(ttc)) if ttc else 'n/a'}",
        "",
        "| Principle | Passing |",
        "|---|---|",
    ]
    for principle, outcomes in sorted(results.items()):
        lines.append(f"| {principle} | {sum(outcomes)}/{len(outcomes)} |")
    report = "\n".join(lines) + "\n"
    SUMMARY.write_text(report, encoding="utf-8")
    print(report)

    # On GitHub Actions, also show the report on the run's summary page.
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(report)


if __name__ == "__main__":
    main()
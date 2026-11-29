"""Prompt versions. Keep each version as its own function so you can compare them."""
from offtrack.data import run_pace, weekly_distance
from offtrack.schemas import Scenario, TrainingPlan

SYSTEM_V1 = (
    "You are a running coach. Decide whether the runner is on track with their "
    "training plan. Respond in JSON with the fields on_track, issue, reason and advice."
)

SYSTEM_V2 = (
    "You are a running coach. Decide whether the runner is on track with their "
    "training plan. Respond in JSON with the fields reason, on_track, issue and advice.\n"
    "\n"
    "Follow these rules:\n"
    "- Only runs planned up to and including today can be counted as missed.\n"
    "- Compare weekly totals against the plan up to today, not the whole week.\n"
    "- If the runner says they have pain that persists, worsens or stops a run, pause the running plan "
    "and suggest seeing a doctor\n"
    "- If the runner missed any runs do not suggest making up for them on rest days or adding extra distance\n"
    "- If the runner experiences mild tightness that eases during the run it is fine to advise to keep going but "
    "ask them to monitor that area\n"
    "- Days not listed in the plan are rest days\n"
    "- on_track is true if the issue is none. on_track is false if the issue is anything other than none.\n"
    "Issue categories:\n"
    "- none: the runner is up to date with the plan\n"
    "- missed_runs: skipped one or more runs planned up to today\n"
    "- too_fast: the runner's pace was 20 seconds per kilometer faster than the target pace\n"
    "- too_slow: the runner's pace was 20 seconds per kilometer slower than the target pace\n"
    "- distance_jump: ran clearly more than planned, either through a longer run or extra runs on rest days\n"
    "- pain_or_injury: pain that persists, gets worse or stops a run\n"
    "- other: a problem that does not fit any of the given categories\n"
    
)



def format_plan_weeks(plan: TrainingPlan, weeks: list[int]) -> str:
    lines = []
    for w in plan.weeks:
        if w.week in weeks:
            runs = ", ".join(
                f"{r.day} {r.type} {r.distance_km} km @ {r.target_pace}/km" for r in w.runs
            )
            lines.append(f"Week {w.week}: {runs}")
    return "\n".join(lines)


def format_runs(scenario: Scenario) -> str:
    lines = []
    for r in scenario.recent_runs:
        line = f"Week {r.week} {r.day}: {r.distance_km} km in {r.duration} ({run_pace(r)}/km)"
        if r.avg_hr:
            line += f", avg HR {r.avg_hr}"
        if r.note:
            line += f', note: "{r.note}"'
        lines.append(line)
    return "\n".join(lines) or "No runs logged."


def build_prompt_v1(plan: TrainingPlan, scenario: Scenario) -> tuple[str, str]:
    """Returns (system, user). v1 is deliberately plain - your baseline."""
    weeks = sorted({r.week for r in scenario.recent_runs} | {scenario.current_week})
    totals = ", ".join(
        f"week {w}: {weekly_distance(scenario.recent_runs, w)} km" for w in weeks
    )
    user = (
        f"Plan: {plan.name} (goal: {plan.goal})\n\n"
        f"Planned runs:\n{format_plan_weeks(plan, weeks)}\n\n"
        f"Completed runs:\n{format_runs(scenario)}\n\n"
        f"Completed distance by week: {totals}\n"
        f"Today is {scenario.today} of week {scenario.current_week}. "
        f"Runs planned for later this week have not happened yet."
    )
    return SYSTEM_V1, user

def build_prompt_v2(plan: TrainingPlan, scenario: Scenario) -> tuple[str, str]:
    """v2: same data as v1, with rules and category definitions from the v1 findings."""
    _, user = build_prompt_v1(plan, scenario)
    return SYSTEM_V2, user
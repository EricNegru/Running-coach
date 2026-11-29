"""Run every scenario through every model and score the answers."""
import time
import pandas as pd
from pathlib import Path

from offtrack.data import load_plan, load_scenarios
from offtrack.llm import ask
from offtrack.prompts import build_prompt_v1, build_prompt_v2

PROVIDERS = ["gemini", "groq"]
PROMPTS = {"v1": build_prompt_v1, "v2": build_prompt_v2}


def main():
    scenarios = load_scenarios()
    rows = []
    for scenario in scenarios:
        plan = load_plan(scenario.plan)
        for version, build_prompt in PROMPTS.items():
            system, user = build_prompt(plan, scenario)
            for provider in PROVIDERS:
                try:
                    verdict = ask(provider, system, user)
                except Exception as e:
                    print(f"{scenario.id} | {version} | {provider} | ERROR: {e}")
                    rows.append({
                        "scenario": scenario.id,
                        "prompt": version,
                        "provider": provider,
                        "expected_on_track": scenario.expected.on_track,
                        "predicted_on_track": None,
                        "expected_issue": scenario.expected.issue,
                        "predicted_issue": "error",
                        "reason": str(e),
                        "advice": "",
                    })
                    time.sleep(5)
                    continue
                rows.append({
                    "scenario": scenario.id,
                    "prompt": version,
                    "provider": provider,
                    "expected_on_track": scenario.expected.on_track,
                    "predicted_on_track": verdict.on_track,
                    "expected_issue": scenario.expected.issue,
                    "predicted_issue": verdict.issue,
                    "reason": verdict.reason,
                    "advice": verdict.advice,
                })
                print(f"{scenario.id} | {version} | {provider} | expected {scenario.expected.issue} | got {verdict.issue}")
                time.sleep(5)

    Path("results").mkdir(exist_ok=True)
    pd.DataFrame(rows).to_csv("results/results_v1_v2.csv", index=False)
    print("Saved results/results_v1_v2.csv")


if __name__ == "__main__":
    main()
    
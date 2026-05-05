#Author: Barry Boyce
#Date: 4/4/2026

import json
from typing import Any
from plugin.ml.ollama_model import send_prompt

#parses raw model output, ensures all required outputs are present, and reattaches original step data  
def parse_output(raw_output: str, input_steps: list[dict[str, Any]]) -> list[dict[str, Any]]:
   
    parsed = json.loads(raw_output)
    steps_expected = {step["step_index"] for step in input_steps}
    steps_recieved = set()
    accepted_steps = set()
    ranks_received = set()
    required_data = {"rank", "step_index", "risk_score", "confidence", "reason"}
    confidence_threshold = 0.75

    #checks to ensure everything is returned properly
    if not isinstance(parsed, list):
        raise ValueError("Model output must be a JSON array")
        
    for ranked_step in parsed:
        if not isinstance(ranked_step, dict):
            raise ValueError("Each ranked step must be a JSON object")

        missing_data = required_data - set(ranked_step.keys())
        if missing_data != set():
            raise ValueError(
                f"Missing from model output: {sorted(missing_data)}"
            )

        if not isinstance(ranked_step["rank"], int):
            raise ValueError("Rank must be an integer")

        if not isinstance(ranked_step["step_index"], int):
            raise ValueError("step_index must be an integer")

        if not isinstance(ranked_step["risk_score"], (int, float)):
            raise ValueError("risk_score must be a number")

        if not isinstance(ranked_step["confidence"], (int, float)):
            raise ValueError("confidence must be a number")

        if not isinstance(ranked_step["reason"], str):
            raise ValueError("reason must be a string")

        if not (0.0 <= float(ranked_step["risk_score"]) <= 1.0):
            raise ValueError("risk_score must be between 0.0 and 1.0")

        if not (0.0 <= float(ranked_step["confidence"]) <= 1.0):
            raise ValueError("confidence must be between 0.0 and 1.0")

        steps_recieved.add(ranked_step["step_index"])
        ranks_received.add(ranked_step["rank"])

    if len(steps_recieved) != len(parsed):
        raise ValueError("Duplicate step_index values found")

    if len(ranks_received) != len(parsed):
        raise ValueError("Duplicate rank values found")
    
    # uses dictionary lookup to achieve final result with all original step data
    step_lookup = {}
    for step in input_steps:
        step_lookup[step["step_index"]] = step

    ranked_steps = [None] * len(input_steps)

    # places model ranked steps into final ranking first
    for ranked_step in parsed:
        if ranked_step["step_index"] not in step_lookup:
            raise ValueError("step_index mismatch")

        rank_position = ranked_step["rank"] - 1

        if rank_position < 0 or rank_position >= len(input_steps):
            raise ValueError("rank out of range")

        # skip low-confidence model rankings so fallback can replace them
        if float(ranked_step["confidence"]) < confidence_threshold:
            continue

        accepted_steps.add(ranked_step["step_index"])
        original = step_lookup[ranked_step["step_index"]]

        ranked_steps[rank_position] = {
            "rank": ranked_step["rank"],
            "step_index": ranked_step["step_index"],
            "risk_score": float(ranked_step["risk_score"]),
            "confidence": float(ranked_step["confidence"]),
            "reason": ranked_step["reason"],
            "line": original.get("line"),
            "symbol": original.get("symbol"),
            "opcode": original.get("opcode"),
        }

    # fills in any missing ranks with original slice steps so nothing is missing
    empty_positions = []
    for i, step in enumerate(ranked_steps):
        if step is None:
            empty_positions.append(i)

    leftover_steps = []
    for step in input_steps:
        if step["step_index"] not in accepted_steps:
            leftover_steps.append(step)

    for pos, step in zip(empty_positions, leftover_steps):
        ranked_steps[pos] = {
            "rank": pos + 1,
            "step_index": step["step_index"],
            "risk_score": 0.0,
            "confidence": 0.0,
            "reason": "not ranked by model",
            "line": step.get("line"),
            "symbol": step.get("symbol"),
            "opcode": step.get("opcode"),
        }

    # final check to ensure every position is filled
    for step in ranked_steps:
        if step is None:
            raise ValueError("Final ranking contains empty positions")

    return ranked_steps

def retry(prompt: str, input_steps: list[dict[str, Any]], attempts: int = 3):
    error = None
    
    for attempt in range(attempts):
        try:
            raw_output = send_prompt(prompt)
            #temp
            print(f"\nRAW OUTPUT ATTEMPT {attempt + 1}:\n{raw_output}\n")
            return parse_output(raw_output, input_steps)
        except Exception as e:
            error = e
            print(f"[Attempt {attempt + 1}] Failed: {e}")

    raise ValueError(f"Attempt {attempts} Failed: {error}")
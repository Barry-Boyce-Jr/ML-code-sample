# Author: Barry Boyce
# Date: 3/29/2026

import json
from schema.slice import SliceRequest, SliceStep


PROMPT = """
You are a ranking system for program slice steps.

Your task:
Rank ALL provided steps by how likely they are to be the ROOT CAUSE of an error or incorrect behavior.

IMPORTANT:
- Do NOT rank by input order
- Do NOT rank by step_index
- step_index is only an identifier

-------------------------
HOW TO RANK
-------------------------

Compare ALL steps against each other.

For each step, decide:
- Does this step CREATE or UPDATE an important value?
- Does this step CONTROL whether incorrect behavior happens?
- Does this step only PROPAGATE a value created earlier?
- Is this step mainly SETUP or BOOKKEEPING?

-------------------------
PRIORITY GUIDE
-------------------------

HIGH priority steps usually:
- create or update an important value later used incorrectly
- directly cause unsafe or incorrect behavior
- control whether an unsafe or incorrect path executes
- change values used in conditions, loop bounds, indexing, arithmetic, or memory access

MEDIUM priority steps usually:
- propagate or transform a value created earlier

LOW priority steps usually:
- setup or bookkeeping steps
- memory allocation alone
- argument passing alone
- return statements alone
- simple loads/stores that do not meaningfully change behavior

-------------------------
IMPORTANT INTERPRETATION RULES
-------------------------

A step does NOT create a value if it only reads or loads it.
Only steps that WRITE or UPDATE a value create or change it.

A load or read operation only observes an existing value and should usually be LOW or MEDIUM priority.

A step does NOT control program behavior just because it starts or enables execution.

Only steps that change values used in:
- conditions
- loops
- indexing
- arithmetic or core computation

truly control behavior.

-------------------------
ROOT CAUSE RULE
-------------------------

A root cause step is one that CHANGES a value that later affects program behavior.

A step is NOT a root cause if it only:
- starts execution
- enables a loop
- prepares data
- initializes structures
- calls a function without modifying important values
- passes arguments
- returns from a function

Initialization or setup steps are LOW priority unless they directly introduce incorrect values.

-------------------------
GENERAL RULES
-------------------------

- Do NOT rank a step highly just because it is a call, return, argument, load, or store
- Rank it highly ONLY if it meaningfully changes program state or controls behavior
- Prefer ROOT CAUSE over later effects
- If steps are similar, you MUST still choose one as more important
- Do NOT assign equal importance

-------------------------
STRICT OUTPUT REQUIREMENTS
-------------------------

- Each step_index must appear in EXACTLY ONE object
- Each object must contain EXACTLY ONE step_index
- Do NOT group multiple step_index values together
- Do NOT repeat step_index fields

- Each rank must be UNIQUE
- You MUST assign ranks 1 through N with NO duplicates
- You MUST NOT reuse rank values

INVALID:
- duplicate ranks
- grouped step_index values
- missing steps

-------------------------
OUTPUT FORMAT
-------------------------

Return ONLY a JSON array.

Each item must contain:
- rank (int)
- step_index (int)
- risk_score (0.0–1.0)
- confidence (0.0–1.0)
- reason (short string)

Rules:
- Rank ALL steps exactly once
- Use EACH step_index exactly once
- Highest risk_score must be rank 1
- No extra text outside JSON
"""


SCHEMA = {
    "rank": "integer",
    "step_index": "integer",
    "risk_score": "number",
    "confidence": "number",
    "reason": "string"
}


def build_input(slice_request: SliceRequest, slice_steps: list[SliceStep]) -> dict:
    return {
        "slice_request": slice_request.model_dump(),
        "slice_steps": organize_steps(slice_steps)
    }


def organize_steps(slice_steps: list[SliceStep]) -> dict:
    reformatted_steps = []

    for step in slice_steps:
        reformatted_steps.append({
            "line": step.line,
            "type": step.type,
            "step_index": step.step_index,
            "function": step.function,
            "symbol": step.symbol,
            "symbol_type": step.symbol_type,
            "opcode": step.opcode,
            "hover": step.hover
        })

    return {
        "step_count": len(reformatted_steps),
        "step_track": [s["step_index"] for s in reformatted_steps],
        "steps": reformatted_steps
    }


def translate_json(slice_request: SliceRequest, slice_steps: list[SliceStep]) -> str:
    input_data = build_input(slice_request, slice_steps)

    step_count = input_data["slice_steps"]["step_count"]
    step_track = input_data["slice_steps"]["step_track"]

    return f"""
{PROMPT}

There are {step_count} steps.

You MUST return exactly {step_count} items.

Use EACH step_index exactly once:
{json.dumps(step_track)}

REMINDER:
- step_index is NOT a ranking hint
- do NOT follow input order
- compare steps before ranking

Input:
{json.dumps(input_data, indent=2)}
"""
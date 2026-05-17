import os
import re
import glob
from pprint import pprint

from main import agent


TRACE_DIR = "./traces"


def parse_trace(file_path):

    with open(file_path, "r") as f:
        content = f.read()

    messages = []

    turns = re.findall(
        r"\*\*User\*\*\s*> (.*?)(?=\n###|\Z)",
        content,
        re.DOTALL
    )

    for turn in turns:

        messages.append(
            {
                "role": "user",
                "content": turn.strip()
            }
        )

    expected_names = []

    table_rows = re.findall(
        r"\|\s*\d+\s*\|\s*(.*?)\s*\|",
        content
    )

    if table_rows:
        expected_names = table_rows

    expected_end = (
        "`end_of_conversation`: **true**"
        in content.lower()
    )

    return {
        "messages": messages,
        "expected_names": expected_names,
        "expected_end": expected_end
    }


def count_tool_calls(agent_messages):

    count = 0

    for m in agent_messages:

        if hasattr(m, "type"):

            if m.type == "tool":
                count += 1

    return count


def evaluate_trace(file_path):

    trace = parse_trace(file_path)

    result = agent.invoke(
        {
            "messages": trace["messages"]
        }
    )

    output = result["structured_response"]

    predicted_names = [
        x.name
        for x in output.recommendations
    ]

    passed_names = (
        set(predicted_names)
        == set(trace["expected_names"])
    )

    passed_end = (
        output.end_of_conversation
        == trace["expected_end"]
    )

    tool_calls = count_tool_calls(
        result["messages"]
    )

    return {
        "trace": os.path.basename(file_path),
        "passed_names": passed_names,
        "passed_end": passed_end,
        "tool_calls": tool_calls,
        "expected": trace["expected_names"],
        "predicted": predicted_names
    }

files = sorted(
    glob.glob(
        os.path.join(
            TRACE_DIR,
            "*.md"
        )
    )
)

all_results = []

for file_path in files:

    result = evaluate_trace(
        file_path
    )

    all_results.append(
        result
    )

print("\n=== EVALUATION RESULTS ===\n")

for result in all_results:
    pprint(result)

passed = sum(
    1
    for r in all_results
    if r["passed_names"] and r["passed_end"]
)

print(
    f"\nPassed {passed}/{len(all_results)} traces"
)
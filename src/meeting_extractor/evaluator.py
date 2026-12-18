"""Evaluation helpers for extraction results."""
from meeting_extractor.extractor import extract_action_items


def evaluate_case(case):

    with open(
        case["transcript_file"],
        "r",
        encoding="utf-8"
    ) as file:
        transcript = file.read()

    result = extract_action_items(transcript)

    actual_count = len(result.action_items)
    expected_count = case["expected_count"]

    actual_owners = [
    item.owner
    for item in result.action_items
]

    expected_owners = case["expected_owners"]

    correct_owners = sum(
        actual == expected
        for actual, expected in zip(
            actual_owners,
            expected_owners
        )
    )

    total_owners = len(expected_owners)

    owner_accuracy = (
        correct_owners / total_owners * 100
        if total_owners > 0
        else 100.0 if not actual_owners else 0.0
)
    return {
        "count_match": actual_count == expected_count,
        "correct_owners": correct_owners,
        "total_owners": total_owners,
        "owner_accuracy": owner_accuracy
}


from tests.sample_cases import TEST_CASES


for case in TEST_CASES:

    evaluation = evaluate_case(case)

    print(f"\n{case['name']}")

    print(
        f"Task Count: "
        f"{'PASS' if evaluation['count_match'] else 'FAIL'}"
    )

    print(
        f"Owners: "
        f"{evaluation['correct_owners']}/"
        f"{evaluation['total_owners']} correct"
    )

    print(
        f"Owner Accuracy: "
        f"{evaluation['owner_accuracy']:.1f}%"
    )

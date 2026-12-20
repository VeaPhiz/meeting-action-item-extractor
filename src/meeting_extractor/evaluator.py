"""Evaluation helpers for extraction results."""
from meeting_extractor.extractor import extract_action_items
from difflib import SequenceMatcher
from tests.sample_cases import TEST_CASES

SIMILARITY_THRESHOLD = 0.85

def calculate_task_similarity(expected_task: str, actual_task: str) -> float:

    expected_task = expected_task.lower().strip()
    actual_task = actual_task.lower().strip()

    similarity = SequenceMatcher(
        None,
        expected_task,
        actual_task
    ).ratio()

    return similarity

def match_action_items(expected_items, actual_items):

    matches = []
    used_actual_indices = set()

    for expected in expected_items:

        best_match = None
        best_score = SIMILARITY_THRESHOLD
        best_index = None

        for index, actual in enumerate(actual_items):

            if index in used_actual_indices:
                continue

            similarity = calculate_task_similarity(
                expected["task"],
                actual.task
            )

            if similarity >= best_score:
                best_score = similarity
                best_match = actual
                best_index = index

        if best_match is not None:
            matches.append((expected, best_match))
            used_actual_indices.add(best_index)

    return matches

def normalize_value(value):
    if value is None:
        return None

    return value.strip().casefold()

def evaluate_case(case):

    with open(
        case["transcript_file"],
        "r",
        encoding="utf-8"
    ) as file:
        transcript = file.read()

    result = extract_action_items(transcript)

    actual_count = len(result.action_items)
    expected_count = len(case["expected_items"])

    matches = match_action_items(
        case["expected_items"],
        result.action_items
    )

    for expected, actual in matches:
        if normalize_value(expected["deadline"]) != normalize_value(actual.deadline):
            print(f"\nDeadline mismatch for: {expected['task']}")
            print(f"Expected: {expected['deadline']}")
            print(f"Actual: {actual.deadline}")
    correct_owners = sum(
        expected["owner"] == actual.owner
        for expected, actual in matches
    )
    
    total_items = len(case["expected_items"])

    owner_accuracy = (
        correct_owners / total_items * 100
        if total_items > 0
        else 100.0 if not result.action_items else 0.0
    )

    correct_deadlines = sum(
        normalize_value(expected["deadline"]) ==
        normalize_value(actual.deadline)
        for expected, actual in matches
    )

    correct_priorities = sum(
        normalize_value(expected["priority"]) ==
        normalize_value(actual.priority)
        for expected, actual in matches
    )

    return {
        "count_match": actual_count == expected_count,
        
        "correct_owners": correct_owners,
        "total_owners": total_items,
        "owner_accuracy": owner_accuracy,

        "correct_deadlines": correct_deadlines,
        "correct_priorities": correct_priorities,

        "total_items": total_items
    }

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
    print(
        f"Deadlines: "
        f"{evaluation['correct_deadlines']}/"
        f"{evaluation['total_items']} correct"
    )

    print(
        f"Priorities: "
        f"{evaluation['correct_priorities']}/"
        f"{evaluation['total_items']} correct"
    )

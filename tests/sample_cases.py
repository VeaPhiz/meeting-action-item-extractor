"""Sample inputs and expected extraction cases."""


TEST_CASES = [
    {
        "name": "basic_extraction",
        "transcript_file": "sample_data/transcript_1.txt",
        "expected_items": [
            {
                "owner": "John",
                "task": "Prepare the budget report",
                "priority": None,
                "deadline": "Friday"
            },
            {
                "owner": "Sarah",
                "task": "Contact the client",
                "priority": None,
                "deadline": None
            },
            {
                "owner": None,
                "task": "Update the website",
                "priority": None,
                "deadline": "Before launch"
            }
        ]
    },
    {
        "name": "ownership_ambiguity",
        "transcript_file": "sample_data/transcript_2.txt",
        "expected_items": [
            {
                "owner": "John",
                "task": "Make the budget report",
                "priority": None,
                "deadline": "Next Monday"
            },
            {
                "owner": "Sarah",
                "task": "Contact the client",
                "priority": None,
                "deadline": None
            },
            {
                "owner": "Alice",
                "task": "Help John with his task",
                "priority": None,
                "deadline": None
            }
        ]
    }
]
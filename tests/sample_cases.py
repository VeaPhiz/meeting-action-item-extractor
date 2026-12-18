"""Sample inputs and expected extraction cases."""


TEST_CASES = [
    {
        "name": "basic_extraction",
        "transcript_file": "sample_data/transcript_1.txt",
        "expected_count": 3,
        "expected_owners": [
            "John",
            "Sarah",
            None
        ]
    },
    {
        "name": "ownership_ambiguity",
        "transcript_file": "sample_data/transcript_2.txt",
        "expected_count": 3,
        "expected_owners": [
            "John",
            "Sarah",
            "Alice"
        ]
    }
]

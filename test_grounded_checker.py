import unittest

from grounded_checker import check_grounding, split_claims


class GroundedCheckerTests(unittest.TestCase):
    def test_supported_claim(self):
        result = check_grounding(
            "Customers may return unused items within 30 days with a receipt.",
            "Customers may return unused items within 30 days with a receipt.",
        )
        self.assertEqual(result["claims"][0]["verdict"], "SUPPORTED")
        self.assertEqual(result["overall"], "SUPPORTED")

    def test_unsupported_claim(self):
        result = check_grounding(
            "Customers may return unused items within 30 days.",
            "We offer free international shipping.",
        )
        self.assertEqual(result["claims"][0]["verdict"], "UNSUPPORTED")

    def test_partial_claim(self):
        result = check_grounding(
            "Customers may return unused items within 30 days with a receipt.",
            "Customers may return items within 30 days.",
        )
        self.assertEqual(result["claims"][0]["verdict"], "PARTIAL")

    def test_contradiction(self):
        result = check_grounding(
            "Refunds are available within 30 days.",
            "Refunds are not available within 30 days.",
        )
        self.assertEqual(result["claims"][0]["verdict"], "CONTRADICTED")

    def test_off_topic_stretch_case(self):
        result = check_grounding(
            "The service operates from Monday to Friday.",
            "The moon is made of cheese.",
        )
        self.assertEqual(result["claims"][0]["verdict"], "UNSUPPORTED")

    def test_required_facts(self):
        result = check_grounding(
            "Returns require a receipt and must be requested within 30 days.",
            "Returns require a receipt.",
            required_facts=["a receipt", "within 30 days"],
        )
        self.assertEqual(result["missing_required_facts"], ["within 30 days"])

    def test_splits_multiple_claims(self):
        self.assertEqual(
            split_claims("First claim. Second claim!\nThird claim?"),
            ["First claim.", "Second claim!", "Third claim?"],
        )

    def test_empty_answer(self):
        result = check_grounding("A reference policy.", "")
        self.assertEqual(result["claims"], [])
        self.assertEqual(result["overall"], "NO_CLAIMS")


if __name__ == "__main__":
    unittest.main()

import unittest

from label_studio_smpc import section_span_labels


class SectionSpanLabelTests(unittest.TestCase):
    def test_nested_dosage_labels_preserve_names_and_order(self):
        self.assertEqual(section_span_labels({"number": "4.2"}), [
            "DoseRecommendation.dose",
            "DoseRecommendation.frequency",
            "DoseRecommendation.route",
            "DoseRecommendation.duration",
            "DoseRecommendation.treatment_phase",
            "DoseRecommendation.indication.conditions",
            "DoseRecommendation.indication.applicability",
            "DoseRecommendation.adjustment",
            "DoseRecommendation.administration_instructions",
        ])

    def test_identity_labels_preserve_names_and_order(self):
        self.assertEqual(section_span_labels({"number": "2"}), ["Product.substances"])
        self.assertEqual(section_span_labels({"number": "7"}), [
            "Product.manufacturer",
            "Product.marketing_authorisation_holder",
        ])

    def test_unmapped_sections_have_no_labels(self):
        self.assertEqual(section_span_labels({"number": "6.4"}), [])
        self.assertEqual(section_span_labels({"number": None}), [])


if __name__ == "__main__":
    unittest.main()

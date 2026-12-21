import inspect
import unittest
from dataclasses import MISSING, fields
from typing import get_args, get_origin, get_type_hints
import types

import ontology


class OntologyTests(unittest.TestCase):
    def test_statement_hierarchy_and_product_identity(self):
        self.assertFalse(hasattr(ontology, 'Population'))
        hints = get_type_hints(ontology.Product)
        self.assertEqual(hints['name'], str)
        self.assertEqual(hints['substances'], list[str])
        self.assertEqual(get_args(hints['identity_evidence'])[1], list[ontology.Paragraph] | None)
        self.assertFalse(hasattr(ontology, 'Evidence'))

    def test_clinical_scalar_and_list_values_are_statements(self):
        for cls in (ontology.Indication, ontology.Warning, ontology.DoseRecommendation,
                    ontology.AdverseReaction, ontology.Interaction, ontology.Overdose,
                    ontology.Pharmacodynamics, ontology.Pharmacokinetics,
                    ontology.PreclinicalSafety):
            hints = get_type_hints(cls)
            for field in fields(cls):
                if field.name in {'paragraph', 'text', 'span_start', 'span_end'}:
                    continue
                hint = hints[field.name]
                if hint is str or hint == str | None:
                    self.assertIn(hint, (ontology.Statement, ontology.Statement | None))
                elif get_origin(hint) is list and get_args(hint)[0] is str:
                    self.fail(f'{cls.__name__}.{field.name} remains string-valued')

    def test_keyword_only_and_statement_fields(self):
        for cls in (ontology.Paragraph, ontology.Statement, ontology.Indication,
                    ontology.Product):
            for parameter in inspect.signature(cls).parameters.values():
                self.assertEqual(parameter.kind, inspect.Parameter.KEYWORD_ONLY)
        for cls in (ontology.Indication, ontology.Contraindication,
                    ontology.DoseRecommendation, ontology.AdverseReaction,
                    ontology.Warning, ontology.Pharmacokinetics):
            self.assertNotIn('populations', get_type_hints(cls))
            self.assertNotIn('special_populations', get_type_hints(cls))
        fields_by_name = {f.name: f for f in fields(ontology.Statement)}
        for name in ('paragraph', 'text', 'span_start', 'span_end'):
            self.assertIs(fields_by_name[name].default, MISSING)


if __name__ == '__main__':
    unittest.main()

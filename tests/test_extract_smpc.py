import unittest

import ontology
from extract_smpc import (aggregate, response_schema, section_guidance,
                          validate_extraction, validate_value)


class EvidenceValidationTests(unittest.TestCase):
    def setUp(self):
        self.section = {
            'text': 'Heading\nExact source excerpt. Another sentence.',
            'start': 100,
            'title': 'Heading',
            'section_id': 'smpc:1:4.4@100',
        }
        self.metadata = {
            'source_id': 'source', 'record_name': 'Document', 'language': 'en',
        }

    def validate_evidence(self, value):
        return validate_value(value, ontology.Evidence,
                              section=self.section, metadata=self.metadata)

    def test_exact_excerpt_has_document_offsets(self):
        quote = 'Exact source excerpt.'
        evidence = self.validate_evidence({'exact_text': quote})
        self.assertTrue(evidence.is_exact)
        self.assertEqual(evidence.span_start, 108)
        self.assertEqual(evidence.span_end, 108 + len(quote))
        self.assertEqual(evidence.source_id, 'source')
        self.assertEqual(evidence.section_id, self.section['section_id'])

    def test_unmatched_excerpt_is_preserved_without_offsets(self):
        quote = '  Nonverbatim excerpt.  '
        evidence = self.validate_evidence({'exact_text': quote})
        self.assertFalse(evidence.is_exact)
        self.assertEqual(evidence.exact_text, quote)
        self.assertIsNone(evidence.span_start)
        self.assertIsNone(evidence.span_end)

    def test_mixed_evidence_continues_extraction(self):
        result = validate_extraction({'warnings': [{
            'evidence': [
                {'exact_text': 'Exact source excerpt.'},
                {'exact_text': 'Nonverbatim excerpt.'},
            ],
        }, {
            'evidence': [{'exact_text': 'Another sentence.'}],
        }]}, self.section, self.metadata)
        evidence = result['warnings'][0]['evidence']
        self.assertEqual([item['is_exact'] for item in evidence], [True, False])
        self.assertIsNone(evidence[1]['span_start'])
        self.assertIsNone(evidence[1]['span_end'])
        self.assertEqual(len(result['warnings']), 2)

    def test_malformed_evidence_is_still_rejected(self):
        for value in ({'exact_text': 42}, []):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.validate_evidence(value)

    def test_unexpected_evidence_fields_are_ignored(self):
        evidence = self.validate_evidence({
            'exact_text': 'Exact source excerpt.',
            'is_exact': False,
            'source_id': 'unexpected source',
        })
        self.assertTrue(evidence.is_exact)
        self.assertEqual(evidence.source_id, 'source')
        with self.assertRaises(ValueError):
            self.validate_evidence({'unexpected': 'value'})

    def test_response_schema_only_requests_exact_text(self):
        schema = response_schema(ontology.Evidence)
        self.assertEqual(schema['type'], 'object')
        self.assertEqual(set(schema['properties']), {'exact_text'})
        self.assertEqual(schema['required'], ['exact_text'])
        statement = response_schema(ontology.Warning)
        self.assertIn('evidence', statement['required'])
        self.assertEqual(statement['properties']['evidence']['minItems'], 1)

    def test_new_clinical_records_validate_and_aggregate(self):
        info = validate_extraction({
            'name': 'Product',
            'overdose': [{'manifestations': ['Nausea'],
                          'evidence': [{'exact_text': 'Exact source excerpt.'}]}],
            'pharmacodynamics': [{
                                  'mechanism_of_action': 'Source mechanism',
                                  'evidence': [{'exact_text': 'Exact source excerpt.'}]}],
            'pharmacokinetics': [{'absorption': 'Rapid',
                                  'evidence': [{'exact_text': 'Exact source excerpt.'}]}],
            'preclinical_safety': [{'findings': ['No findings'],
                                    'evidence': [{'exact_text': 'Exact source excerpt.'}]}],
        }, self.section, self.metadata)
        product, _, _, _ = aggregate([{'information': info}], 'source')
        self.assertEqual(product['overdose'][0]['manifestations'], ['Nausea'])
        self.assertTrue(product['overdose'][0]['evidence'][0]['is_exact'])
        self.assertEqual(product['pharmacodynamics'][0]['mechanism_of_action'], 'Source mechanism')
        self.assertEqual(product['pharmacokinetics'][0]['absorption'], 'Rapid')
        self.assertEqual(product['preclinical_safety'][0]['findings'], ['No findings'])
        self.assertEqual(response_schema(ontology.Product)['properties']['overdose']['type'], 'array')

    def test_clinical_section_guidance_includes_new_sections(self):
        for section, title, template in (
            ('4.9', 'Overdose', 'human'),
            ('5.1', 'Pharmacodynamic properties', 'human'),
            ('5.2', 'Pharmacokinetic properties', 'human'),
            ('5.3', 'Preclinical safety data', 'human'),
            ('3.2', 'Toxicological properties', 'veterinary'),
        ):
            with self.subTest(section=section, title=title):
                self.assertEqual(section_guidance({'number': section, 'title': title}, template),
                                 'smpc-clinical.txt')

    def test_unavailable_excerpts_are_rejected(self):
        for value in (None, {}, {'exact_text': None}, {'exact_text': ''},
                      {'exact_text': '  \n '}):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.validate_evidence(value)

    def test_statements_without_usable_evidence_are_rejected(self):
        for evidence in (None, [], [None], [{}], [{'exact_text': None}],
                         [{'exact_text': '  '}]):
            with self.subTest(evidence=evidence), self.assertRaises(ValueError):
                validate_extraction({'warnings': [{'evidence': evidence}]},
                                    self.section, self.metadata)
        with self.assertRaises(ValueError):
            validate_extraction({'warnings': [{}]}, self.section, self.metadata)
        result = validate_extraction({'name': 'Product'}, self.section, self.metadata)
        self.assertEqual(result['name'], 'Product')

    def test_evidence_lists_reject_unavailable_items(self):
        with self.assertRaises(ValueError):
            validate_extraction({'warnings': [{'evidence': [
                None, {'exact_text': 'Exact source excerpt.'}]}]},
                self.section, self.metadata)

    def test_identity_evidence_remains_optional(self):
        result = validate_extraction({'name': 'Product',
            'identity_evidence': {'name': None}}, self.section, self.metadata)
        self.assertIsNone(result['identity_evidence']['name'])

    def test_aggregation_preserves_evidence_in_both_merge_orders(self):
        for reverse in (False, True):
            with self.subTest(reverse=reverse):
                quote = [{'exact_text': 'Exact source excerpt.'}]
                infos = [validate_extraction({
                    'name': 'Product', 'identity_evidence': {'name': quote},
                    'warnings': [{'evidence': quote,
                                  'populations': [{'name': 'Adults',
                                                   'evidence': quote}]}],
                }, self.section, self.metadata) for _ in range(2)]
                if reverse:
                    infos.reverse()
                product, partial, conflicts, warnings = aggregate(
                    [{'information': info} for info in infos], 'source')
                self.assertEqual(len(product['warnings']), 1)
                evidence = product['warnings'][0]['evidence']
                nested = product['warnings'][0]['populations'][0]['evidence']
                self.assertEqual(evidence, nested)
                self.assertEqual(evidence, product['identity_evidence']['name'])
                self.assertEqual(len(evidence), 1)

    def test_population_without_name_becomes_none(self):
        population = {'evidence': [{'exact_text': 'Exact source excerpt.'}]}
        self.assertIsNone(validate_value(population, ontology.Population,
                                        section=self.section, metadata=self.metadata))

    def test_unnamed_populations_do_not_fail_extraction(self):
        unnamed = {'evidence': [{'exact_text': 'Exact source excerpt.'}]}
        named = dict(unnamed, name='Adults')
        for populations, expected in (([unnamed], None),
                                      ([unnamed, named], ['Adults']),
                                      ([], [])):
            with self.subTest(populations=populations):
                result = validate_extraction({'warnings': [{
                    'evidence': [{'exact_text': 'Another sentence.'}],
                    'populations': populations,
                }]}, self.section, self.metadata)
                warning = result['warnings'][0]
                self.assertNotIn('summary', warning)
                actual = warning['populations']
                self.assertEqual(None if actual is None else
                                 [p['name'] for p in actual], expected)
                if actual:
                    self.assertTrue(actual[0]['evidence'][0]['is_exact'])

    def test_other_population_errors_are_still_rejected(self):
        valid = {'evidence': [{'exact_text': 'Exact source excerpt.'}]}
        for population in (dict(valid, name=''), dict(valid, name='  '),
                           dict(valid, name=None),
                           {'name': 'Adults'},
                           dict(valid, unexpected=True)):
            with self.subTest(population=population), self.assertRaises(ValueError):
                validate_value(population, ontology.Population,
                               section=self.section, metadata=self.metadata)


if __name__ == '__main__':
    unittest.main()

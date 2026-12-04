import unittest

import ontology
from extract_smpc import aggregate, response_schema, source_paragraphs, validate_extraction


class StatementExtractionTests(unittest.TestCase):
    def setUp(self):
        self.section = {
            'text': 'Warnings\nAdults may experience nausea. Adults may experience nausea.\n\nUse caution.',
            'heading_end': len('Warnings\n'), 'start': 0, 'title': 'Warnings',
            'section_id': 'smpc:1:4.4@0',
        }
        self.metadata = {'source_id': 'source', 'record_name': 'Product', 'language': 'en'}

    def test_response_schema_has_simple_clinical_values(self):
        schema = response_schema(ontology.Product)
        warning = schema['properties']['warnings']['items']
        self.assertEqual(warning['properties']['risk']['anyOf'][0]['type'], 'string')
        self.assertNotIn('paragraph', warning['properties'])
        self.assertNotIn('populations', warning['properties'])
        self.assertNotIn('identity_evidence', schema['properties'])

    def test_nested_values_match_first_occurrence_and_paragraph_relative_spans(self):
        result = validate_extraction({'warnings': [{
            'conditions': ['nausea'], 'risk': 'Adults may experience nausea.',
        }]}, self.section, self.metadata)
        warning = result['warnings'][0]
        para = warning['paragraph']
        self.assertIsInstance(para, dict)
        self.assertEqual(para['section_id'], 'smpc:1:4.4@0')
        self.assertEqual(para['exact_text'], 'Adults may experience nausea. Adults may experience nausea.')
        risk = warning['risk']
        self.assertEqual(risk['span_start'], 0)
        self.assertEqual(risk['span_end'], len(risk['text']))
        self.assertEqual(risk['text'], 'Adults may experience nausea.')
        self.assertNotIn('populations', warning)
        self.assertIn('Adults', risk['text'])
        self.assertEqual(warning['conditions'][0]['text'], 'nausea')

    def test_population_object_is_rejected_as_an_unexpected_field(self):
        with self.assertRaisesRegex(ValueError, 'unexpected fields'):
            validate_extraction({'warnings': [{
                'risk': 'Adults may experience nausea.',
                'populations': [{'name': 'Adults'}],
            }]}, self.section, self.metadata)

    def test_paragraph_boundaries_and_empty_entities(self):
        result = validate_extraction({'warnings': [{}, {
            'risk': 'Use caution.'
        }]}, self.section, self.metadata)
        self.assertEqual(len(result['warnings']), 1)
        self.assertEqual(result['warnings'][0]['paragraph']['exact_text'], 'Use caution.')

    def test_explicit_html_paragraphs_split_but_line_wraps_do_not(self):
        html_section = dict(self.section, text='Warnings\nFirst wrapped\nline.<p>Second paragraph.</p>')
        paragraphs = source_paragraphs(html_section, self.metadata)
        self.assertEqual([p.exact_text for p in paragraphs],
                         ['First wrapped\nline.', 'Second paragraph.'])

    def test_unmatched_values_are_rejected(self):
        with self.assertRaisesRegex(ValueError, 'does not occur'):
            validate_extraction({'warnings': [{'risk': 'not in source'}]},
                                self.section, self.metadata)

    def test_identity_stays_string_with_optional_paragraph(self):
        result = validate_extraction({'name': 'Product'}, self.section, self.metadata)
        self.assertEqual(result['name'], 'Product')
        self.assertNotIn('name', result['identity_evidence'])

    def test_duplicate_entities_merge(self):
        a = {'name': 'Product', 'warnings': [{'risk': 'Adults may experience nausea.'}]}
        b = {'name': 'Product', 'warnings': [{'risk': 'Adults may experience nausea.'}]}
        first = validate_extraction(a, self.section, self.metadata)
        second = validate_extraction(b, self.section, self.metadata)
        product, _, _, _ = aggregate([
            {'information': first}, {'information': second}
        ], 'source')
        self.assertEqual(len(product['warnings']), 1)


if __name__ == '__main__':
    unittest.main()

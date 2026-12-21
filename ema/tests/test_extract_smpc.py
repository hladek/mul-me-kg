from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from openai import OpenAI, __version__ as openai_version
from pydantic import ValidationError

if int(openai_version.split('.')[0]) >= 3:
    import httpx2 as httpx
else:
    import httpx

from extract_smpc import (
    PROMPTS,
    aggregate,
    materialize_extraction,
    process_document,
    source_paragraphs,
)
from ontodantic import (
    Section1Output,
    Section2Output,
    Section42Output,
    Section44Output,
    VeterinarySectionOutput,
)


class StatementExtractionTests(unittest.TestCase):
    def setUp(self):
        heading = 'Warnings\n'
        body = 'Adults may  experience nausea. Adults may  experience nausea.\n\nUse caution.'
        self.section = {
            'text': heading + body,
            'heading_end': len(heading), 'start': 0, 'title': 'Warnings',
            'section_id': 'smpc:1:4.4@0',
        }
        self.metadata = {'source_id': 'source', 'record_name': 'Product', 'language': 'en'}

    def test_exact_clinical_quotes_and_first_occurrence(self):
        quote = 'Adults may  experience nausea.'
        output = Section44Output.model_validate({'warnings': [{
            'text': quote, 'conditions': ['nausea'], 'risk': quote,
            'recommendation': None, 'monitoring': None,
        }]})
        result, unmatched = materialize_extraction(output, self.section, self.metadata)
        warning = result['warnings'][0]
        self.assertEqual(unmatched, [])
        self.assertEqual(warning['paragraph']['section_id'], 'smpc:1:4.4@0')
        self.assertEqual(warning['paragraph']['exact_text'], f'{quote} {quote}')
        for statement in [warning, warning['risk'], warning['conditions'][0]]:
            self.assertEqual(statement['paragraph']['exact_text'][
                statement['span_start']:statement['span_end']
            ], statement['text'])
        self.assertEqual(warning['span_start'], 0)
        self.assertEqual(warning['span_end'], len(quote))
        self.assertEqual(warning['conditions'][0]['span_start'], quote.index('nausea'))

    def test_nested_unmatched_quotes_are_saved_with_paths_and_null_spans(self):
        regimen = dict.fromkeys(('dose', 'frequency', 'route', 'duration', 'treatment_phase',
                                 'adjustment', 'administration_instructions'))
        regimen.update(text='Use caution.', dose='not in source',
                       indication={'text': 'Warnings', 'conditions': ['nausea']})
        output = Section42Output.model_validate({'dosage': [regimen, regimen]})
        result, unmatched = materialize_extraction(output, self.section, self.metadata)
        self.assertEqual(unmatched, ['dosage[0].dose', 'dosage[0].indication.text'])
        self.assertEqual(len(result['dosage']), 1)
        dose = result['dosage'][0]['dose']
        self.assertEqual(dose, {'text': 'not in source', 'paragraph': None,
                                'span_start': None, 'span_end': None})
        indication = result['dosage'][0]['indication']
        self.assertIsNone(indication['paragraph'])
        self.assertEqual(indication['conditions'][0]['text'], 'nausea')

    def test_explicit_html_paragraphs_split_but_line_wraps_do_not(self):
        html_section = dict(self.section, text='Warnings\nFirst wrapped\nline.<p>Second paragraph.</p>')
        paragraphs = source_paragraphs(html_section, self.metadata)
        self.assertEqual([p['exact_text'] for p in paragraphs],
                         ['First wrapped\nline.', 'Second paragraph.'])

    def test_identity_retains_matched_and_unmatched_verbatim_quotes(self):
        output = Section2Output(substances=['Adults may  experience', 'not in source'])
        result, unmatched = materialize_extraction(output, self.section, self.metadata)
        self.assertEqual(result['substances'], output.substances)
        self.assertEqual(unmatched, ['substances[1]'])
        evidence = result['identity_evidence']['substances']
        self.assertEqual(len(evidence), 1)
        self.assertIn(output.substances[0], evidence[0]['exact_text'])

    def test_aggregate_deduplicates_and_reports_identity_conflicts(self):
        output = Section44Output.model_validate({'warnings': [{
            'text': 'Use caution.', 'risk': None, 'recommendation': 'Use caution.', 'monitoring': None,
        }]})
        warnings, _ = materialize_extraction(output, self.section, self.metadata)
        first, _ = materialize_extraction(Section1Output(name='Product  A'), self.section, self.metadata)
        second, _ = materialize_extraction(Section1Output(name='Product A'), self.section, self.metadata)
        third, _ = materialize_extraction(Section1Output(name='Product B'), self.section, self.metadata)
        sections = [{'information': item} for item in (first, warnings, second, warnings)]
        product, _, conflicts, _ = aggregate(sections, 'source')
        self.assertEqual(product['name'], 'Product  A')
        self.assertEqual(len(product['warnings']), 1)
        self.assertEqual(conflicts, {})

        sections.append({'information': third})
        product, partial, conflicts, warnings = aggregate(sections, 'source')
        self.assertIsNone(product)
        self.assertIsNone(partial['name'])
        self.assertEqual(conflicts, {'name': ['Product  A', 'Product B']})
        self.assertIn('conflicting_identity:name', warnings)


class StructuredExtractionTests(unittest.TestCase):
    def setUp(self):
        workdir = TemporaryDirectory()
        self.addCleanup(workdir.cleanup)
        self.path = Path(workdir.name) / 'output.json'
        self.pending = self.path.with_suffix('.json.incomplete')
        self.metadata = {'source_id': 'source', 'record_name': 'Product', 'language': 'en'}
        self.prompts = {name: name for name in PROMPTS}
        self.requests = []

    def section(self, number, title, body):
        heading = f'{number} {title}\n'
        return {
            'text': heading + body, 'number': number, 'document_index': 1,
            'title': title, 'start': 0, 'heading_end': len(heading),
            'end': len(heading + body),
        }

    def process(self, sections, replies, template='human'):
        replies = iter(replies)

        def respond(request):
            self.requests.append(json.loads(request.content))
            reply = next(replies)
            if isinstance(reply, httpx.Response):
                return reply
            message = {'role': 'assistant', 'content': json.dumps(reply)}
            return httpx.Response(200, json={
                'id': 'response', 'object': 'chat.completion', 'created': 0, 'model': 'test-model',
                'choices': [{'index': 0, 'finish_reason': 'stop', 'message': message}],
            })

        with OpenAI(api_key='test', http_client=httpx.Client(transport=httpx.MockTransport(respond)),
                    max_retries=0) as client, redirect_stdout(StringIO()):
            return process_document(client, model='test-model', prompts=self.prompts,
                                    metadata=self.metadata, sections=sections, template=template,
                                    warnings=[], output_path=self.path)

    def test_human_requests_are_schema_constrained_and_skip_sections(self):
        sections = [
            self.section('1', 'Name', 'Product A'),
            self.section('4.4', 'Warnings', 'Use caution.'),
            self.section('4.5', 'Interactions', '<p></p>'),
            self.section('6.4', 'Storage', 'Store in the original container.'),
        ]
        self.process(sections, [
            {'name': 'Product A'},
            {'warnings': [{'text': 'Use caution.', 'conditions': [], 'applicability': [],
                           'risk': None, 'recommendation': 'Stay alert.', 'monitoring': None}]},
        ])
        self.assertEqual(len(self.requests), 2)
        request = self.requests[1]
        self.assertEqual(request['response_format']['type'], 'json_schema')
        response_format = request['response_format']['json_schema']
        self.assertTrue(response_format['strict'])
        schema = response_format['schema']
        self.assertEqual(schema['required'], ['warnings'])
        self.assertFalse(schema['additionalProperties'])
        warning = schema['$defs']['WarningQuote']
        self.assertFalse(warning['additionalProperties'])
        self.assertIn('text', warning['required'])
        self.assertIn('recommendation', warning['required'])
        user_data = json.loads(request['messages'][1]['content'])
        self.assertEqual(user_data['source_section'], 'Use caution.')

        state = json.loads(self.path.read_text())
        self.assertEqual([s['status'] for s in state['sections']],
                         ['extracted', 'extracted', 'heading_only', 'unsupported'])
        self.assertEqual(state['product']['name'], 'Product A')
        self.assertEqual(state['product']['identity_evidence']['name'][0]['exact_text'], 'Product A')
        self.assertEqual(state['product']['warnings'][0]['text'], 'Use caution.')
        self.assertEqual(state['sections'][1]['unmatched_quotes'], ['warnings[0].recommendation'])
        self.assertFalse(self.pending.exists())

    def test_veterinary_schema_and_guidance_follow_heading_meaning(self):
        reply = VeterinarySectionOutput(
            name=None, description=None, pharmaceutical_form=None,
            marketing_authorisation_holder=None, manufacturer=None,
            overdose=[{'text': 'Monitor the animal.', 'management': 'Monitor the animal.',
                       'manifestations': [], 'reported_cases': None}],
        ).model_dump()
        self.process([self.section('4.10', 'Overdose', 'Monitor the animal.')],
                     [reply], template='veterinary')
        request = self.requests[0]
        schema = request['response_format']['json_schema']['schema']
        self.assertIn('overdose', schema['properties'])
        self.assertIn('indications', schema['properties'])
        self.assertIn('smpc-clinical.txt', request['messages'][0]['content'])

    def test_validation_failure_keeps_successful_sections_for_resume(self):
        sections = [
            self.section('1', 'Name', 'Product A'),
            self.section('4.4', 'Warnings', 'Use caution.'),
        ]
        with self.assertRaises(RuntimeError) as error:
            self.process(sections, [{'name': 'Product A'}, {'warnings': [{
                'text': 'Use caution.', 'risk': None, 'recommendation': None, 'monitoring': None,
                'populations': ['unexpected'],
            }]}])
        self.assertIsInstance(error.exception.__cause__, ValidationError)
        self.assertEqual(len(json.loads(self.pending.read_text())['sections']), 1)
        self.assertFalse(self.path.exists())

        self.requests.clear()
        self.process(sections, [{'warnings': []}])
        self.assertEqual(len(self.requests), 1)
        self.assertEqual(json.loads(self.path.read_text())['product']['name'], 'Product A')

    def test_schema_rejection_does_not_fall_back_to_json_mode(self):
        with self.assertRaisesRegex(RuntimeError, 'Unsupported response format'):
            self.process([self.section('1', 'Name', 'Product A')], [
                httpx.Response(400, json={'error': {'message': 'Unsupported response format'}}),
            ])
        self.assertEqual(len(self.requests), 1)
        self.assertEqual(json.loads(self.pending.read_text())['sections'], [])


if __name__ == '__main__':
    unittest.main()

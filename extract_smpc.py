#!/usr/bin/env python3
"""Extract ontology-based information from SmPC sections without a graph DB."""
from __future__ import annotations

import argparse
import hashlib
from itertools import islice
import json
import os
from pathlib import Path
import re
import sys
from typing import Any
import unicodedata

from ontodantic import QuoteModel, SECTION_OUTPUT_MODELS, VeterinarySectionOutput
from parse_package_inserts import DATASET_ID, fold, parse_smpc, records_from

ROOT = Path(__file__).resolve().parent
PROMPTS = ('smpc-extract.txt', 'smpc-identity.txt', 'smpc-clinical.txt', 'smpc-other.txt')
IDENTITY = ('name', 'manufacturer', 'substances', 'description',
            'pharmaceutical_form', 'marketing_authorisation_holder')
COLLECTIONS = ('substances', 'indications', 'contraindications', 'interactions',
               'dosage', 'warnings', 'adverse_reactions', 'overdose',
               'pharmacodynamics', 'pharmacokinetics', 'preclinical_safety')
VERSION = 2


def digest(value: str) -> str:
    return hashlib.sha256(value.encode('utf-8')).hexdigest()


def encoded(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def section_body(section: dict) -> str:
    return section['text'][section['heading_end'] - section['start']:]


def source_paragraphs(section: dict, metadata: dict) -> list[dict]:
    pieces = re.split(r'(?i)</p\s*>|<p\b[^>]*>|\n\s*\n', section_body(section))
    return [{
        'source_id': metadata['source_id'],
        'document_title': metadata['record_name'],
        'section_title': section['title'],
        'section_id': section['section_id'],
        'exact_text': piece,
        'language': metadata['language'],
    } for piece in pieces if piece.strip()]


def locate(value: str, paragraphs: list[dict]) -> tuple[dict | None, int | None, int | None]:
    for paragraph in paragraphs:
        start = paragraph['exact_text'].find(value)
        if start >= 0:
            return paragraph, start, start + len(value)
    return None, None, None


def clean_string(value: str) -> str:
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFC', value)).strip()


def merge_duplicates(items: list) -> list:
    unique = {}
    for item in items:
        unique.setdefault(encoded(item), item)
    return list(unique.values())


def deduplicate(value: Any) -> Any:
    if isinstance(value, dict):
        return {key: deduplicate(item) for key, item in value.items()}
    if isinstance(value, list):
        return merge_duplicates([deduplicate(item) for item in value])
    return value


def materialize_extraction(output: QuoteModel, section: dict, metadata: dict) -> tuple[dict, list[str]]:
    """Attach provenance to validated quotes, keeping offsets relative to their paragraphs."""
    values = deduplicate(output.model_dump())
    paragraphs = source_paragraphs(section, metadata)
    unmatched = []

    def statement(quote: str, path: str) -> dict:
        if not quote.strip():
            raise ValueError(f'{path}: expected a nonempty quote')
        paragraph, start, end = locate(quote, paragraphs)
        if paragraph is None:
            unmatched.append(path)
        return {'text': quote, 'paragraph': paragraph, 'span_start': start, 'span_end': end}

    def clinical(value: Any, path: str) -> Any:
        if value is None:
            return None
        if isinstance(value, list):
            return [clinical(item, f'{path}[{i}]') for i, item in enumerate(value)]
        if isinstance(value, dict):
            result = statement(value['text'], f'{path}.text')
            result.update({key: clinical(item, f'{path}.{key}')
                           for key, item in value.items() if key != 'text'})
            return result
        return statement(value, path)

    information, identity_evidence = {}, {}
    for key, value in values.items():
        if key not in IDENTITY:
            information[key] = clinical(value, key)
            continue
        information[key] = value
        quotes = value if isinstance(value, list) else [value]
        matched = []
        for i, quote in enumerate(quotes):
            if quote is not None:
                path = f'{key}[{i}]' if isinstance(value, list) else key
                paragraph = statement(quote, path)['paragraph']
                if paragraph is not None and paragraph not in matched:
                    matched.append(paragraph)
        if matched:
            identity_evidence[key] = matched
    information['identity_evidence'] = identity_evidence
    return information, unmatched


def section_guidance(section: dict, template: str) -> str:
    title = fold(section['title'])
    if template == 'human':
        if section['number'] in {'1', '2', '3', '7'}:
            return 'smpc-identity.txt'
        if section['number'] in {f'4.{i}' for i in range(1, 10)} | {'5.1', '5.2', '5.3'}:
            return 'smpc-clinical.txt'
        return 'smpc-other.txt'
    # Veterinary templates use different numbering. Match meaning instead.
    if re.search(r'name of|nazov|composition|zlozenie|pharmaceutical form|liekova forma|'
                 r'authorisation holder|drzitel|manufacturer|vyrobca', title):
        return 'smpc-identity.txt'
    if re.search(r'indication|indikaci|posology|dosage|davkov|administration|podav|'
                 r'contraindication|kontraindik|warning|upozornen|precaution|opatren|'
                 r'interaction|interakci|pregnan|gravid|lactat|laktaci|fertil|'
                 r'driv|vozidl|undesirable|neziaduc|adverse|overdose|predav|'
                 r'pharmacolog|farmakolog|preclinical|predklin|toxicolog|toxikolog', title):
        return 'smpc-clinical.txt'
    return 'smpc-other.txt'


def section_output_model(section: dict, template: str) -> type[QuoteModel] | None:
    if template == 'veterinary':
        return VeterinarySectionOutput
    return SECTION_OUTPUT_MODELS.get(section['number'])


def extract_section(client: Any, model: str, prompts: dict, section: dict,
                    metadata: dict, template: str, guidance: str,
                    output_model: type[QuoteModel]) -> tuple[dict, list[str]]:
    system = prompts['smpc-extract.txt'] + '\n\n' + prompts[guidance]
    user = {'record_name': metadata['record_name'], 'language': metadata['language'],
            'source_id': metadata['source_id'], 'template': template,
            'section_id': section['section_id'], 'section_title': section['title'],
            'source_start': section['heading_end'], 'source_end': section['end'],
            'source_section': section_body(section)}
    response = client.chat.completions.parse(
        model=model, messages=[{'role': 'system', 'content': system},
                               {'role': 'user', 'content': encoded(user)}],
        response_format=output_model)
    if not response.choices:
        raise ValueError('Empty model response')
    choice = response.choices[0]
    if choice.message.refusal:
        raise ValueError(f'Model refused extraction: {choice.message.refusal}')
    if choice.finish_reason != 'stop':
        raise ValueError(f'Incomplete model response: {choice.finish_reason}')
    if choice.message.parsed is None:
        raise ValueError('No parsed model response')
    return materialize_extraction(choice.message.parsed, section, metadata)


def aggregate(sections: list[dict], source_id: str) -> tuple[dict | None, dict, dict, list]:
    merged = {key: [] for key in COLLECTIONS}
    merged['identity_evidence'] = {}
    candidates = {key: {} for key in IDENTITY if key != 'substances'}
    for section in sections:
        info = section['information']
        for key in COLLECTIONS:
            merged[key].extend(info.get(key, []))
        for key in candidates:
            if info.get(key) is not None:
                candidates[key].setdefault(clean_string(info[key]), info[key])
        for key, evidence in info.get('identity_evidence', {}).items():
            previous = merged['identity_evidence'].get(key)
            merged['identity_evidence'][key] = (previous or []) + (evidence or []) or None
    conflicts, warnings = {}, []
    for key, choices in candidates.items():
        values = list(choices.values())
        if len(values) > 1:
            conflicts[key] = values
            warnings.append(f'conflicting_identity:{key}')
        merged[key] = values[0] if len(values) == 1 else None
    merged = deduplicate(merged)
    merged['id'] = source_id
    if not merged['name']:
        warnings.append('no_unambiguous_product_name')
        return None, merged, conflicts, warnings
    return merged, {}, conflicts, warnings


def atomic_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + '.tmp')
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    temporary.replace(path)


def process_document(client: Any, *, model: str, prompts: dict, metadata: dict,
                     sections: list[dict], template: str, warnings: list,
                     output_path: Path, overwrite: bool = False) -> bool:
    """Checkpoint each validated section and atomically publish final JSON."""
    run = digest(encoded({'version': VERSION, 'metadata': metadata, 'model': model,
                          'prompts': prompts, 'implementation': {
                              name: digest((ROOT / name).read_text(encoding='utf-8'))
                              for name in ('extract_smpc.py', 'ontodantic.py', 'parse_package_inserts.py')}}))
    pending = output_path.with_suffix('.json.incomplete')
    if output_path.exists() and not pending.exists() and not overwrite:
        previous = json.loads(output_path.read_text(encoding='utf-8'))
        if previous.get('run_fingerprint') != run:
            raise ValueError(f'{output_path}: configuration changed; use --overwrite')
        print(f'Skipping completed document: {output_path}')
        return False
    state = {'schema_version': VERSION, 'status': 'incomplete', 'run_fingerprint': run,
             'metadata': metadata, 'model': model, 'template': template,
             'prompt_hashes': {k: digest(v) for k, v in prompts.items()},
             'parser_warnings': warnings, 'sections': []}
    if pending.exists() and not overwrite:
        state = json.loads(pending.read_text(encoding='utf-8'))
        if state.get('run_fingerprint') != run:
            raise ValueError(f'{pending}: configuration changed; use --overwrite')
    atomic_json(pending, state)
    if warnings:
        print(f"{metadata['source_id']}: {'; '.join(warnings)}", file=sys.stderr)
    done = {s['section_id']: s for s in state['sections']}
    for source in sections:
        section = dict(source)
        section['section_id'] = (
            f"smpc:{section['document_index']}:{section['number'] or 'introduction'}@{section['start']}")
        identifier = section['section_id']
        if identifier not in done:
            guidance = section_guidance(section, template)
            output_model = section_output_model(section, template)
            has_body = bool(re.sub(
                r'</?[A-Za-z][A-Za-z0-9]*(?:\s+[^<>\n]*)?\s*/?>|[\s#*_`]', '', section_body(section)))
            info, unmatched = {}, []
            if not has_body:
                status = 'heading_only'
            elif output_model is None:
                status = 'unsupported'
            else:
                try:
                    info, unmatched = extract_section(
                        client, model, prompts, section, metadata, template, guidance, output_model)
                except Exception as exc:
                    raise RuntimeError(f"{metadata['source_id']}, section {identifier}: {exc}") from exc
                status = 'extracted'
            section.update(information=info, status=status, guidance_prompt=guidance,
                           unmatched_quotes=unmatched)
            state['sections'].append(section)
            done[identifier] = section
            atomic_json(pending, state)
        print(f"{metadata['record_name']} | {identifier} | {section['title']}")
        print(json.dumps(done[identifier]['information'], ensure_ascii=False, indent=2), flush=True)
    product, partial, conflicts, normalization_warnings = aggregate(state['sections'], metadata['source_id'])
    state.update(status='complete', product=product, identity_conflicts=conflicts,
                 normalization_warnings=normalization_warnings)
    if partial:
        state['partial_product'] = partial
    atomic_json(output_path, state)
    pending.unlink()
    print(f'Saved {output_path}', flush=True)
    return True


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument('--input', type=Path, help='Raw bilingual JSONL or Arrow file.')
    source.add_argument('--data-dir', type=Path, help='Directory containing pil_spc_<split>.jsonl.')
    parser.add_argument('--dataset', default=DATASET_ID)
    parser.add_argument('--language', required=True, choices=('en', 'sk'))
    parser.add_argument('--split', default='train', choices=('train', 'test', 'validation', 'dev'))
    parser.add_argument('--model', help='Defaults to MODEL_NAME in the environment or .env.')
    parser.add_argument('--prompt-dir', type=Path, default=ROOT / 'prompts')
    parser.add_argument('--output-dir', type=Path, default=ROOT / 'output' / 'smpc')
    parser.add_argument('--limit', type=int, help='Maximum input records, including skipped records.')
    parser.add_argument('--overwrite', action='store_true')
    args = parser.parse_args()
    if args.limit is not None and args.limit < 1:
        parser.error('--limit must be positive')
    return args


def main() -> int:
    args = parse_args()
    from dotenv import load_dotenv
    from openai import OpenAI
    load_dotenv(ROOT / '.env')
    model = args.model or os.getenv('MODEL_NAME')
    token = os.getenv('AUTH_TOKEN') or os.getenv('OPENAI_API_KEY')
    base_url = os.getenv('BASE_URL') or os.getenv('OPENAI_BASE_URL')
    if not model or not token:
        raise ValueError('Set MODEL_NAME or --model, and AUTH_TOKEN or OPENAI_API_KEY.')
    prompts = {name: (args.prompt_dir / name).read_text(encoding='utf-8') for name in PROMPTS}
    if any(not text.strip() for text in prompts.values()):
        raise ValueError('Prompt files must not be empty')
    options = {'api_key': token}
    if base_url:
        options['base_url'] = base_url
    client = OpenAI(**options)
    if args.input or args.data_dir:
        path = args.input or args.data_dir / f'pil_spc_{args.split}.jsonl'
        records = records_from(path)
        input_source = str(path.resolve())
    else:
        from datasets import load_dataset
        records = load_dataset(args.dataset, split='validation' if args.split == 'dev' else args.split)
        input_source = args.dataset
    processed = skipped = failed = 0
    for index, record in enumerate(islice(records, args.limit)):
        text = record.get(args.language)
        name = str(record.get('name') or f'record-{index}')
        if not isinstance(text, str) or not text.strip():
            print(f'Skipping {name}: no raw {args.language} text', file=sys.stderr)
            skipped += 1
            continue
        parsed = parse_smpc(text, args.language)
        groups = {}
        for section in parsed['sections']:
            groups.setdefault(section['document_index'], []).append(section)
        groups = {i: spans for i, spans in groups.items() if any(s['number'] for s in spans)}
        if not groups:
            print(f'Skipping {name}: no recognizable SmPC sections', file=sys.stderr)
            skipped += 1
            continue
        source_hash = digest(text)
        record_id = str(record.get('document_id') or record.get('id') or name)
        record_key = digest(encoded([record_id, source_hash]))[:20]
        slug = re.sub(r'[^\w.-]+', '_', name, flags=re.UNICODE).strip('_.')[:80] or 'document'
        for document_index, sections in groups.items():
            source_id = f'{record_id}|{args.language}|{source_hash}|smpc:{document_index}'
            metadata = {'source_id': source_id, 'record_id': record_id, 'record_name': name,
                        'input_source': input_source, 'split': args.split,
                        'source_sha256': source_hash, 'language': args.language,
                        'document_index': document_index,
                        'start': sections[0]['start'], 'end': sections[-1]['end']}
            warnings = [w for w in parsed['warnings']
                        if not w.startswith('smpc:') or w.startswith(f'smpc:{document_index}:')]
            output_path = args.output_dir / args.language / args.split / f'{slug}-{record_key}-smpc-{document_index}.json'
            try:
                changed = process_document(client, model=model, prompts=prompts,
                                           metadata=metadata, sections=sections,
                                           template=parsed['template'], warnings=warnings,
                                           output_path=output_path, overwrite=args.overwrite)
                processed += int(changed)
                skipped += int(not changed)
            except Exception as exc:
                failed += 1
                print(f'Failed {source_id}: {exc}', file=sys.stderr)
    print(f'Completed: {processed} SmPCs saved, {skipped} skipped, {failed} failed.')
    return 1 if failed else 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print('Interrupted; completed sections remain checkpointed.', file=sys.stderr)
        raise SystemExit(130)
    except Exception as exc:
        print(f'Error: {exc}', file=sys.stderr)
        raise SystemExit(1)

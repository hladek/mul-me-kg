#!/usr/bin/env python3
"""Build an importable Label Studio pilot bundle for ontology-guided SmPC spans."""
from __future__ import annotations

import argparse
from dataclasses import fields, is_dataclass
import hashlib
import json
from pathlib import Path
import types
from typing import Any, Union, get_args, get_origin, get_type_hints
from xml.sax.saxutils import escape

import ontology
from parse_package_inserts import DATASET_ID, parse_smpc

ROOT = Path(__file__).resolve().parent
DEFAULT_OUTPUT = ROOT / "output" / "label-studio" / "smpc-pilot"

IDENTITY_FIELDS = {
    "1": ("name",),
    "2": ("substances",),
    "3": ("description", "pharmaceutical_form"),
    "7": ("manufacturer", "marketing_authorisation_holder"),
}
SECTION_TYPES = {
    "4.1": ("indications", ontology.Indication),
    "4.2": ("dosage", ontology.DoseRecommendation),
    "4.3": ("contraindications", ontology.Contraindication),
    "4.4": ("warnings", ontology.Warning),
    "4.5": ("interactions", ontology.Interaction),
    "4.6": ("warnings", ontology.Warning),
    "4.7": ("warnings", ontology.Warning),
    "4.8": ("adverse_reactions", ontology.AdverseReaction),
    "4.9": ("overdose", ontology.Overdose),
    "5.1": ("pharmacodynamics", ontology.Pharmacodynamics),
    "5.2": ("pharmacokinetics", ontology.Pharmacokinetics),
    "5.3": ("preclinical_safety", ontology.PreclinicalSafety),
}


def section_id(section: dict[str, Any]) -> str:
    return f"smpc:{section['document_index']}:{section['number'] or 'introduction'}@{section['start']}"


def digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def source_identifier(record_id: str, language: str, text: str, document_index: int) -> str:
    return f"{record_id}|{language}|{digest(text)}|smpc:{document_index}"


def unwrap_type(tp: Any) -> Any:
    origin = get_origin(tp)
    args = get_args(tp)
    if origin in (types.UnionType, Union):
        return next((arg for arg in args if arg is not type(None)), tp)
    return tp


def span_labels(entity_type: type, prefix: str | None = None,
                seen: frozenset[type] = frozenset()) -> list[str]:
    """Return labels for text-valued fields recursively nested under an entity."""
    if entity_type in seen:
        return []
    seen = seen | {entity_type}
    result: list[str] = []
    for field in fields(entity_type):
        if field.name in {"paragraph", "text", "span_start", "span_end", "identity_evidence", "id"}:
            continue
        field_type = unwrap_type(get_type_hints(entity_type)[field.name])
        origin = get_origin(field_type)
        args = get_args(field_type)
        item_type = args[0] if origin is list and args else field_type
        path = f"{prefix}.{field.name}" if prefix else f"{entity_type.__name__}.{field.name}"
        if item_type in (str, ontology.Statement):
            result.append(path)
        elif isinstance(item_type, type) and is_dataclass(item_type):
            result.extend(span_labels(item_type, path, seen))
    return result


def section_span_labels(section: dict[str, Any]) -> list[str]:
    """Return attribute-only span tags applicable to one section."""
    labels: list[str] = []
    number = section.get("number")
    labels.extend(
        f"Product.{field_name}"
        for field_name in IDENTITY_FIELDS.get(number, ())
    )
    statement_type = SECTION_TYPES.get(number)
    if statement_type:
        labels.extend(span_labels(statement_type[1]))
    return list(dict.fromkeys(labels))


def labeling_config() -> str:
    return f'''<View>
  <Header value="$section_label" />
  <Text name="section_text" value="$section_text" />
  <Header value="Mark exact evidence spans for the applicable attributes. Spans may overlap." />
  <Labels name="evidence_spans" toName="section_text" choice="multiple" value="$section_span_labels" />
</View>
'''


def create_tasks(records, *, split: str, language: str, limit: int) -> list[dict[str, Any]]:
    tasks: list[dict[str, Any]] = []
    for record_index in range(min(limit, len(records))):
        record = dict(records[record_index])
        record_id = str(record.get("document_id") or record.get("id") or record.get("name") or f"record-{record_index}")
        record_name = str(record.get("name") or f"record-{record_index}")
        languages = ("en", "sk") if language == "both" else (language,)
        for language_code in languages:
            raw_text = record.get(language_code)
            if not isinstance(raw_text, str) or not raw_text.strip():
                continue
            parsed = parse_smpc(raw_text, language_code)
            sections = parsed["sections"]
            document_indexes = sorted({section["document_index"] for section in sections})
            for document_index in document_indexes:
                document_sections = [section for section in sections
                                     if section["document_index"] == document_index]
                source_id = source_identifier(record_id, language_code, raw_text, document_index)
                for section in document_sections:
                    number = section.get("number")
                    section_title = str(section.get("title") or "")
                    section_label = f"Section {number or 'Introduction'}"
                    if section_title:
                        section_label += f" — {section_title}"
                    identifier = section_id(section)
                    task_key = f"{source_id}|{identifier}"
                    span_labels_for_section = section_span_labels(section)
                    if not span_labels_for_section:
                        continue
                    tasks.append({
                        "data": {
                            "section_text": section["text"],
                            "section_label": section_label,
                            "record_name": record_name,
                            "record_index": record_index,
                            "record_id": record_id,
                            "split": split,
                            "language": language_code,
                            "source_id": source_id,
                            "section_id": identifier,
                            "section_number": number,
                            "document_index": document_index,
                            "section_start": section["start"],
                            "section_end": section["end"],
                            "section_span_labels": [
                                {"value": label} for label in span_labels_for_section
                            ],
                            "parser_warnings": parsed.get("warnings", []),
                        },
                        "meta": {"task_key": task_key},
                    })
    for task_id, task in enumerate(tasks, start=1):
        task["id"] = task_id
    return tasks


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=("train", "validation", "test"), default="train")
    parser.add_argument("--language", choices=("en", "sk", "both"), default="both")
    parser.add_argument("--limit", type=int, default=10,
                        help="number of dataset records in the pilot (default: 10)")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("--limit must be at least 1")

    from datasets import load_dataset

    records = load_dataset(DATASET_ID, split=args.split)
    tasks = create_tasks(records, split=args.split, language=args.language, limit=args.limit)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    tasks_path = args.output_dir / "smpc-pilot.tasks.json"
    config_path = args.output_dir / "labeling-config.xml"
    tasks_path.write_text(json.dumps(tasks, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    config_path.write_text(labeling_config(), encoding="utf-8")
    print(f"Created {len(tasks)} section tasks from up to {min(args.limit, len(records))} records.")
    print(f"Tasks: {tasks_path}")
    print(f"Labeling config: {config_path}")
    print("In Label Studio, create a Text Classification + Span Labeling project, paste the generated config, then import the task JSON.")


if __name__ == "__main__":
    main()

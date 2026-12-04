# Multilingual Medical Knowledge Graphs

Research notes and tools for building multilingual knowledge graphs from
medicine information and evaluating cross-lingual question answering.

## Contents

- [Research motivation](#research-motivation)
- [Research plan](#research-plan)
- [How to contribute](#how-to-contribute)
- [Resources](#resources)
- [Tools and papers](#tools-and-papers)
- [Project workflows](#project-workflows)
  - [Parse package inserts into sections](#parse-package-inserts-into-sections)
  - [Extract information from SmPCs](#extract-information-from-smpcs)
  - [Create a Label Studio SmPC pilot](#create-a-label-studio-smpc-pilot)

## Research motivation

Retrieval-augmented generation (RAG) systems can use knowledge graphs to
improve performance and explainability. Structured knowledge about named
entities and their relationships can support more accurate retrieval, provide
transparent reasoning paths, and make these systems more useful. These
capabilities matter in high-stakes domains such as medicine and law, where
explainability and factual accuracy are essential.

Most existing knowledge graphs are closely tied to a single language,
predominantly English. Automatically constructing high-quality graphs for
multilingual settings remains challenging, especially for low-resource
languages, even as multilingual large language models improve.

Medical question-answering and retrieval systems for lower-resourced languages
often rely on English knowledge graphs or require costly language-specific
alternatives. This limits the quality and accessibility of knowledge-intensive
AI applications across languages.

Advancing multilingual GraphRAG therefore requires methods for constructing,
aligning, and representing multilingual and cross-lingual knowledge graphs.
Language-agnostic representations that preserve meaning while remaining
interpretable are a key research direction for robust and trustworthy systems.

## Research plan

### Phase 1: Generate knowledge in a multilingual setting

We could automatically create knowledge graphs for multiple languages and
compare them using the same ontology and a parallel corpus.

1. Finish the ontology and rule extraction framework.  
2. Set up manual annotation. Annotate several items in multiple languages.  
3. Evaluate the quality of automatically generated knowledge across scenarios.

Possible research questions:

- How does the quality of the generated knowledge correlate with the quality of the language model?  
- What are the differences among knowledge graphs in multiple languages?  
- Can knowledge graphs be transferred into different languages by machine translation?

### Phase 2: Use knowledge graphs across languages

Use the dataset and knowledge graphs to build and evaluate a cross-lingual or
multilingual question-answering system:

1. Propose GraphRAG for medical question answering.  
2. Create or adapt an evaluation dataset. Each question should have expected
   answers, relevant documents, and relevant knowledge.
3. Evaluate the QA system across multiple scenarios.

Possible research questions:

- Can you mix languages in single knowledge graphs? How?  
- Can you use multiple different language knowledge graphs with multilingual data?  
- How can you utilize a knowledge graph in a cross-lingual scenario?

## How to contribute

* Join the initiative.
* Provide feedback on the experiment plan and research questions.
* Help select an existing evaluation dataset or create a new one.
* Contribute to any stage of the experiment plan, experiments, or paper writing.

## Resources

### Data

* Parallel corpus of extracted text from English and Slovak EMA package inserts: https://huggingface.co/datasets/multilingual-medical-kg/pil-spc
* Can be extended to include additional EMA languages.

### Other datasets

| Dataset | Language / size | Annotations | Fit for your project |
|---|---|---|---|
| **[DrugSemantics](https://data.mendeley.com/datasets/fwc7jrc5jr/1)** | Spanish; **5 SmPCs**, 2,241 entity annotations | Ten entity types: chemical composition, disease, drug, excipient, food, medicament, pharmaceutical form, route, therapeutic action, and measurement unit. GATE XML format; CC BY-NC 3.0. | The closest match to annotating entities directly in SmPCs. Primarily an **entity recognition** resource. ([Mendeley Data][1]) |
| **[MANTRA GSC](https://pmc.ncbi.nlm.nih.gov/articles/PMC4986661/)** | English, German, French, Spanish, Dutch; includes **100 parallel EMA drug-label sentences per language** | Entity spans linked to biomedical concepts from a UMLS subset. Available in brat and XML formats. | Useful for multilingual entity linking. Contains EMA product-information excerpts; do not assume these are complete SmPCs. ([PMC][2]) |
| **[TAC 2017 / SPL-ADR-200](https://bionlp.nlm.nih.gov/tac2017adversereactions/)** | English; **200 US drug labels** | Adverse reactions, severity, drug class, negation, animals, contextual factors, relations, and MedDRA mappings. | Useful for adverse-effect extraction and contextual relations. These are **US prescribing labels**, rather than European SmPCs. ([nature.com][3]) |

[1]: https://data.mendeley.com/datasets/fwc7jrc5jr/1?utm_source=chatgpt.com "DrugSemantics Gold Standard"

[2]: https://pmc.ncbi.nlm.nih.gov/articles/PMC4986661/?utm_source=chatgpt.com "A multilingual gold-standard corpus for biomedical concept recognition: the Mantra GSC"

[3]: https://www.nature.com/articles/sdata20181?utm_source=chatgpt.com "A dataset of 200 structured product labels annotated for adverse drug reactions"


## Tools and papers

### Relevant tools

* https://labelstud.io/templates/relation_extraction - Annotation of relations
* https://github.com/pykeen/pykeen — Graph embeddings and datasets
* https://github.com/hkuds/minirag — GraphRAG system
* https://lightrag.github.io/ — GraphRAG system
* https://cogdb.io/ — Embedded Python graph database
* https://neo4j.com/ — Graph database
* https://networkx.org/documentation/stable/index.html — Graph analysis library
* https://gephi.org/ — Graph visualization for GraphML

### Relevant papers

#### RAG evaluation

- [PILs of Knowledge](https://dl.acm.org/doi/abs/10.1145/3726302.3730283) — Synthetic benchmark for evaluating QA systems on pharmaceutical Patient Information Leaflets using LLM-generated questions and answers.
- [OAGLLM](https://link.springer.com/chapter/10.1007/978-981-96-3752-2_16) — Retrieval-augmented LLM for answering questions about medication instructions from structured drug labels.
- [FDARxBench](https://arxiv.org/abs/2603.19539) — Expert-curated benchmark for evaluating AI on FDA drug labeling questions, covering factual retrieval, multi-step reasoning, and safe refusal.
- [Pharmaceutical Chatbot KG](https://link.springer.com/article/10.1007/s42044-026-00396-3) — A chatbot system combining generative AI with knowledge graphs for pharmaceutical information retrieval.
- [PharmaQA.IT](https://aclanthology.org/2026.eacl-industry.70/) — Expert-validated Italian QA dataset (861 entries) derived from national regulatory drug leaflets.
- [OnSIDES](https://www.medrxiv.org/content/10.1101/2024.03.22.24304724v1) — Machine-readable adverse drug event database extracted from FDA Structured Product Labels using PubMedBERT.

#### Knowledge graph construction

- [Personalized Knowledge Graphs for the Pharmaceutical Domain](https://link.springer.com/chapter/10.1007/978-3-030-30796-7_25) — Approaches to building individualized knowledge graphs in the pharmaceutical domain.
- [SIDEKICK](https://link.springer.com/chapter/10.1007/978-3-032-25159-6_14) — A semantically integrated resource for drug effects, indications, and contraindications.
- [MEDAKA](https://arxiv.org/abs/2509.26128) — An end-to-end pipeline that constructs biomedical knowledge graphs from unstructured drug leaflets using web scrapers and LLMs, capturing side effects, contraindications, and dosage guidelines.
- [ODAE](https://link.springer.com/article/10.1186/s12859-019-2729-1) — An ontology-based framework for systematic representation of drug adverse events, mapping side effects across varying patient demographics and medical conditions.
- [IEEE](https://ieeexplore.ieee.org/abstract/document/11216837?casa_token=PL5OItOBZAgAAAAA:Lm9AN76bhCDRbj0lmRcQwaIkYHNPfQdQ3xcLgqyF4E6YpbOD8EJ7Nq4l7BrSLbKN7Dm-ua9HpIYR) — Knowledge graph construction method.
- [PharmGraph-Auditor](https://arxiv.org/abs/2603.10891) — A hybrid knowledge-grounded framework for safe prescription verification, combining iterative schema refinement with chain-of-verification reasoning over a unified graph and relational knowledge base.


## Project workflows

### Parse package inserts into sections

`parse_package_inserts.py` splits the Slovak (`sk`) and English (`en`) texts into
standard numbered SmPC sections (including subsections such as `4.1`), packaging
label sections, and patient leaflet sections. It uses local rules, without an LLM
or API credentials. The text parser itself uses only the Python standard library;
loading Hugging Face or Arrow data additionally requires `datasets` from
`requirements.txt`.

Process a Hugging Face split (`train`, `test`, or `validation`):

```bash
.venv/bin/python parse_package_inserts.py \
  --split train \
  --output output/sections/pil_spc_train.sections.jsonl \
  --report output/sections/train-report.json
```

Or process a local bilingual JSONL file (one object with `name`, `sk`, and `en`
per line). Cached Hugging Face `.arrow` files are also accepted:

```bash
.venv/bin/python parse_package_inserts.py \
  --input prepare-data/pil_spc_train.jsonl \
  --output output/sections/pil_spc_train.sections.jsonl \
  --report output/sections/train-report.json
```

Add `--limit 10` for a small sample. The remote dataset names its development
split `validation`; the older local `prepare-data/split_data.py` names it `dev`.
Pass that local file explicitly with `--input`.

Each output record retains metadata such as `name`. Its `sk` and `en` values
become objects with `language`, `template` (`human` or `veterinary`), `sections`,
and `warnings`. Each section contains:

- `kind`: `smpc`, `labelling`, `pil`, `annex_ii`, `annex_iv`, or `unknown`.
- `document_index`: a one-based index within the kind, retaining repeated
  documents for different strengths or formulations. Indices are local to each
  language, and do not imply that the corresponding documents are aligned.
- `number` and `parent_number`: the source section number and its parent
  (`4.1` belongs to `4`); introductions and annex markers use `null`.
- `title`: the original heading, with surrounding Markdown formatting stripped.
- `start`, `heading_end`, `end`: character offsets into the original language
  string, with exclusive end offsets.
- `text`: the exact original slice, including its heading and source formatting.

The sections partition the source without dropping or duplicating characters:
`''.join(s['text'] for s in parsed['sections']) == original_text`.
Parent sections contain their own text only, followed by separate subsection
spans. Introduction and annex-marker spans retain unnumbered material. Unnumbered
subheadings, tables, pictures, and annex conditions remain inside their containing
span. Markdown and HTML/OCR headings are recognized, including headings joined
onto one line. Leaflet contents lists stay in the introduction rather than
becoming duplicate sections.

Missing standard headings and repeated section numbers produce review warnings.
These are structural checks, not an accuracy score: older leaflet templates,
missing OCR text, unusual headings, and extraction duplicates need review.
Unrecognized text is preserved in the containing span. Human inserts use the standard EMA heading
titles. Veterinary inserts are detected separately and also use layout and
capitalization rules to support their different section numbering, including
`4.10`, `4.11`, and longer leaflets. For veterinary inserts, missing-section
checks cover gaps in the observed main-section numbering; human inserts are
checked against the standard template. Neither mode infers or translates missing
content, or aligns sections across languages. Existing graph extraction inputs
are unchanged; this output has a different schema.

The parser can also be imported:

```python
from parse_package_inserts import parse_insert, parse_record

parsed = parse_insert(slovak_text, "sk")
leaflet_sections = [s for s in parsed["sections"]
                    if s["kind"] == "pil" and s["number"]]
bilingual = parse_record({"name": "example", "sk": slovak_text, "en": english_text})
```

Run regression checks with:

```bash
.venv/bin/python -m unittest discover -s tests -v
```

### Dataset inspection (2026-11-13)

The cached dataset contains 1,834 bilingual records: 1,467 train, 183 test, and
184 validation. The source columns are `name`, `sk`, and `en`; neither language
has empty texts. Median source lengths are 94,888 characters in Slovak and
93,233 in English. A single record can contain multiple SmPCs, labels, and
leaflets, and the corpus includes veterinary products as well as human medicines.

There are 91 repeated product-name values, of which 52 occur in more than one
split. Names therefore cannot serve as unique document identifiers. Name overlap
alone does not establish duplicate document content. The parser preserves record
order and repeated names in JSONL.

Parsed versions of all splits are generated locally in `output/sections/`,
with file names `pil_spc_<split>.sections.jsonl`. The same directory contains
`inspection.json` with corpus parsing statistics and warning examples, and
`source-inspection.json` with source lengths and name-overlap details. Generated
files are excluded from Git.

The full corpus run verified exact text reconstruction for all 3,668 language
texts. Twelve regression tests cover inline headings, HTML/OCR text, contents
lists, repeated documents, veterinary numbering, Unicode offsets, references,
and the JSONL command-line interface. Coverage warnings remain in the output
for malformed, incomplete, duplicated, or unrecognized headings; lossless text
preservation does not establish that every semantic section boundary is correct.

### Extract information from SmPCs

`extract_smpc.py` extracts the product identity and clinical statements defined
in `ontology.py` using the OpenAI SDK. It has no CogDB dependency and does not
import the graph builder. Install `openai`, `python-dotenv`, and `datasets`
(the last is needed only for Hugging Face or Arrow input).

Configure `OPENAI_API_KEY` and `MODEL_NAME` in the environment or `.env`.
`AUTH_TOKEN` and `BASE_URL` are also supported for compatibility with existing
configuration; they take precedence over `OPENAI_API_KEY` and
`OPENAI_BASE_URL`, respectively. `--model` overrides `MODEL_NAME`.

Process a small sample from a raw bilingual JSONL file:

```bash
.venv/bin/python extract_smpc.py \
  --input prepare-data/pil_spc_train.jsonl \
  --language sk --split train --limit 1
```

Or load a Hugging Face split:

```bash
.venv/bin/python extract_smpc.py \
  --language en --split validation --limit 1
```

`--data-dir prepare-data --split dev` selects the local
`pil_spc_dev.jsonl` file; remote `dev` selects `validation`.
Inputs contain raw `sk`/`en` text, not the previously generated section objects.
`--limit` counts input records, which may each contain multiple SmPCs.

The new `parse_package_inserts.parse_smpc(text, language)` entry point returns
only SmPC spans with offsets into the original language text. It reuses the
rule-based heading recognizer but skips leaflet and labelling section parsing.
Annex/leaflet/labelling markers terminate SmPC spans; an unmarked leaflet's
section 1 also acts as a boundary. Unknown leading text and other document kinds
are excluded. Inputs without recognizable numbered SmPC sections are skipped
with a warning. Missing or malformed source boundary markers may still require
manual review. Repeated SmPCs are processed separately, and veterinary headings
select extraction guidance by meaning rather than human section numbering.

Prompts live in `prompts/smpc-*.txt`; use `--prompt-dir` to choose another folder
containing the same four filenames. Each section with body text gets a separate
API request. The partial Product response schema is generated from `ontology.py`.
The shared prompt requests source-language clinical values as strings and lists
of strings. Python locates each value in the source paragraphs and records
paragraph-relative spans. Product identity fields remain strings.
Additional prompts guide identity, clinical, and other sections. Clinical
coverage includes overdose (4.9), pharmacodynamics (5.1), pharmacokinetics
(5.2), and preclinical safety (5.3), alongside the clinical particulars
described above. The ontology does not cover every SmPC fact: unsupported
information yields an empty result,
and the source section remains in the output. Heading-only sections make no API
call. Empty results do not establish that a clinical phenomenon is absent.

### Create a Label Studio SmPC pilot

Generate a Label Studio task bundle from the first 10 records of the training
split, in both English and Slovak:

```bash
.venv/bin/python label_studio_smpc.py
```

Choose a split, language, record limit, or output directory as needed:

```bash
.venv/bin/python label_studio_smpc.py \
  --split validation \
  --language sk \
  --limit 10 \
  --output-dir output/label-studio/smpc-pilot
```

The command writes `smpc-pilot.tasks.json` and `labeling-config.xml` into the
output directory. Create a project in Label Studio, use the generated XML as
the labeling interface, and import the task JSON. Each task contains one
original SmPC section as its own text item, its source and offset metadata, and
the attribute labels that apply to that section. Sections with no applicable
attribute labels are omitted. Each task offers only dotted attribute labels
for its section; top-level entity labels are excluded.
Mark exact evidence spans for the applicable attributes. Span offsets in Label
Studio are relative to `section_text`; add `section_start` for offsets into the
source document. Overlapping spans are allowed.

After every section, the pipeline validates response types and locates each
clinical value at its first exact occurrence in a source paragraph. Unmatched
values are rejected. Paragraphs split at blank lines or explicit HTML paragraph
tags; ordinary line wraps remain within one paragraph. Statement spans are
zero-based and end-exclusive relative to the paragraph. Source section metadata
is retained on each Paragraph. Identity values remain strings; matching source
paragraphs are attached as optional identity provenance when available.

Local normalization applies Unicode NFC and whitespace cleanup to extracted
clinical values while preserving exact paragraph text. It removes identical entries and
merges otherwise identical statements, including nested populations. After each document, it repeats normalization across sections.
It preserves case, synonyms, languages, doses, units, conditions, and differing
clinical statements; it performs no translation, synonym linking, or external
terminology lookup. Each section's normalized information is printed to stdout.

By default, files are written to `output/smpc/<language>/<split>/`. There is one
UTF-8 `.json` file per SmPC, with a name derived from the record name, record
identity/content hash, and SmPC index. Use `--output-dir` to change the root.
Each file contains:

- `metadata`: record identity, language, input source, source hash, SmPC index,
  and offsets into the original language text.
- `model`, `prompt_hashes`, and `run_fingerprint`: extraction configuration.
- `template`, `parser_warnings`, and `normalization_warnings`: review context.
- `sections`: original parser spans, status, selected guidance prompt, and
  normalized `information` objects with Paragraph-backed Statement values and
  source metadata. Product identity values remain strings.
- `product`: aggregated information matching the existing Product fields.
- `identity_conflicts`: differing values for scalar identity fields. Conflicting
  optional fields are left null in the aggregate; all values and evidence remain
  available in section results.

If no unambiguous, source-supported product name is available, `product` is
null and `partial_product` retains the aggregated information. The record name
is never silently substituted for a missing extracted product name.

Successful sections are saved atomically to `.json.incomplete` checkpoints.
Rerunning resumes matching checkpoints and prints their section results again.
Completed documents are skipped. Changed inputs produce distinct identities;
changed prompts, model, implementation, or input-source metadata require
`--overwrite` for an existing output/checkpoint. Overwrite starts that document
again. Failures retain checkpoints, report document/section context, and produce
a nonzero exit status after remaining documents are attempted. No graph database
is created or updated.

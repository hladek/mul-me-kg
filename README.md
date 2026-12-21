# Multilingual Knowledge Graphs

Research notes and tools for building multilingual knowledge graphs from
medicine information and evaluating cross-lingual question answering.

## Contents

- [Research motivation](#research-motivation)
- [Research plan](#research-plan)
- [How to contribute](#how-to-contribute)
- [Resources](#resources)
- [Tools and papers](#tools-and-papers)
- [EMA dataset workflow](#ema-dataset-workflow)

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

Question-answering and retrieval systems for lower-resourced languages
often rely on English knowledge graphs or require costly language-specific
alternatives. This limits the quality and accessibility of knowledge-intensive
AI applications across languages.

Advancing multilingual GraphRAG therefore requires methods for constructing,
aligning, and representing multilingual and cross-lingual knowledge graphs.
Language-agnostic representations that preserve meaning while remaining
interpretable are a key research direction for robust and trustworthy systems.

## Research plan

### Phase 1: Generate knowledge in a cross and multilingual setting

We could automatically create knowledge graphs for multiple languages and
compare them using the same ontology and a parallel corpus.

1. Automatically translate established mono-lingual knowledge graph benchmark. We can prepare multiple data sets. 
2. Manually verify the translation. We will obtain aligned corpus in multiple languages and reference results. We will know the quality of the translation. We will have "silver" and "golden" examples.
3. Evaluate quality of knowledge graph generation for several language models for each language in monolingual scenarion. Compare it with the general performance of the language model for the given language.
4. Evaluate KG generation in cross-lingual scenario. If we don't have any or only small data for the given language, how good is the KG generation ?

Possible research questions:

- To what extent do multilingual language models construct semantically equivalent knowledge graphs from parallel documents?
- How does the quality of the generated knowledge correlate with the quality of the language model?  
- What are the differences among knowledge graphs in multiple languages?  
- Can knowledge graphs be transferred into different languages by machine translation?

### Phase 2: Use knowledge graphs across languages

Use the dataset and knowledge graphs to build and evaluate a cross-lingual or
multilingual question-answering system:

1. Propose GraphRAG 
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

## Datasets

- **Re-DocRED-SK.** Slovak machine translation of Re-DocRED with approximately 1,000 examples annotated for entities and relations. It supports evaluation of document-level relation extraction in Slovak. [Tan et al. (2022), *Revisiting DocRED – Addressing the False Negative Problem in Relation Extraction*](https://aclanthology.org/2022.emnlp-main.580/).
- **OSKGC-SK.** Slovak machine translation of OSKGC with approximately 2,030 examples. The benchmark pairs text with subject–predicate–object triples and uses a predefined ontology schema to evaluate triple extraction. [Wang and Iwaihara (2025), *OSKGC: A Benchmark for Ontology Schema-based Knowledge Graph Construction from Text*](https://ceur-ws.org/Vol-4041/paper1.pdf).
- **Text2KGBench.** English benchmark for triple extraction and adherence to a supplied ontology. It pairs sentences with reference triples across two collections. Wikidata-TekGen has 13,474 sentences and 10 ontologies, and DBpedia-WebNLG has 4,860 sentences and 19 ontologies. [Text2KGBench on GitHub](https://github.com/cenguix/Text2KGBench).
- **DWIE.** Benchmark for extracting entities and relations across sentences in a document. It contains 802 English-language Deutsche Welle news articles with annotations for named entities, coreference clusters, relations, and Wikipedia links. [DWIE on Hugging Face](https://huggingface.co/datasets/DFKI-SLT/DWIE).
- **EMA package inserts (PIL/SPC).** Parallel corpus of text extracted from English and Slovak EMA package inserts. The corpus can be extended to additional EMA languages. [Dataset on Hugging Face](https://huggingface.co/datasets/multilingual-medical-kg/pil-spc).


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

## EMA dataset workflow

See the [EMA dataset workflow](ema/README.md) for parsing bilingual package
inserts, extracting SmPC statements, and preparing Label Studio tasks.

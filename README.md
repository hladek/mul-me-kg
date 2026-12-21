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
| **[Text2KGBench](https://github.com/cenguix/Text2KGBench)** | English. Wikidata-TekGen has 13,474 sentences and DBpedia-WebNLG has 4,860. | Sentences paired with reference knowledge graph triples across 10 Wikidata-TekGen and 19 DBpedia-WebNLG ontologies. | General-domain benchmark for evaluating triple extraction and adherence to a supplied ontology. |
| **[DWIE](https://huggingface.co/datasets/DFKI-SLT/DWIE)** | English, 802 Deutsche Welle news articles | Named entities, coreference clusters, relations between entities, and Wikipedia links. | General-domain benchmark for extracting entities and relations across sentences in a document. |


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

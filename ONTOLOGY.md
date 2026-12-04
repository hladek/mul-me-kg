# SmPC ontology and section coverage

This document describes the entities represented by `ontology.py` and where
they may be extracted from a Summary of Product Characteristics (SmPC). The
ontology covers product identity and selected clinical and preclinical facts;
it does not model every fact in an SmPC. Source text remains available for
sections and facts outside this coverage.

Extraction uses the source language and requires explicit source support.
Every clinical value is a `Statement` linked to a source `Paragraph`, with
text and a zero-based, end-exclusive span relative to that paragraph. Preserve source wording, qualifiers, units, and
uncertainty. Do not infer a fact from medical
background knowledge or move it into a field merely because no better field
exists. Empty collections mean that no items were extracted, not that none
exist in the source.

## Annotation map

The diagram summarizes concepts that can be marked in source text. Clinical
record names (such as `Warning`) identify the kind of record; Label Studio
captures spans for their attributes (such as `Warning.risk`). Product identity
attributes are also annotatable. `Statement` and `Paragraph` provide shared
text and evidence provenance rather than separate clinical labels.

```mermaid
flowchart LR
  Source[Source paragraph] --> Evidence[Statement span and exact text]
  Evidence --> Product[Product identity]
  Product --> Identity[name, substances, description, pharmaceutical form,<br/>manufacturer, marketing authorisation holder]
  Evidence --> Indication[Indication]
  Indication --> IndAttrs[conditions, applicability]
  Evidence --> Dose[Dose recommendation]
  Dose --> DoseAttrs[dose, frequency, route, duration, phase,<br/>adjustment, administration instructions, indication]
  Evidence --> Contra[Contraindication]
  Contra --> ContraAttrs[conditions, applicability]
  Evidence --> Warning[Warning]
  Warning --> WarnAttrs[conditions, applicability,<br/>risk, recommendation, monitoring]
  Evidence --> Interaction[Interaction]
  Interaction --> InterAttrs[interacts with, effect, consequence,<br/>direction, recommendation]
  Evidence --> Reaction[Adverse reaction]
  Reaction --> ReactAttrs[event, frequency, severity]
  Evidence --> Overdose[Overdose]
  Overdose --> OverAttrs[manifestations, reported cases, management]
  Evidence --> PD[Pharmacodynamics]
  PD --> PDAttrs[group, mechanism, effects, clinical efficacy and safety]
  Evidence --> PK[Pharmacokinetics]
  PK --> PKAttrs[absorption, distribution, metabolism, elimination,<br/>other properties]
  Evidence --> Preclinical[Preclinical safety]
  Preclinical --> PreAttrs[findings, safety pharmacology, toxicology,<br/>genotoxicity, carcinogenicity, reproductive and developmental toxicity]
```

In the Label Studio pilot, tasks are organized by source section and expose
only applicable attribute labels; top-level clinical record labels are not
used. Identity fields are offered in sections 1, 2, 3, and 7. Clinical
attributes are offered in sections 4.1–4.9 and 5.1–5.3. Annotate exact spans
in the source language; spans may overlap when one passage supports multiple
attributes. `Product.id` is an ingestion identifier, and `identity_evidence`
stores provenance, so neither is a text annotation target.

## Entities

- **Product** is the medicinal product and its extracted identity and clinical
  records. Its identity fields are `name`, `substances`, `description`,
  `pharmaceutical_form`, `manufacturer`, and
  `marketing_authorisation_holder`. Manufacturer and authorisation holder are
  distinct roles; do not assume they are the same organization.
- **Indication** describes a disease or condition for which the product is
  indicated. It can include applicability qualifiers and patient-group details
  in its source-backed statement values.
- **DoseRecommendation** describes one regimen or administration instruction.
  It can include an associated **Indication** and dose, frequency, route,
  duration, treatment phase, adjustment, or administration instructions.
  Patient-group qualifiers remain in the relevant source-backed values.
- **Contraindication** records a condition or circumstance that prohibits use,
  with applicability and patient-group details in the source-backed values.
  Warnings and precautions are not contraindications unless the source
  explicitly makes them prohibitions.
- **Warning** records a precaution, risk, or monitoring requirement. It may
  include conditions, applicability, patient-group details in source-backed
  values, risk, recommendation, and monitoring details.
- **Interaction** records interacting medicines, substances, classes, or
  other named agents, along with a stated effect, clinical consequence,
  direction, or recommendation.
- **AdverseReaction** records a named event, its stated frequency or severity,
  including patient-group qualifiers in the source-backed values when given.
- **Overdose** records manifestations, reported cases, and management stated
  for overdose.
- **Pharmacodynamics** records a pharmacotherapeutic group, mechanism of
  action, pharmacodynamic effects, and clinical efficacy or safety findings.
- **Pharmacokinetics** records absorption, distribution, metabolism,
  elimination, and other pharmacokinetic properties, including findings for
  named patient groups in the source-backed values.
- **PreclinicalSafety** records preclinical findings, including safety
  pharmacology, toxicology, genotoxicity, carcinogenicity, and reproductive or
  developmental toxicity.
- **Paragraph** stores an exact paragraph and source section metadata.
  Paragraphs are split at blank lines or explicit HTML paragraph tags; ordinary
  line wrapping does not create a boundary.

Clinical entities inherit `Statement`. Patient groups are not separate ontology
records or fields; retain them in the text of the relevant source-backed
statement. The ontology has no general-purpose summary field: capture facts in
their specific attributes and retain their source paragraph.

## SmPC sections and entities

The table gives the entities that may be extracted from each standard human
SmPC section. “No modeled entity” means the source section is retained, but its
content has no corresponding field in the current ontology. Entities should be
added only when the section explicitly states the relevant fact.

| Section | Subject | Entities and attributes that may be present |
| --- | --- | --- |
| 1 | Name of the medicinal product | `Product.name`; the stated strength or pharmaceutical form may be part of the name. |
| 2 | Qualitative and quantitative composition | `Product.substances` for active substances. Excipients belong to section 6.1 and are not included here. |
| 3 | Pharmaceutical form | `Product.pharmaceutical_form` and `Product.description`, such as source-described appearance. |
| 4 | Clinical particulars | This is a parent section. Extract from its numbered subsections below; do not create an entity from the heading alone. |
| 4.1 | Therapeutic indications | `Indication`, including conditions and applicability; retain patient-group qualifiers in source-backed values. |
| 4.2 | Posology and method of administration | `DoseRecommendation`, including dose, frequency, route, duration, phase, adjustments, administration instructions, and any explicitly associated `Indication`; retain patient-group qualifiers in source-backed values. |
| 4.3 | Contraindications | `Contraindication`, including prohibited conditions and applicability; retain patient-group qualifiers in source-backed values. |
| 4.4 | Special warnings and precautions for use | `Warning`, including conditions, applicability, risks, recommendations, monitoring, and patient-group qualifiers in source-backed values. Use `Contraindication` only for explicit prohibitions. |
| 4.5 | Interaction with other medicinal products and other forms of interaction | `Interaction`, including named interacting substances or classes, direction, effects, clinical consequences, and management recommendations. |
| 4.6 | Fertility, pregnancy and lactation | `Warning` for explicit precautions or risks, retaining details such as pregnancy or breastfeeding in source-backed values. |
| 4.7 | Effects on ability to drive and use machines | `Warning` for explicit effects, risks, or precautions. |
| 4.8 | Undesirable effects | `AdverseReaction` records with event names and stated frequency or severity. Retain patient-group qualifiers in source-backed values and preserve uncertain causal associations as stated. |
| 4.9 | Overdose | `Overdose`, including reported manifestations, cases, and management. |
| 5 | Pharmacological properties | This is a parent section. Extract from its numbered subsections below; do not create an entity from the heading alone. |
| 5.1 | Pharmacodynamic properties | `Pharmacodynamics`, including pharmacotherapeutic group, mechanism, effects, and clinical efficacy or safety findings. |
| 5.2 | Pharmacokinetic properties | `Pharmacokinetics`, including absorption, distribution, metabolism, elimination, and other properties; retain findings for named patient groups in source-backed values. |
| 5.3 | Preclinical safety data | `PreclinicalSafety`, including safety pharmacology, toxicology, genotoxicity, carcinogenicity, and reproductive or developmental toxicity findings. |
| 6 | Pharmaceutical particulars | No modeled entity. The ontology does not currently represent pharmaceutical particulars as a whole. |
| 6.1 | List of excipients | No modeled entity. Excipients are not added to `Product.substances`, which is reserved for active substances. |
| 6.2 | Incompatibilities | No modeled entity. |
| 6.3 | Shelf life | No modeled entity. |
| 6.4 | Special precautions for storage | No modeled entity. |
| 6.5 | Nature and contents of container | No modeled entity. |
| 6.6 | Special precautions for disposal and other handling | No modeled entity. Do not force handling instructions into dosage without a supported, relevant administration instruction. |
| 7 | Marketing authorisation holder | `Product.marketing_authorisation_holder`. `Product.manufacturer` may also be populated only when the source explicitly identifies a manufacturer. |
| 8 | Marketing authorisation number(s) | No modeled entity. `Product.id` is an ingestion identifier, not an authorisation number. |
| 9 | Date of first authorisation or renewal | No modeled entity. |
| 10 | Date of revision of the text | No modeled entity. |
| 11 | Dosimetry | No modeled entity in the current ontology. |
| 12 | Instructions for preparation of radiopharmaceuticals | No modeled entity in the current ontology. |

The section parser also recognizes product labelling and patient leaflet
sections, but those are not SmPC sections and are outside this ontology's
section mapping.

## Numbering and source variations

Section numbers above describe the standard human-medicine structure. Veterinary
documents and source files may use different numbers or headings. For those
documents, extraction selects guidance by heading meaning and should map a fact
to the same entity only when its meaning matches. Retain the source's actual
section title and identifier in `Paragraph`; do not rewrite source numbering.

Sections 4.6 and 4.7 are represented as `Warning` when they state a precaution,
risk, or effect. A fact can be extracted from another section only when it
clearly belongs to a supported category; section placement alone does not
justify assigning an unrelated entity.

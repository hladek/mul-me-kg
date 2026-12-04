 
# Finish the Statement ontology refactor

## Summary

Complete the migration from clinical strings and separate evidence records to source-linked Statement values backed by real Paragraph objects. Keep Product identity values as strings.

## Implementation Changes

- Convert clinical scalar, optional, and list-valued string attributes to Statement, Statement | None, and list[Statement]. Keep Statement.text and Paragraph.exact_text as strings. Retain patient-group qualifiers in source-backed statement values rather than separate Population records or fields.
- Split source sections into real paragraphs at blank lines or explicit HTML paragraph tags. Preserve paragraph text and associate each paragraph with its source section. Do not treat ordinary line wraps as paragraph breaks; when no boundary appears, use the section body as one paragraph.
- Keep model responses simple: clinical leaf values are strings and lists of strings. Python locates each value’s first exact occurrence in the source section and builds its paragraph, text, and zero-based, end-exclusive span relative to that paragraph. Reject unmatched values.
- For each entity with populated attributes, set its inherited Statement to the paragraph of its first populated attribute in ontology field order, with text and span covering that paragraph. Omit entities with no populated attributes.
- Replace remaining Evidence references, including Product.identity_evidence, with Paragraph. Update extraction schema and materialization, duplicate handling, Label Studio label discovery, prompts, tests, README, and ONTOLOGY.md.

## Test Plan

- Check response schemas and the nested Statement and Paragraph objects produced by extraction.
- Cover paragraph boundaries and section metadata, exact and repeated matches, paragraph-relative spans, nested and list-valued attributes, omitted empty entities, unmatched-value rejection, and duplicate merging.
- Run the existing test suite and search for remaining Evidence references or clinical string attributes that should now be Statement values.

## Assumptions

- Statement spans are relative to their paragraph.
- Repeated values keep the first exact occurrence in the source section.
- Identity evidence remains optional; when present, it points to matching source paragraphs.


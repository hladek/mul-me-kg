"""Pydantic output models for quote-backed SmPC extraction.

Each response model describes the information to extract from one source
section as verbatim quotes. The ingestion pipeline assigns paragraph metadata
and offsets.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, create_model


def _quote(description: str) -> Field:
    return Field(description=f"Verbatim source-language quote. {description}")


class QuoteModel(BaseModel):
    """Base for models in SmPC sections 1, 2, 3, 4.1–4.9, 5.1–5.3, and 7."""

    model_config = ConfigDict(extra="forbid")


class IndicationQuote(QuoteModel):
    """Can occur in sections 4.1 and 4.2 (when linked to a dose)."""

    text: str = _quote("Quote describing this therapeutic indication.")
    conditions: list[str] = Field(min_length=1, description="Quoted diseases or conditions.")
    applicability: list[str] = Field(
        default_factory=list,
        description="Quoted treatment, diagnostic, or patient-group qualifiers.",
    )


class ContraindicationQuote(QuoteModel):
    """Can occur in section 4.3."""

    text: str = _quote("Quote describing this contraindication.")
    conditions: list[str] = Field(
        min_length=1, description="Quoted prohibited conditions or circumstances."
    )
    applicability: list[str] = Field(
        default_factory=list, description="Quoted qualifiers limiting when it applies."
    )


class DoseRecommendationQuote(QuoteModel):
    """Can occur in section 4.2."""

    text: str = _quote("Quote describing one regimen or administration instruction.")
    dose: str | None = _quote("Stated dose, units, range, or calculation basis.")
    frequency: str | None = _quote("Stated administration frequency or timing.")
    route: str | None = _quote("Stated route or method of administration.")
    duration: str | None = _quote("Stated treatment length or stopping criteria.")
    treatment_phase: str | None = _quote("Stated phase, such as initiation or maintenance.")
    indication: IndicationQuote | None = Field(
        default=None, description="Associated indication, only when explicitly linked."
    )
    adjustment: str | None = _quote("Stated dose adjustment, titration, or missed-dose instruction.")
    administration_instructions: str | None = _quote(
        "Stated preparation, administration technique, or food timing instruction."
    )


class AdverseReactionQuote(QuoteModel):
    """Can occur in section 4.8."""

    text: str = _quote("Quote describing this undesirable effect.")
    event: str = _quote("Source name of the reaction or event.")
    frequency: str | None = _quote("Stated frequency category or numerical estimate.")
    severity: str | None = _quote("Explicitly stated intensity or grade.")


class WarningQuote(QuoteModel):
    """Can occur in sections 4.4, 4.6, and 4.7."""

    text: str = _quote("Quote describing this warning or precaution.")
    conditions: list[str] = Field(default_factory=list, description="Quoted triggering conditions.")
    applicability: list[str] = Field(default_factory=list, description="Quoted applicability qualifiers.")
    risk: str | None = _quote("Potential harm or complication explicitly described.")
    recommendation: str | None = _quote("Stated action, avoidance, or precaution.")
    monitoring: str | None = _quote("Stated clinical or laboratory monitoring.")


class InteractionQuote(QuoteModel):
    """Can occur in section 4.5."""

    text: str = _quote("Quote describing this interaction.")
    interacts_with: list[str] = Field(
        default_factory=list, description="Quoted interacting medicines or substances."
    )
    effect: str | None = _quote("Stated pharmacokinetic or pharmacodynamic effect.")
    clinical_consequence: str | None = _quote("Explicitly stated clinical outcome or risk.")
    recommendation: str | None = _quote("Stated interaction management instruction.")
    direction: str | None = _quote("Stated direction of change and affected parameter.")


class OverdoseQuote(QuoteModel):
    """Can occur in section 4.9."""

    text: str = _quote("Quote describing overdose information.")
    manifestations: list[str] = Field(default_factory=list, description="Quoted overdose findings.")
    management: str | None = _quote("Stated overdose treatment or monitoring.")
    reported_cases: str | None = _quote("Stated information about reported overdose cases.")


class PharmacodynamicsQuote(QuoteModel):
    """Can occur in section 5.1."""

    text: str = _quote("Quote describing pharmacodynamic information.")
    pharmacotherapeutic_group: str | None = _quote("Stated therapeutic subgroup or classification.")
    mechanism_of_action: str | None = _quote("Explicitly described target or mechanism.")
    pharmacodynamic_effects: list[str] = Field(
        default_factory=list, description="Quoted pharmacodynamic actions or effects."
    )
    clinical_efficacy_and_safety: str | None = _quote("Stated clinical efficacy or safety findings.")


class PharmacokineticsQuote(QuoteModel):
    """Can occur in section 5.2."""

    text: str = _quote("Quote describing pharmacokinetic information.")
    absorption: str | None = _quote("Stated uptake, bioavailability, or absorption factors.")
    distribution: str | None = _quote("Stated distribution, volume, or protein binding.")
    metabolism: str | None = _quote("Stated metabolic pathways or metabolites.")
    elimination: str | None = _quote("Stated excretion, elimination, or half-life.")
    pharmacokinetic_properties: list[str] = Field(
        default_factory=list, description="Other quoted pharmacokinetic properties."
    )


class PreclinicalSafetyQuote(QuoteModel):
    """Can occur in section 5.3."""

    text: str = _quote("Quote describing preclinical safety information.")
    findings: list[str] = Field(default_factory=list, description="Quoted preclinical findings.")
    safety_pharmacology: str | None = _quote("Stated safety pharmacology findings.")
    toxicology: str | None = _quote("Stated toxicology findings.")
    genotoxicity: str | None = _quote("Stated findings on genotoxic potential.")
    carcinogenicity: str | None = _quote("Stated findings on carcinogenic potential.")
    reproductive_and_developmental_toxicity: str | None = _quote(
        "Stated reproductive or developmental toxicity findings."
    )


class Section1Output(QuoteModel):
    """Output model for section 1."""

    name: str | None = _quote("Medicinal product name, retaining stated strength and form.")


class Section2Output(QuoteModel):
    """Output model for section 2."""

    substances: list[str] = Field(
        default_factory=list, description="Verbatim source-language quotes naming active substances."
    )


class Section3Output(QuoteModel):
    """Output model for section 3."""

    description: str | None = _quote("Stated product description or appearance.")
    pharmaceutical_form: str | None = _quote("Explicitly stated pharmaceutical form.")


class Section41Output(QuoteModel):
    """Output model for section 4.1."""

    indications: list[IndicationQuote] = Field(default_factory=list)


class Section42Output(QuoteModel):
    """Output model for section 4.2."""

    dosage: list[DoseRecommendationQuote] = Field(default_factory=list)


class Section43Output(QuoteModel):
    """Output model for section 4.3."""

    contraindications: list[ContraindicationQuote] = Field(default_factory=list)


class Section44Output(QuoteModel):
    """Output model for section 4.4."""

    warnings: list[WarningQuote] = Field(default_factory=list)


class Section45Output(QuoteModel):
    """Output model for section 4.5."""

    interactions: list[InteractionQuote] = Field(default_factory=list)


class Section46Output(QuoteModel):
    """Output model for section 4.6."""

    warnings: list[WarningQuote] = Field(
        default_factory=list,
        description="Quoted fertility, pregnancy, or lactation precautions represented as warnings.",
    )


class Section47Output(QuoteModel):
    """Output model for section 4.7."""

    warnings: list[WarningQuote] = Field(
        default_factory=list,
        description="Quoted driving or machine-use precautions represented as warnings.",
    )


class Section48Output(QuoteModel):
    """Output model for section 4.8."""

    adverse_reactions: list[AdverseReactionQuote] = Field(default_factory=list)


class Section49Output(QuoteModel):
    """Output model for section 4.9."""

    overdose: list[OverdoseQuote] = Field(default_factory=list)


class Section51Output(QuoteModel):
    """Output model for section 5.1."""

    pharmacodynamics: list[PharmacodynamicsQuote] = Field(default_factory=list)


class Section52Output(QuoteModel):
    """Output model for section 5.2."""

    pharmacokinetics: list[PharmacokineticsQuote] = Field(default_factory=list)


class Section53Output(QuoteModel):
    """Output model for section 5.3."""

    preclinical_safety: list[PreclinicalSafetyQuote] = Field(default_factory=list)


class Section7Output(QuoteModel):
    """Output model for section 7."""

    marketing_authorisation_holder: str | None = _quote(
        "Marketing authorisation holder named in this section."
    )
    manufacturer: str | None = _quote(
        "Manufacturer only when explicitly identified as the manufacturer."
    )


# Keyed by the numbered human SmPC section for selecting a response model.
SECTION_OUTPUT_MODELS: dict[str, type[QuoteModel]] = {
    "1": Section1Output,
    "2": Section2Output,
    "3": Section3Output,
    "4.1": Section41Output,
    "4.2": Section42Output,
    "4.3": Section43Output,
    "4.4": Section44Output,
    "4.5": Section45Output,
    "4.6": Section46Output,
    "4.7": Section47Output,
    "4.8": Section48Output,
    "4.9": Section49Output,
    "5.1": Section51Output,
    "5.2": Section52Output,
    "5.3": Section53Output,
    "7": Section7Output,
}


def _veterinary_output_model() -> type[QuoteModel]:
    fields = {}
    for model in SECTION_OUTPUT_MODELS.values():
        for name, field in model.model_fields.items():
            fields.setdefault(name, (field.annotation, field))
    return create_model("VeterinarySectionOutput", __base__=QuoteModel, **fields)


VeterinarySectionOutput = _veterinary_output_model()

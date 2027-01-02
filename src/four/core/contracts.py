"""Validated payloads for FOUR's scoring, ranking and matching interfaces."""
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

Build = Literal["GRCh37", "GRCh38"]
HpoId = Annotated[str, Field(pattern=r"^HP:[0-9]{7}$")]
GeneSymbol = Annotated[str, Field(pattern=r"^[A-Z][A-Z0-9-]{0,31}$")]
Allele = Annotated[str, Field(pattern=r"^[ACGTN]+$")]
MAX_TERMS = 100
MAX_GENES = 50


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)


class Variant(Contract):
    genome_build: Build
    chrom: str = Field(pattern=r"^[A-Za-z0-9_.-]+$")
    pos: int = Field(gt=0)
    ref: Allele
    alt: Allele

    @model_validator(mode="after")
    def check_change(self) -> Self:
        if self.ref == self.alt:
            raise ValueError("Reference and alternate alleles must differ")
        return self

    @property
    def variant_key(self) -> str:
        return f"{self.genome_build}:{self.chrom}:{self.pos}:{self.ref}>{self.alt}"


class PatientProfile(Contract):
    case_id: str = Field(pattern=r"\S")
    genome_build: Build
    hpo_terms: list[HpoId] = Field(default_factory=list)
    hpo_excluded_terms: list[HpoId] = Field(default_factory=list)
    variants: list[Variant] = Field(default_factory=list)

    @model_validator(mode="after")
    def check_evidence(self) -> Self:
        if not (self.hpo_terms or self.variants):
            raise ValueError("Provide symptoms, variants or both")
        if set(self.hpo_terms).intersection(self.hpo_excluded_terms):
            raise ValueError("A finding cannot be both observed and excluded")
        if any(v.genome_build != self.genome_build for v in self.variants):
            raise ValueError("Variant build differs from the patient build")
        return self


class VariantScore(Contract):
    variant_key: str = Field(pattern=r"^GRCh(37|38):[A-Za-z0-9_.-]+:[1-9][0-9]*:[ACGTN]+>[ACGTN]+$")
    status: str = Field(pattern=r"^(ok|failed(:[a-z0-9_]+)?)$")
    p_pathogenic: float | None = Field(ge=0, le=1)

    @model_validator(mode="after")
    def check_probability(self) -> Self:
        if (self.status == "ok") != (self.p_pathogenic is not None):
            raise ValueError("Only successful scores must carry a probability")
        return self


class DiseaseMatch(Contract):
    orpha_code: str = Field(pattern=r"^ORPHA:[1-9][0-9]*$")
    score: float


class DiseaseRanking(Contract):
    """Results in descending similarity order, allowing ties."""
    results: list[DiseaseMatch]

    @model_validator(mode="after")
    def check_order(self) -> Self:
        if any(a.score < b.score for a, b in zip(self.results, self.results[1:])):
            raise ValueError("Ranked scores must be non-increasing")
        return self


class QueryRequest(Contract):
    requester_id: Literal["node_a", "node_b"]
    hpo_terms: list[HpoId] = Field(min_length=1, max_length=MAX_TERMS)
    genes: list[GeneSymbol] = Field(default_factory=list, max_length=MAX_GENES)


class MatchResponse(Contract):
    score_bin: int = Field(ge=0, le=3)

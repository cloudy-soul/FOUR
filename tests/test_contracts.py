import pytest
from pydantic import ValidationError

from four.core.contracts import (
    MAX_GENES,
    MAX_TERMS,
    DiseaseRanking,
    MatchResponse,
    PatientProfile,
    QueryRequest,
    Variant,
    VariantScore,
)

VARIANT = dict(genome_build="GRCh38", chrom="chr1", pos=123, ref="A", alt="T")
PROFILE = dict(case_id="synthetic-1", genome_build="GRCh38")
TERMS = ["HP:0000001"]
QUERY = dict(requester_id="node_a", hpo_terms=TERMS)
KEY = "GRCh38:chr1:123:A>T"
MATCH = dict(orpha_code="ORPHA:58", score=1.5)


@pytest.mark.parametrize("model,payload", [
    (Variant, VARIANT),
    (Variant, dict(VARIANT, genome_build="GRCh37")),
    (PatientProfile, dict(PROFILE, hpo_terms=TERMS)),
    (PatientProfile, dict(PROFILE, variants=[VARIANT])),
    (PatientProfile, dict(PROFILE, variants=[VARIANT], hpo_terms=TERMS)),
    (VariantScore, dict(variant_key=KEY, status="ok", p_pathogenic=0.0)),
    (VariantScore, dict(variant_key=KEY, status="ok", p_pathogenic=1.0)),
    (VariantScore, dict(variant_key=KEY, status="failed:no_transcript", p_pathogenic=None)),
    (DiseaseRanking, dict(results=[MATCH, dict(orpha_code="ORPHA:61", score=0.2)])),
    (QueryRequest, dict(QUERY, genes=["HLA-A"])),
    (QueryRequest, dict(QUERY, requester_id="node_b", hpo_terms=TERMS * MAX_TERMS,
                        genes=["BRCA1"] * MAX_GENES)),
    (MatchResponse, dict(score_bin=0)),
    (MatchResponse, dict(score_bin=3)),
])
def test_valid_roundtrip(model, payload):
    item = model.model_validate(payload)
    assert model.model_validate_json(item.model_dump_json()) == item


@pytest.mark.parametrize("model,payload", [
    (Variant, dict(VARIANT, genome_build="GRCh36")),
    (Variant, dict(VARIANT, pos=0)),
    (Variant, dict(VARIANT, pos="123")),
    (Variant, dict(VARIANT, alt="A")),
    (Variant, dict(VARIANT, alt="T,G")),
    (PatientProfile, PROFILE),
    (PatientProfile, dict(PROFILE, genome_build="GRCh37", variants=[VARIANT])),
    (PatientProfile, dict(PROFILE, hpo_terms=["HP:123"])),
    (PatientProfile, dict(PROFILE, hpo_terms=TERMS, causal_gene="ABC")),
    (VariantScore, dict(variant_key=KEY, status="failed", p_pathogenic=0.1)),
    (VariantScore, dict(variant_key=KEY, status="ok", p_pathogenic=None)),
    (VariantScore, dict(variant_key=KEY, status="ok", p_pathogenic=1.1)),
    (DiseaseRanking, dict(results=[dict(MATCH, score=float("nan"))])),
    (DiseaseRanking, dict(results=[dict(orpha_code="ORPHA:61", score=0.1), MATCH])),
    (QueryRequest, dict(QUERY, case_id="private")),
    (QueryRequest, dict(QUERY, requester_id="unknown")),
    (QueryRequest, dict(QUERY, hpo_terms=[])),
    (QueryRequest, dict(QUERY, hpo_terms=["HP:000000X"])),
    (QueryRequest, dict(QUERY, hpo_terms=TERMS * (MAX_TERMS + 1))),
    (QueryRequest, dict(QUERY, genes=["INVALID!"])),
    (QueryRequest, dict(QUERY, genes=["ABC"] * (MAX_GENES + 1))),
    (MatchResponse, dict(score_bin=1, raw_score=0.3)),
    (MatchResponse, dict(score_bin=True)),
    (MatchResponse, dict(score_bin=4)),
])
def test_invalid_payload(model, payload):
    with pytest.raises(ValidationError):
        model.model_validate(payload)


def test_wire_formats():
    assert Variant.model_validate(VARIANT).variant_key == KEY
    assert MatchResponse(score_bin=2).model_dump() == {"score_bin": 2}


def test_excluded_findings_roundtrip():
    observed = PatientProfile.model_validate(dict(PROFILE, hpo_terms=TERMS))
    assert observed.hpo_excluded_terms == []
    profile = PatientProfile.model_validate(dict(PROFILE, hpo_terms=TERMS, hpo_excluded_terms=["HP:0000002"]))
    assert PatientProfile.model_validate_json(profile.model_dump_json()) == profile


@pytest.mark.parametrize("excluded", [TERMS, ["HP:12"], None])
def test_invalid_exclusions(excluded):
    with pytest.raises(ValidationError):
        PatientProfile.model_validate(dict(PROFILE, hpo_terms=TERMS, hpo_excluded_terms=excluded))


def test_exclusions_do_not_replace_positive_evidence():
    with pytest.raises(ValidationError):
        PatientProfile.model_validate(dict(PROFILE, hpo_excluded_terms=TERMS))

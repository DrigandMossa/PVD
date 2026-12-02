"""Regression test for the fourth audit round.

The summary labelled the goi "(your sequence)" whenever its sequence contained no N,
which is true of the reference allele too. So a design built from --reference alone
printed

    goi   LAMP2A (reference allele)  (your sequence)

contradicting itself in the one report whose job is recording which allele went in.
The feature name already states the provenance exactly, so nothing had to be inferred.
"""

from pvd.cli.example import _make_cds
from pvd.design.builder import build_design
from pvd.export.summary import to_summary
from pvd.model import Config
from pvd.parts.payloads import PAYLOADS

LAMP_REF = _make_cds(PAYLOADS["LAMP2A"]["aa"], seed=11)


def _goi_line(d):
    return next(l for l in to_summary(d).splitlines() if l.startswith("goi"))


def test_reference_allele_is_not_labelled_the_users_own():
    d = build_design(Config(program="clearance", payload="LAMP2A", reference_seq=LAMP_REF))
    line = _goi_line(d)
    assert "(reference allele)" in line
    assert "(your sequence)" not in line, "the reference allele is not the user's sequence"


def test_patient_allele_is_named_as_such_without_the_note():
    d = build_design(Config(program="clearance", payload="LAMP2A", reference_seq=LAMP_REF,
                            patient_seq=LAMP_REF))
    assert "(your sequence)" not in _goi_line(d)


def test_a_placeholder_is_still_marked_a_placeholder():
    d = build_design(Config(program="clearance", payload="LAMP2A"))
    assert "typical length" in _goi_line(d)
    assert "(your sequence)" not in _goi_line(d)


def test_an_explicit_override_still_earns_the_note():
    """The note has a real job: an overridden element's name does not say so."""
    d = build_design(Config(program="clearance", payload="LAMP2A",
                            overrides={"prom": "ATGATGATG"}))
    prom = next(l for l in to_summary(d).splitlines() if l.startswith("prom"))
    assert "(your sequence)" in prom


def test_the_note_tracks_custom_and_nothing_else():
    d = build_design(Config(program="clearance", payload="LAMP2A", reference_seq=LAMP_REF,
                            overrides={"prom": "ATGATGATG"}))
    text = to_summary(d)
    for f in d.features:
        line = next(l for l in text.splitlines() if l.startswith(f.id))
        assert ("(your sequence)" in line) == f.custom, \
            "%s: note and custom flag disagree" % f.id

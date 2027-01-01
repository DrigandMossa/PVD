"""The genes pvd uses, and what the variant comparison can and cannot do with them."""

from typing import Dict

from ..parts.payloads import PAYLOADS


def genes() -> Dict[str, str]:
    out: Dict[str, str] = {"SNCA": "the target of the barrier payloads"}
    for key, p in PAYLOADS.items():
        if not p["synthetic"]:
            out.setdefault(p["gene"], "payload %s, %s arm" % (key, p["arm"]))
    return out


CLOSING = ("\nWhat this does for a design: pvd builds a patient-derived payload only from a coding sequence that "
           "passes the eligibility gate, and it treats any variant without an explicit benign or likely-benign "
           "classification as reference. A VCF lists differences but does not supply a coding sequence, so this "
           "comparison does not change a design. Where the VCF carries ClinVar values, a --classify template is "
           "written beside the report; it still needs the patient and reference coding sequences to be used. "
           "LAMP2 is on the X chromosome: the gate's rule for X-linked genes and the patient's sex still apply.")

"""Window state -> Config, with no tkinter dependency.

This is deliberately separate from app.py. app.py imports tkinter at module scope, so
on any machine without tkinter the whole module is unimportable and nothing in it can
be tested - and the window is the default entry point, reached by running pvd with no
arguments. Keeping the mapping here means the part that can be wrong is testable
everywhere, and can be checked for agreement with the command-line path.

That agreement is the point. The --gate path drifted from the build path precisely
because two entry points each did their own thing; the window is the third.
"""

from typing import Any, Dict

from ..model import Config
from ..patient.parse import read_arg, read_bins, read_classifications

#: Every field the window collects, with the value it starts at. Keys match Config
#: where the names line up; the file fields are paths, resolved by build_config.
GUI_DEFAULTS: Dict[str, Any] = {
    "program": "clearance",
    "payload": "LAMP2A",
    "capsid": "TfR1-CapX",
    "promoter": "hSyn1",
    "detarget": "miR-122x2",       # a single choice, or "none"
    "riboswitch": False,
    "sc": False,
    "route": "in-vivo",
    "sex": "unknown",
    "patient": "",
    "reference": "",
    "target": "",
    "target_ref": "",
    "classify": "",
    "bins": "",
}

#: Command-line options the window does not expose. Listed rather than left implicit so
#: that a reader knows what the window cannot do, and so the parity test can assert that
#: the gap is exactly this and has not silently grown.
NOT_IN_WINDOW = ("polya", "kozak", "name", "overrides", "shared_end", "regimen",
                 "multiple detargeting cassettes")


def build_config(values: Dict[str, Any]) -> Config:
    """Turn collected window values into a Config.

    Unknown keys are rejected rather than ignored: a typo in a field name would
    otherwise silently fall back to a default, which is how a window quietly stops
    honouring one of its own controls.
    """
    unknown = sorted(set(values) - set(GUI_DEFAULTS))
    if unknown:
        raise ValueError("Unknown window field(s): %s" % ", ".join(unknown))

    v = dict(GUI_DEFAULTS)
    v.update(values)

    detarget = [] if v["detarget"] in ("none", "", None) else [v["detarget"]]
    return Config(
        program=v["program"], payload=v["payload"], capsid=v["capsid"],
        promoter=v["promoter"], detarget=detarget, riboswitch=bool(v["riboswitch"]),
        sc=bool(v["sc"]), route=v["route"], sex=v["sex"],
        patient_seq=read_arg(v["patient"]), reference_seq=read_arg(v["reference"]),
        target_seq=read_arg(v["target"]), target_reference=read_arg(v["target_ref"]),
        classifications=read_classifications(v["classify"]), bins=read_bins(v["bins"]))

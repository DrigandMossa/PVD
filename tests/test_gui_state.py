"""The window and the command line must agree.

Until now the window had no coverage at all: app.py imports tkinter at module scope,
so on a machine without tkinter nothing in it could even be imported, and the window
is what you get by running pvd with no arguments - the default entry point.

The risk is specific rather than theoretical. The --gate path drifted from the build
path because two entry points each validated separately, and that drift let a misspelt
capsid through a dry run that the real build rejected. The window is the third entry
point. These tests pin it against the first.
"""

import pytest

from pvd.cli.args import build_parser, config_from_args
from pvd.design.builder import resolve_parts
from pvd.gui.state import GUI_DEFAULTS, NOT_IN_WINDOW, build_config
from pvd.model import Config


def cli(argv):
    return config_from_args(build_parser().parse_args(argv))


# ----------------------------------------------------------------- parity

def test_window_defaults_match_command_line_defaults():
    """Same program, nothing else set: the two paths must produce the same Config."""
    gui = build_config({})
    com = cli(["--program", "clearance", "--payload", "LAMP2A", "--promoter", "hSyn1"])
    for f in ("program", "payload", "capsid", "promoter", "detarget", "riboswitch",
              "sc", "route", "sex", "polya", "kozak"):
        assert getattr(gui, f) == getattr(com, f), \
            "window and CLI disagree on %r: %r vs %r" % (f, getattr(gui, f), getattr(com, f))


@pytest.mark.parametrize("arm,payload,promoter", [
    ("clearance", "LAMP2A", "hSyn1"),
    ("barrier", "VH14-PEST", "hSyn1"),
    ("chaperone", "DNAJB6b", "hSyn1"),
])
def test_parity_across_every_arm(arm, payload, promoter):
    gui = build_config({"program": arm, "payload": payload, "promoter": promoter})
    com = cli(["--program", arm, "--payload", payload, "--promoter", promoter])
    assert gui == com


def test_parity_with_every_window_control_moved():
    values = {"program": "chaperone", "payload": "HSPH1", "capsid": "AAV9",
              "promoter": "CBh", "detarget": "miR-124x4", "riboswitch": True,
              "sc": True, "route": "autologous", "sex": "male"}
    gui = build_config(values)
    com = cli(["--program", "chaperone", "--payload", "HSPH1", "--capsid", "AAV9",
               "--promoter", "CBh", "--detarget", "miR-124x4", "--riboswitch",
               "--sc", "--route", "autologous", "--sex", "male"])
    assert gui == com


def test_window_detargeting_none_matches_the_cli_spelling():
    assert build_config({"detarget": "none"}).detarget == cli(["--detarget", "none"]).detarget == []


@pytest.mark.parametrize("blank", ["", None])
def test_blank_detargeting_is_treated_as_none(blank):
    assert build_config({"detarget": blank}).detarget == []


# ------------------------------------------------- the window's own guarantees

def test_every_default_is_a_real_catalogue_entry():
    """A default that is not in the catalogue would make the window fail on first use."""
    resolve_parts(build_config({}))


def test_unknown_field_is_rejected_not_ignored():
    """A renamed widget must fail loudly, not silently fall back to a default."""
    with pytest.raises(ValueError, match="Unknown window field"):
        build_config({"payload": "LAMP2A", "sexe": "female"})


def test_defaults_cover_exactly_the_fields_build_config_reads():
    gui = build_config({k: v for k, v in GUI_DEFAULTS.items()})
    assert gui == build_config({})


def test_file_fields_go_through_the_same_reader_as_the_cli(tmp_path):
    f = tmp_path / "ref.fasta"
    f.write_text(">r\nATGGCTTAA\n")
    gui = build_config({"reference": str(f)})
    com = cli(["--reference", str(f)])
    assert gui.reference_seq == com.reference_seq != ""


def test_a_missing_path_fails_in_the_window_too(tmp_path):
    """The window must not accept a path the CLI rejects."""
    with pytest.raises(ValueError, match="No such file"):
        build_config({"reference": str(tmp_path / "absent.fasta")})


# ------------------------------------------------------------ documented gaps

def test_the_documented_gap_has_not_grown():
    """NOT_IN_WINDOW is the promise; this is the check that it stays true."""
    gui_fields = {"program", "payload", "capsid", "promoter", "detarget", "riboswitch",
                  "sc", "route", "sex", "patient_seq", "reference_seq", "target_seq",
                  "target_reference", "classifications", "bins"}
    config_fields = set(Config.__dataclass_fields__)
    missing = config_fields - gui_fields
    assert missing == {"polya", "kozak", "name", "basis", "overrides"}, missing
    for name in ("polya", "kozak", "name", "overrides"):
        assert name in NOT_IN_WINDOW


def test_the_fields_the_window_omits_keep_their_config_defaults():
    """Omitting a control must mean the documented default, not an accidental value."""
    gui = build_config({})
    assert gui.polya is None and gui.kozak is True
    assert gui.name == "" and gui.overrides == {} and gui.basis == ""

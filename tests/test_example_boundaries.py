"""The offline experiments and the scalar models keep separate entry points."""

import subprocess
import sys

from examples import impact_models, projective_paths
from examples._channels import MINUS, PLUS, QMINUS, QPLUS
from ultracomplexmath import ONE, QONE


def test_projector_order_and_compatibility():
    for plus, minus, one in [(PLUS, MINUS, ONE), (QPLUS, QMINUS, QONE)]:
        assert plus * plus == plus and minus * minus == minus
        assert plus + minus == one and not plus * minus
        (z, _), (w, _) = plus.channels()
        assert z and not w
    assert projective_paths.PLUS is impact_models.PLUS is PLUS
    assert projective_paths.MINUS is impact_models.MINUS is MINUS


def test_forward_models_import_without_optional_packages():
    code = """
import sys
from examples import projective_paths
assert 'examples.impact_models' not in sys.modules
from examples import (
    application_models, application_references, field_models, focus_readout,
    gallery_models, impact_models, loop_model,
)
assert len(focus_readout.light().modes)==7
assert application_models.arm_state((0,0)).real==2.2
assert gallery_models.coupled_state(0).real==1
assert application_references.wave_reference(0,0)
assert impact_models.impedance_channels(1)
assert all(name not in sys.modules for name in ('matplotlib','PIL','numpy','xarray'))
"""
    subprocess.run([sys.executable, "-c", code], check=True)

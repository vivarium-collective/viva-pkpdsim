"""Real tests: genuine pbpk-lite PBPK simulations (no mocks)."""
from process_bigraph import Step, allocate_core
from viva_pkpdsim.core import build_core
from viva_pkpdsim.processes import PbpkSimStep


def test_discoverable():
    assert issubclass(PbpkSimStep, Step)
    assert build_core(allocate_core()) is not None


def test_real_pbpk_profile():
    step = PbpkSimStep(config={"dose": 0.053, "sim_minutes": 720.0}, core=allocate_core())
    out = step.update({})
    assert out["cmax"] > 0.0 and out["auc"] > 0.0
    assert len(out["venous_profile"]) == len(out["times"]) > 1
    # drug clears: the final venous concentration is below the peak
    assert out["venous_profile"][-1] < out["cmax"]


def test_dose_input_scales_exposure():
    """Behavioral check: higher dose -> higher Cmax (linear PK)."""
    lo = PbpkSimStep(config={}, core=allocate_core()).update({"dose": 0.05})
    hi = PbpkSimStep(config={}, core=allocate_core()).update({"dose": 0.20})
    assert hi["cmax"] > lo["cmax"], (lo["cmax"], hi["cmax"])


if __name__ == "__main__":
    test_real_pbpk_profile(); test_dose_input_scales_exposure(); print("OK")

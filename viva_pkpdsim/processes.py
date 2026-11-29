"""Process-bigraph bridge to pbpk-lite (whole-body PBPK / PK-PD simulation).

``PbpkSimStep`` drives the genuine pbpk-lite engine: a physiologically-based
pharmacokinetic model (16 organ compartments) parameterised by the drug's
physicochemistry (logP, fraction-unbound, molar mass), the patient body weight,
a dosing regimen, and clearance. It integrates the PBPK ODE system and reports the
venous-blood concentration-time profile and PK summary (Cmax, Tmax, AUC). This is
the whole-body pharmacology tier the ecosystem lacked — relevant to the sepsis /
INFLECT programs. The dose is an input port, so a sibling can drive the regimen.
"""
from __future__ import annotations

import numpy as np
from process_bigraph import Step

# pbpk-lite 1.5 still calls np.trapz, removed in numpy 2.0 — alias it to trapezoid
# so the real engine runs under the ecosystem's numpy 2.x.
if not hasattr(np, "trapz") and hasattr(np, "trapezoid"):
    np.trapz = np.trapezoid

_VENOUS = 15  # venous-blood compartment index in pbpk-lite's 16-compartment model


class PbpkSimStep(Step):
    """Whole-body PBPK simulation via pbpk-lite → venous PK profile + Cmax/Tmax/AUC.

    Input port  dose : administered dose (sibling-drivable).
    Outputs: cmax, tmax, auc, venous_profile, times.
    """

    config_schema = {
        "logp": {"_type": "float", "_default": 2.0},
        "fraction_unbound": {"_type": "float", "_default": 0.1},
        "molar_mass": {"_type": "float", "_default": 300.0},
        "body_weight": {"_type": "float", "_default": 70.0},
        "dose": {"_type": "float", "_default": 0.053},
        "route": {"_type": "string", "_default": "iv"},
        "administration_time": {"_type": "float", "_default": 2.0},
        "clearance": {"_type": "float", "_default": 10.0},
        "clearance_organ": {"_type": "integer", "_default": 6},
        "sim_minutes": {"_type": "float", "_default": 720.0},
    }

    def inputs(self):
        return {"dose": {"_type": "float", "_units": "mg"}}

    def outputs(self):
        return {
            "cmax": "float",
            "tmax": "float",
            "auc": "float",
            "venous_profile": "list[float]",
            "times": "list[float]",
        }

    def update(self, state):
        from pbpk_lite.main import model

        c = self.config
        d = state.get("dose")
        dose = c["dose"] if d is None else float(d)

        m = model()
        m.set_substance_and_metabolites((c["logp"],), (c["fraction_unbound"],), (c["molar_mass"],))
        m.set_patient(bw=c["body_weight"])
        m.set_administration([(c["route"], dose, 0, c["administration_time"])])
        m.set_metabolism_and_excretion(((0, -1),), ((int(c["clearance_organ"]), c["clearance"]),))
        t, conc = m.simulate(additional_time=float(c["sim_minutes"]))

        t = np.asarray(t, dtype=float)
        conc = np.asarray(conc, dtype=float)
        venous = conc[0, _VENOUS, :]
        imax = int(np.argmax(venous))
        _trap = getattr(np, "trapezoid", getattr(np, "trapz"))  # trapz removed in numpy 2.x
        auc = float(_trap(venous, t))
        return {
            "cmax": float(venous[imax]),
            "tmax": float(t[imax]),
            "auc": auc,
            "venous_profile": [float(x) for x in venous],
            "times": [float(x) for x in t],
        }

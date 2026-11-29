# viva-pkpdsim

A **process-bigraph bridge to [pbpk-lite](https://pypi.org/project/pbpk-lite/)** —
whole-body **physiologically-based pharmacokinetic (PBPK / PK-PD)** simulation.

`PbpkSimStep` drives the genuine pbpk-lite engine: a 16-organ-compartment PBPK model
parameterised by the drug's physicochemistry (logP, fraction-unbound, molar mass),
the patient body weight, a dosing regimen, and clearance. It integrates the PBPK ODE
system and reports the venous-blood **concentration-time profile** and PK summary
(**Cmax, Tmax, AUC**). The **dose is an input port**, so a sibling process can drive
the regimen — the whole-body pharmacology tier (relevant to the sepsis / INFLECT
programs) the ecosystem lacked.

```python
from viva_pkpdsim.core import build_core
from viva_pkpdsim.processes import PbpkSimStep
core = build_core()
step = PbpkSimStep(config={"logp": 2.0, "molar_mass": 300.0, "clearance": 10.0}, core=core)
out = step.update({"dose": 0.1})   # {"cmax":.., "tmax":.., "auc":.., "venous_profile":[...]}
```

## Install
```bash
pip install -e .          # + dev: pip install -e ".[dev]"
```

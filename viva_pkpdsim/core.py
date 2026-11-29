"""Register viva-pkpdsim's Steps so ``local:PbpkSimStep`` resolves."""
from process_bigraph import allocate_core
from viva_pkpdsim.processes import PbpkSimStep


def build_core(core=None):
    if core is None:
        core = allocate_core()
    core.register_link("PbpkSimStep", PbpkSimStep)
    return core

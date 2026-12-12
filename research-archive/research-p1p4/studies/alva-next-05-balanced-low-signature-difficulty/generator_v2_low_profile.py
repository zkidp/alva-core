"""Difficulty-only derivative of the frozen Signature Generator V2 engine."""
from __future__ import annotations
import importlib.util,sys
from pathlib import Path
BASE_PATH=Path(__file__).resolve().parent.parent/'alva-next-04-diverse-signature-generator-v2'/'generator_v2.py'
spec=importlib.util.spec_from_file_location('n5_base_generator_v2',BASE_PATH);base=importlib.util.module_from_spec(spec);sys.modules[spec.name]=base;spec.loader.exec_module(base)
VERSION='SIGNATURE_GENERATOR_V2_LOW_PROFILE.1'
REGIMES={'L1':{'affected_sites':(6,9),'modules':(4,5),'caller_paths':(2,3),'typed_hole_positions':(1,2)},'L2':{'affected_sites':(9,13),'modules':(5,6),'caller_paths':(3,4),'typed_hole_positions':(2,3)},'L3':{'affected_sites':(13,17),'modules':(6,8),'caller_paths':(4,5),'typed_hole_positions':(3,4)},'L4':{'affected_sites':(17,21),'modules':(7,9),'caller_paths':(5,6),'typed_hole_positions':(3,5)}}
base.REGIMES=REGIMES
ARCHETYPES=base.ARCHETYPES
CONTRACTS=base.CONTRACTS
def generate(seed,regime,family_parameters=None):return base.generate(seed,regime,family_parameters)
def materialize(root,pkg):return base.materialize(root,pkg)
canonical=base.canonical
digest=base.digest
tree_sha=base.tree_sha


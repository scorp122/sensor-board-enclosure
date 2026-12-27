"""Build, check and export every part in cad/model.py to out/ as STEP and STL."""

import runpy
import sys
from pathlib import Path

import cadquery as cq
import trimesh

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"


def main() -> int:
    # The model checks fit and collisions itself and raises an error if one fails.
    parts = runpy.run_path(str(ROOT / "cad" / "model.py"))["PARTS"]
    OUT.mkdir(exist_ok=True)
    failed = False
    for name, part in parts.items():
        cq.exporters.export(part, str(OUT / f"{name}.step"))
        stl = OUT / f"{name}.stl"
        cq.exporters.export(part, str(stl), tolerance=0.05, angularTolerance=0.2)

        solids = part.solids().vals()
        mesh = trimesh.load(stl, force="mesh")
        ok = len(solids) == 1 and solids[0].isValid() and mesh.is_watertight
        failed |= not ok
        size = " x ".join(f"{v:.2f}" for v in mesh.extents)
        print(f"{name}: {size} mm, {part.val().Volume() / 1000:.2f} cm3: {'OK' if ok else 'PROBLEM'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

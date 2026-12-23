"""Bake the Nova Roma test settlement with the local Asset Forge checkout."""

import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def bake_ground_materials(composition) -> None:
    from forge.materials import get_material, register_material

    terrain = composition.terrain
    mesh = composition.scene.get("terrain").mesh
    source_material = get_material(mesh.materials[0])
    centers = mesh.vertices[mesh.triangles].mean(axis=1)
    # GLB carries static material colors for terrain. Preserve the Forge's
    # surface variants by assigning their palette ramps to the ground faces.
    mesh.tri_material[:] = terrain.surface(centers[:, 0], centers[:, 2])
    mesh.materials = [
        register_material(f"nova_ground_{index}", ramp, surface={}).name
        for index, ramp in enumerate(source_material.ramps)
    ]


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    forge = root / "kuznia" / "asset-forge"
    if not forge.is_dir():
        raise SystemExit("Brak Kuźni. Uruchom scripts/fetch_kuznia.sh ze ścieżką do klona Skills.")

    sys.path.insert(0, str(forge))
    from forge.gen.compose import compose_scene
    from forge.scene_glb import export_scene_glb

    recipe = json.loads((root / "godot/assets/settlement.json").read_text(encoding="utf-8"))
    composition = compose_scene(recipe)
    bake_ground_materials(composition)
    output = root / "godot/generated"
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output) as folder:
        glb = Path(folder) / "settlement.glb"
        report = export_scene_glb(composition, glb, navigation=None)
        if report["triangles_written"] <= 0:
            raise SystemExit("Kuźnia wyeksportowała pustą scenę.")
        glb.replace(output / glb.name)
    print(f"settlement.glb — {report['triangles_written']} trójkątów")


if __name__ == "__main__":
    main()

# Validation strategy

The CI job validates Python syntax and the basic presence of the lazy Hunyuan adapter. It does not import Blender's `bpy`, download Hunyuan weights, or claim a real inference test. Runtime acceptance requires a Kaggle GPU run and inspection of the resulting GLB in Blender 5.3.1.

## Current acceptance gates
- Python source syntax: GitHub Actions compileall.
- Adapter contract: lightweight pytest.
- Blender UI and worker: must be installed/launched inside Blender 5.3.1.
- Hunyuan: must load the exact local shape checkpoint on a Kaggle GPU and export a valid GLB.
- Quality: inspect geometry, normals, UVs, materials, and output in an actual 3D viewer.

# RED AI 2 Build Log

## 2026-12-24 — Foundation commit series

**Target:** `redmrred3-hub/red-AI2`, branch `main`.

### Changes pushed
- Replaced the inherited README with the intended Hunyuan + Blender + Brain architecture and honest implementation status.
- Added `pyproject.toml` and environment configuration.
- Added a Blender subprocess controller with a fixed action allow-list.
- Added a Blender-side JSON worker for scene inspection, GLB import/export, transforms, smart UV projection, basic Principled material creation/assignment, saving, and preview rendering.
- Added Kaggle dataset/runtime preflight.
- Added architecture and staged roadmap documentation.

### Latest commit
`71154f679dabb973b89b04c265b5403a9c266408`

### Verification status
- GitHub writes: confirmed by successful file commits and follow-up fetches.
- Python syntax/tests: not run in a Python environment during this repository write.
- Kaggle runtime: not run.
- Blender 5.3.1 executable: not inspected from the mounted dataset yet.
- Hunyuan3D-2.1 inference: not run from this new repository yet.
- Production character rigging, skin, hair, cloth, and animation: not implemented yet.

### Next required input
Run `python scripts/kaggle_preflight.py` in the Kaggle notebook with the three datasets attached. Save the output and inspect the Blender dataset's actual file tree so the executable path and runtime libraries can be configured correctly. Do not paste API tokens into chat or commit them.

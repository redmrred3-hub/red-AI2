# RED AI 2 — Integrated Blender-Controlled 3D Maker

Kaggle-first 3D workflow: Hunyuan3D-2.1 creates the initial shape; a separate RED AI intelligence layer plans and controls Blender; Blender performs the production operations.

## Architecture
1. **Brain / planner:** interprets the request, tracks project context, creates typed task plans, checks prerequisites, and verifies results.
2. **Hunyuan3D-2.1:** initial image-conditioned shape generation. The known shape checkpoint is not a text-to-3D model by itself; text requests need a separate text-to-image stage before Hunyuan.
3. **Blender Intelligence:** converts approved plans into a fixed set of Blender operations using Blender's own Python API. It must never execute arbitrary model-generated Python.
4. **Production stages:** geometry cleanup, UVs, PBR materials, baking, rigging, animation, cloth/hair, rendering, and export. Each capability is implemented and tested separately.
5. **Kaggle runtime:** mounts datasets and schedules GPU-heavy stages sequentially.

## Current implementation status
This repository is at its **foundation stage**. The first implementation adds a safe Blender subprocess controller, a JSON worker protocol, and Kaggle preflight. It is not yet a completed professional 3D maker. Hunyuan integration, actual Blender 5.3.1 runtime validation, robust retopology, automatic character rigging, realistic hair/skin, cloth simulation, and animation QA remain future work.

## Kaggle datasets
- Hunyuan3D-2.1: `mrredred/hunyuan3d-2-1`
- Blender 5.3.1: `mrredred/blender-5-3-1`
- PBR sample: `a23dco/a23d-pbr-materials-sample`

Actual mount paths and archive structure must be inspected in Kaggle; do not assume that the executable is at a guessed path. Configure `HUNYUAN_DATASET`, `BLENDER_EXECUTABLE`, and `RED_AI_WORKSPACE` after inspection.

**Hardware:** previous work used a Kaggle Tesla T4 with about 14.56 GB VRAM. The scheduler must load Hunyuan for shape inference, release GPU memory, then proceed to Blender/other stages rather than loading every model simultaneously.

**Dataset license:** A23D's sample dataset is described as evaluation-only; it restricts redistribution, commercial use, derivative datasets, and deployment/distribution of trained models. Do not commit its texture files or treat it as an unrestricted training corpus. See the [dataset card](https://huggingface.co/datasets/A23D/a23d-pbr-materials-sample).

## Quick start
```bash
python scripts/kaggle_preflight.py
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [docs/ROADMAP.md](docs/ROADMAP.md). A capability is complete only after a real Kaggle run, output inspection, and a reproducible test.


## Visual Blender panel (new)
The repository now includes `redai/blender/addon.py`, a native Blender 5.3.1 sidebar add-on. It provides a visual RED AI panel for GLB import, selected-mesh UV generation, Principled material creation/assignment, and GLB export. It is a first usable UI slice, not the complete AI planner or full production toolchain.

To install in Blender:
1. Open **Edit → Preferences → Add-ons → Install from Disk**.
2. Select `redai/blender/addon.py`.
3. Enable **RED AI 3D Maker**.
4. In the 3D View, press **N** and open the **RED AI** tab.

The add-on runs inside Blender and does not require Kaggle or a local AI model for these scene operations. Hunyuan inference remains a separate Kaggle stage.


## Hunyuan3D-2.1 shape adapter
A first local-checkpoint adapter is available at `redai/hunyuan/engine.py`. It accepts a reference image and exports a shape-only GLB. It does not download weights, does not generate texture maps, and does not claim text-to-3D. The official Hunyuan source tree must be present at `HUNYUAN_SOURCE`; mounted model files are discovered under `HUNYUAN_DATASET`.

Example (after installing the official Hunyuan source and dependencies):
```bash
python scripts/generate_shape.py --image /kaggle/working/input/reference.png --output /kaggle/working/RED_AI2/output/model.glb
```


## Optional Kaggle browser interface
The optional Gradio interface is an image-to-shape front end:

```bash
python -m pip install -r requirements-ui.txt
python -m redai.web.app
```

In Kaggle, expose the app using the notebook's supported port/proxy controls. The UI returns an untextured GLB and a generation report. It loads Hunyuan when a request is submitted and does not keep a second copy of the model resident. It requires the official Hunyuan source tree and the local shape checkpoint to be configured first.

## Kaggle setup and diagnostics
```bash
python scripts/kaggle_setup.py
python scripts/kaggle_preflight.py
```

The setup helper creates workspace folders only. To clone the official Hunyuan source code (not model weights), run:
```bash
python scripts/kaggle_setup.py --clone-source
```
No setup command modifies Kaggle input datasets, downloads model weights, or installs the full Hunyuan dependency stack automatically. Review the upstream installation instructions before installing its GPU-specific dependencies.

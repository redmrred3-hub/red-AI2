# Architecture

`request → intent/context → typed plan → prerequisite checks → Hunyuan shape generation → Blender operations → validation → exports`

- **Brain:** plans work, tracks constraints, checks dependencies, verifies results.
- **Hunyuan3D-2.1:** creates the initial mesh. The known shape checkpoint is image-conditioned, not a standalone text-to-3D system.
- **Blender Intelligence:** translates approved plans into allow-listed `bpy` operations. It must not execute model-generated Python.
- **Production tools:** geometry repair, UVs, PBR, baking, rigging, animation, cloth/hair, rendering and export are separate tested stages.
- **Kaggle runtime:** owns datasets and compute. Read model files from `/kaggle/input`; write outputs to `/kaggle/working` and persist them before the session expires.

The previous RED AI environment used a T4 with roughly 14.56 GB VRAM. GPU models must be loaded sequentially and unloaded between stages. Blender should run headless in its own process. The exact Blender dataset archive layout is unknown until preflight inspects it.

## Safety and reproducibility
- Fixed action allow-list; no `eval`, `exec`, arbitrary source, or shell fields from the planner.
- Asset paths must remain inside the project workspace.
- Destructive operations need a separate approval gate.
- Record settings, inputs, outputs, warnings and validation results for each stage.
- Stop dependent stages when a validation gate fails.

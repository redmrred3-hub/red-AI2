# Implementation roadmap

## Foundation
- [x] Define separate brain, Hunyuan, Blender, and Kaggle responsibilities.
- [x] Add safe JSON worker and allow-listed Blender actions for inspection, GLB import/export, transforms, UV smart projection, basic Principled materials, save, and preview render.
- [x] Add a native Blender 5.3.1 sidebar add-on with visual GLB import, UV, Principled material, and export controls (code added; runtime test pending).
- [x] Add Kaggle mount preflight.
- [x] Add non-destructive Kaggle workspace setup and expanded hardware/dataset preflight scripts (code added; Kaggle runtime pending).
- [ ] Run the preflight in the user's Kaggle notebook and inspect the actual Blender dataset archive.
- [ ] Verify Blender 5.3.1 executable and shared-library dependencies.

## Hunyuan3D-2.1
- [x] Add a standalone local-checkpoint image-to-shape adapter and CLI (runtime compatibility/inference still needs Kaggle verification).
- [ ] Verify mounted shape checkpoint/config paths and generate a real GLB on Kaggle.
- [ ] Add text-to-image as a separately labeled upstream stage; the shape model alone is image-conditioned.

## Blender production
- [ ] Mesh diagnostics, cleanup, retopology options, normals, UV quality checks, decimation.
- [ ] PBR library indexing, texture assignment, bake setup and map validation.
- [ ] Character suitability checks, skeleton templates, weight generation, retargeting and animation validation.
- [ ] Cloth and hair workflows with simulation caches and render QA.
- [ ] Export validation and reproducible project bundles.

## Brain and QA
- [ ] Natural-language planner emits typed actions only.
- [ ] Plan preview and approval for destructive or expensive operations.
- [ ] Verify scene/output after every operation; bounded retries and checkpoints.
- [x] Add an optional Gradio browser UI for image-conditioned shape generation (code added; launch and Kaggle inference pending).
- [ ] Add a typed natural-language planner and full project/package export.

A feature is complete only after a real Kaggle run, a visual output check, tests, and recorded limitations. A successful API call does not by itself mean professional artist quality.

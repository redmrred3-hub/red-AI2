"""Memory-aware Hunyuan3D-2.1 image-to-shape adapter for Kaggle.

This module intentionally generates shape-only GLB files. It does not claim
text-to-3D or textured output. Model source code and checkpoints must already
be mounted locally; no model weights are downloaded by this adapter.
"""
from __future__ import annotations

import argparse
import gc
import os
import sys
from pathlib import Path

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}


def _find_one(root: Path, filename: str) -> Path:
    matches = list(root.rglob(filename))
    if not matches:
        raise FileNotFoundError(f"Could not find {filename} below {root}")
    if len(matches) > 1:
        preferred = [p for p in matches if "hunyuan3d-dit-v2-1" in str(p)]
        if len(preferred) == 1:
            return preferred[0]
        raise RuntimeError(f"Multiple {filename} files found; set HUNYUAN_DATASET to the exact model folder: {matches[:5]}")
    return matches[0]


def _prepare_image(path: Path):
    from PIL import Image
    image = Image.open(path).convert("RGBA")
    alpha = image.getchannel("A")
    bbox = alpha.getbbox()
    if bbox:
        image = image.crop(bbox)
    width, height = image.size
    side = max(width, height)
    canvas_side = max(side, int(side / 0.76))
    canvas = Image.new("RGBA", (canvas_side, canvas_side), (0, 0, 0, 0))
    canvas.alpha_composite(image, ((canvas_side - width) // 2, (canvas_side - height) // 2))
    return canvas


def generate(
    image_path: str | Path,
    output_path: str | Path,
    *,
    source_repo: str | Path | None = None,
    dataset_root: str | Path | None = None,
    steps: int = 25,
    guidance: float = 5.0,
    octree_resolution: int = 256,
    num_chunks: int = 12000,
    seed: int = 1234,
):
    src = Path(image_path).expanduser().resolve()
    out = Path(output_path).expanduser().resolve()
    root = Path(dataset_root or os.getenv("HUNYUAN_DATASET", "/kaggle/input/datasets/mrredred/hunyuan3d-2-1")).expanduser().resolve()
    repo = Path(source_repo or os.getenv("HUNYUAN_SOURCE", "/kaggle/working/Hunyuan3D-2.1")).expanduser().resolve()
    if not src.is_file() or src.suffix.lower() not in IMAGE_EXTENSIONS:
        raise ValueError("Input must be an existing PNG, JPG, JPEG, or WEBP image.")
    if not root.is_dir():
        raise FileNotFoundError(f"HUNYUAN_DATASET directory not found: {root}")
    pipeline_file = repo / "hy3dshape" / "hy3dshape" / "pipelines.py"
    if not pipeline_file.is_file():
        raise FileNotFoundError(f"Hunyuan source missing {pipeline_file}; install/clone the official Hunyuan3D-2.1 source into HUNYUAN_SOURCE.")
    checkpoint = _find_one(root, "model.fp16.ckpt")
    config = _find_one(root, "config.yaml")
    if "hunyuan3d-dit-v2-1" not in str(checkpoint):
        raise RuntimeError(f"Found checkpoint but not clearly the shape DiT checkpoint: {checkpoint}. Set HUNYUAN_DATASET to the shape model folder.")

    sys.path.insert(0, str(repo))
    sys.path.insert(0, str(repo / "hy3dshape"))
    import torch
    from hy3dshape.pipelines import Hunyuan3DDiTFlowMatchingPipeline

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA GPU is required for Hunyuan3D shape inference.")
    if torch.cuda.get_device_properties(0).total_memory < 10 * 1024**3:
        raise RuntimeError("GPU has less than 10 GB VRAM; refusing a likely out-of-memory model load.")

    pipeline = None
    try:
        torch.cuda.empty_cache()
        pipeline = Hunyuan3DDiTFlowMatchingPipeline.from_single_file(
            str(checkpoint),
            str(config),
            device="cuda",
            dtype=torch.float16,
            use_safetensors=False,
            from_pretrained_kwargs={
                "model_path": str(root),
                "subfolder": "hunyuan3d-dit-v2-1",
                "use_safetensors": False,
                "variant": "fp16",
                "dtype": torch.float16,
                "device": "cuda",
            },
        )
        if hasattr(pipeline, "enable_model_cpu_offload"):
            try:
                pipeline.enable_model_cpu_offload()
            except Exception:
                pass
        generator = torch.Generator(device="cuda").manual_seed(int(seed))
        with torch.inference_mode():
            result = pipeline(
                image=_prepare_image(src),
                num_inference_steps=int(steps),
                guidance_scale=float(guidance),
                generator=generator,
                octree_resolution=int(octree_resolution),
                num_chunks=int(num_chunks),
                output_type="trimesh",
                enable_pbar=True,
            )
        mesh = result[0] if isinstance(result, (list, tuple)) else result
        if isinstance(mesh, (list, tuple)):
            mesh = mesh[0]
        if not hasattr(mesh, "export"):
            raise TypeError(f"Unexpected Hunyuan output: {type(mesh).__name__}")
        out.parent.mkdir(parents=True, exist_ok=True)
        mesh.export(str(out), file_type="glb")
        if not out.is_file() or out.stat().st_size < 256:
            raise RuntimeError("GLB export failed validation.")
        return {
            "engine": "Hunyuan3D-2.1",
            "mode": "image-to-3D shape only",
            "input": str(src),
            "output": str(out),
            "bytes": out.stat().st_size,
            "vertices": int(len(mesh.vertices)),
            "faces": int(len(mesh.faces)),
            "seed": int(seed),
        }
    finally:
        if pipeline is not None:
            try:
                if hasattr(pipeline, "maybe_free_model_hooks"):
                    pipeline.maybe_free_model_hooks()
                pipeline.to("cpu")
            except Exception:
                pass
        del pipeline
        gc.collect()
        torch.cuda.empty_cache()


def main():
    parser = argparse.ArgumentParser(description="Generate an image-conditioned Hunyuan3D-2.1 shape GLB.")
    parser.add_argument("--image", required=True)
    parser.add_argument("--output", default="/kaggle/working/RED_AI2/output/generated_shape.glb")
    parser.add_argument("--steps", type=int, default=25)
    parser.add_argument("--guidance", type=float, default=5.0)
    parser.add_argument("--octree-resolution", type=int, default=256)
    parser.add_argument("--num-chunks", type=int, default=12000)
    parser.add_argument("--seed", type=int, default=1234)
    args = parser.parse_args()
    print(generate(args.image, args.output, steps=args.steps, guidance=args.guidance,
                   octree_resolution=args.octree_resolution, num_chunks=args.num_chunks, seed=args.seed))


if __name__ == "__main__":
    main()

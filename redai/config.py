"""Dependency-free environment configuration."""
from dataclasses import dataclass
from pathlib import Path
import os

@dataclass(frozen=True)
class Settings:
    workspace: Path
    output_dir: Path
    blender_executable: str
    blender_version: str
    blender_timeout_seconds: int
    hunyuan_dataset: Path
    pbr_dataset: Path

    @classmethod
    def from_env(cls):
        workspace = Path(os.getenv("RED_AI_WORKSPACE", "/kaggle/working/RED_AI2")).expanduser().resolve()
        return cls(
            workspace=workspace,
            output_dir=Path(os.getenv("RED_AI_OUTPUT", str(workspace / "output"))).expanduser().resolve(),
            blender_executable=os.getenv("BLENDER_EXECUTABLE", "blender"),
            blender_version=os.getenv("RED_AI_BLENDER_VERSION", "5.3.1"),
            blender_timeout_seconds=int(os.getenv("RED_AI_BLENDER_TIMEOUT", "900")),
            hunyuan_dataset=Path(os.getenv("HUNYUAN_DATASET", "/kaggle/input/datasets/mrredred/hunyuan3d-2-1")),
            pbr_dataset=Path(os.getenv("PBR_DATASET", "/kaggle/input/datasets/a23dco/a23d-pbr-materials-sample")),
        )

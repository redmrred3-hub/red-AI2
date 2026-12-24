"""Inspect Kaggle runtime and mounted dataset candidates; does not download weights."""
import os
import shutil
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from redai.config import Settings

def main():
    cfg = Settings.from_env()
    print("RED AI 2 preflight")
    print("Python:", os.sys.version.split()[0])
    print("Workspace:", cfg.workspace)
    print("Blender command:", cfg.blender_executable, "PATH:", shutil.which(cfg.blender_executable))
    print("Hunyuan dataset exists:", cfg.hunyuan_dataset.exists(), cfg.hunyuan_dataset)
    print("PBR dataset exists:", cfg.pbr_dataset.exists(), cfg.pbr_dataset)
    for root in (Path("/kaggle/input"), cfg.hunyuan_dataset, cfg.pbr_dataset):
        if root.exists():
            print("\nTop-level entries:", root)
            for item in list(root.iterdir())[:40]: print(" -", item.name)
    print("\nSet BLENDER_EXECUTABLE to the actual executable after inspecting the Blender dataset.")
    print("This is a preflight only; it does not claim model inference or Blender execution passed.")

if __name__ == "__main__":
    main()

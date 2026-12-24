"""Run allow-listed Blender jobs in a separate headless Blender process."""
import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any
from redai.config import Settings

ALLOWED_ACTIONS = {
    "inspect_scene", "import_glb", "apply_transform", "generate_uvs",
    "create_principled_material", "assign_material", "save_blend",
    "export_glb", "render_preview",
}

def _inside(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False

class BlenderController:
    def __init__(self, settings=None):
        self.settings = settings or Settings.from_env()
        self.settings.workspace.mkdir(parents=True, exist_ok=True)
        self.settings.output_dir.mkdir(parents=True, exist_ok=True)

    def detect(self) -> dict[str, Any]:
        exe = self.settings.blender_executable
        resolved = str(Path(exe).resolve()) if Path(exe).is_file() else shutil.which(exe)
        if not resolved:
            return {"available": False, "executable": None}
        p = subprocess.run([resolved, "--version"], capture_output=True, text=True, timeout=20)
        lines = (p.stdout or p.stderr).splitlines()
        version = lines[0] if lines else ""
        return {"available": p.returncode == 0, "executable": resolved,
                "version": version, "version_matches": self.settings.blender_version in version}

    def run(self, action: str, params: dict | None = None) -> dict:
        if action not in ALLOWED_ACTIONS:
            raise ValueError(f"Unsupported action: {action}")
        params = dict(params or {})
        for key in ("filepath", "output_path", "image_path"):
            if params.get(key) and not _inside(Path(params[key]), self.settings.workspace):
                raise ValueError(f"{key} must be inside RED AI workspace")
        detected = self.detect()
        if not detected["available"] or not detected["version_matches"]:
            raise RuntimeError(f"Blender {self.settings.blender_version} not verified: {detected}")
        worker = Path(__file__).resolve().parents[2] / "blender_worker.py"
        with tempfile.TemporaryDirectory(prefix="redai-job-") as td:
            job_file, result_file = Path(td)/"job.json", Path(td)/"result.json"
            job_file.write_text(json.dumps({"action": action, "params": params,
                "workspace": str(self.settings.workspace), "result_path": str(result_file)}), encoding="utf-8")
            p = subprocess.run([detected["executable"], "--background", "--factory-startup",
                "--python", str(worker), "--", str(job_file)], capture_output=True, text=True,
                timeout=self.settings.blender_timeout_seconds)
            if p.returncode or not result_file.is_file():
                raise RuntimeError((p.stderr or p.stdout)[-5000:] or "Blender worker failed without a result")
            result = json.loads(result_file.read_text(encoding="utf-8"))
            if not result.get("ok"):
                raise RuntimeError(result.get("error", "Blender action failed"))
            return result["result"]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--detect", action="store_true")
    parser.add_argument("--inspect", action="store_true")
    args = parser.parse_args()
    ctl = BlenderController()
    print(json.dumps(ctl.detect() if args.detect else ctl.run("inspect_scene") if args.inspect
        else {"usage": "--detect or --inspect"}, indent=2))

if __name__ == "__main__":
    main()

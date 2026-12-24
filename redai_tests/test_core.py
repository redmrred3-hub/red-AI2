from pathlib import Path
import ast

import pytest

from redai.config import Settings
from redai.hunyuan.engine import _find_one
from redai.blender.controller import _inside

ROOT = Path(__file__).resolve().parents[1]


def test_python_sources_parse():
    files = list(ROOT.rglob("*.py"))
    failures = []
    for path in files:
        if ".git" in path.parts or "__pycache__" in path.parts:
            continue
        try:
            ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except SyntaxError as exc:
            failures.append(f"{path.relative_to(ROOT)}:{exc.lineno}: {exc.msg}")
    assert not failures, "\n".join(failures)


def test_find_one_prefers_shape_checkpoint(tmp_path):
    shape = tmp_path / "hunyuan3d-dit-v2-1"
    vae = tmp_path / "hunyuan3d-vae-v2-1"
    shape.mkdir()
    vae.mkdir()
    (shape / "model.fp16.ckpt").write_text("shape")
    (vae / "model.fp16.ckpt").write_text("vae")
    assert _find_one(tmp_path, "model.fp16.ckpt") == shape / "model.fp16.ckpt"


def test_find_one_rejects_ambiguous_matches(tmp_path):
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()
    (tmp_path / "a" / "config.yaml").write_text("a")
    (tmp_path / "b" / "config.yaml").write_text("b")
    with pytest.raises(RuntimeError, match="Multiple"):
        _find_one(tmp_path, "config.yaml")


def test_workspace_path_guard(tmp_path):
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    assert _inside(workspace / "output.glb", workspace)
    assert not _inside(tmp_path / "outside.glb", workspace)


def test_settings_respect_environment(monkeypatch, tmp_path):
    monkeypatch.setenv("RED_AI_WORKSPACE", str(tmp_path / "work"))
    monkeypatch.setenv("BLENDER_EXECUTABLE", "/opt/blender/blender")
    settings = Settings.from_env()
    assert settings.workspace == (tmp_path / "work").resolve()
    assert settings.blender_executable == "/opt/blender/blender"

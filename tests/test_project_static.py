from pathlib import Path
import ast

ROOT = Path(__file__).resolve().parents[1]

def test_python_sources_parse():
    files = list(ROOT.rglob("*.py"))
    assert files, "No Python source files found"
    failures = []
    for path in files:
        if ".git" in path.parts or "__pycache__" in path.parts:
            continue
        try:
            ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except SyntaxError as exc:
            failures.append(f"{path.relative_to(ROOT)}:{exc.lineno}: {exc.msg}")
    assert not failures, "\n".join(failures)

def test_hunyuan_adapter_is_lazy():
    source = (ROOT / "redai" / "hunyuan" / "engine.py").read_text(encoding="utf-8")
    assert "from hy3dshape.pipelines import Hunyuan3DDiTFlowMatchingPipeline" in source
    assert "def generate(" in source
    assert "output_type=\"trimesh\"" in source
    assert "no model weights are downloaded" in source

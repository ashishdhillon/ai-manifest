"""CLI tests for ai-manifest."""
import json

from ai_manifest.cli import main


def test_cli_scan_writes_json_and_cyclonedx(tmp_path):
    proj = tmp_path / "proj"
    proj.mkdir()
    (proj / "requirements.txt").write_text("chromadb==0.5.0\nlanggraph==0.2.0\n", encoding="utf-8")

    json_out = tmp_path / "manifest.json"
    assert main(["scan", str(proj), "--format", "json", "-o", str(json_out)]) == 0
    assert json_out.exists()
    data = json.loads(json_out.read_text(encoding="utf-8"))
    assert len(data["components"]) >= 2

    cdx_out = tmp_path / "bom.cdx.json"
    assert main(["scan", str(proj), "--format", "cyclonedx", "-o", str(cdx_out)]) == 0
    cdx = json.loads(cdx_out.read_text(encoding="utf-8"))
    assert cdx["bomFormat"] == "CycloneDX"


def test_cli_scan_missing_path_exits_2():
    assert main(["scan", "/nonexistent/ai/project"]) == 2


def test_cli_scan_strict_exits_1_on_unpinned_component(tmp_path):
    proj = tmp_path / "unpinned"
    proj.mkdir()
    (proj / "app.py").write_text("import openai\nclient = openai.OpenAI(model='gpt-4o')\n", encoding="utf-8")
    assert main(["scan", str(proj), "--strict"]) == 1

import shutil, pytest, yaml
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
@pytest.fixture
def cfg(tmp_path, monkeypatch):
    src = ROOT / "config/config.yaml"
    if not src.exists():
        src = ROOT / "config/config.example.yaml"
    c = yaml.safe_load(src.read_text())
    c.update(data_dir=str(tmp_path / "data"), reports_dir=str(tmp_path / "reports"), proposals_dir=str(tmp_path / "proposals"), fixtures_dir=str(ROOT / "fixtures"))
    p = tmp_path / "config.yaml"; p.write_text(yaml.safe_dump(c)); monkeypatch.setenv("LIFEOS_CONFIG", str(p))
    monkeypatch.chdir(ROOT); return c

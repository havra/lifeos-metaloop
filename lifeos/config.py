import os, yaml
from pathlib import Path

DEFAULT_CONFIG = Path("config/config.yaml")
EXAMPLE_CONFIG = Path("config/config.example.yaml")

def config_path():
    """LIFEOS_CONFIG, else config/config.yaml, else the shipped config/config.example.yaml."""
    env = os.environ.get("LIFEOS_CONFIG")
    if env:
        return Path(env)
    if not DEFAULT_CONFIG.exists() and EXAMPLE_CONFIG.exists():
        return EXAMPLE_CONFIG
    return DEFAULT_CONFIG

def load(path=None):
    p = Path(path) if path else config_path()
    with open(p) as f:
        return yaml.safe_load(f)

def save(cfg, path=None):
    p = Path(path) if path else config_path()
    if p.name == EXAMPLE_CONFIG.name:
        # The shipped example is read-only: write the real config next to it instead.
        p = p.with_name(DEFAULT_CONFIG.name)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w") as f:
        yaml.safe_dump(cfg, f, sort_keys=False)

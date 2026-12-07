import os, yaml
from pathlib import Path

def config_path():
    return Path(os.environ.get("LIFEOS_CONFIG", "config/config.yaml"))

def load(path=None):
    p = Path(path) if path else config_path()
    with open(p) as f:
        return yaml.safe_load(f)

def save(cfg, path=None):
    p = Path(path) if path else config_path()
    with open(p, "w") as f:
        yaml.safe_dump(cfg, f, sort_keys=False)

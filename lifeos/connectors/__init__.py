"""Pluggable connectors. Each returns a list of Signal dicts.

Signal: {source, id, ts, title, detail, person?, urgency 0-1, impact 0-1, effort 1-5, action}
Real implementations replace FixtureConnector by registering in REGISTRY.
"""
import json
from pathlib import Path
from abc import ABC, abstractmethod

class Connector(ABC):
    name = "base"
    @abstractmethod
    def fetch(self) -> list: ...

class FixtureConnector(Connector):
    def __init__(self, name, fixtures_dir):
        self.name = name
        self.path = Path(fixtures_dir) / f"{name}.json"
    def fetch(self):
        if not self.path.exists():
            return []
        items = json.loads(self.path.read_text())
        for i in items:
            i.setdefault("source", self.name)
        return items

NAMES = ["calendar", "email", "notes", "github", "ai_chats", "calls", "app_usage", "infra"]
REGISTRY = {}  # name -> class(cfg) for live connectors (e.g. GitHubConnector)

def build(cfg):
    out = []
    for n in cfg.get("connectors", NAMES):
        cls = REGISTRY.get(n)
        out.append(cls(cfg) if cls else FixtureConnector(n, cfg["fixtures_dir"]))
    return out

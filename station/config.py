"""Load config.yaml into plain objects."""

from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent


class Cfg:
    """Dot-access wrapper over nested dicts: cfg.station.lat etc."""

    def __init__(self, d):
        self._d = d

    def __getattr__(self, k):
        v = self._d[k]
        return Cfg(v) if isinstance(v, dict) else v

    def get(self, k, default=None):
        v = self._d.get(k, default)
        return Cfg(v) if isinstance(v, dict) else v


def load(path=None):
    path = Path(path) if path else ROOT / "config.yaml"
    with open(path) as f:
        d = yaml.safe_load(f)
    return Cfg(d)


def data_dir(cfg) -> Path:
    p = ROOT / cfg.paths.data
    p.mkdir(parents=True, exist_ok=True)
    return p

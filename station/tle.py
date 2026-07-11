"""TLE handling.

A TLE ("two-line element set") is the standard way to describe a satellite's
orbit: two 69-character lines encoding the orbital elements at a reference
epoch. Everyone gets them from Celestrak. They drift out of date as the
atmosphere drags on the satellite, so we refresh the cache daily —
predictions from week-old TLEs can be minutes off, which matters when your
pass only lasts twelve.
"""

import time
import urllib.request
from pathlib import Path

from skyfield.api import load as sf_load

from .config import data_dir

CELESTRAK = ("https://celestrak.org/NORAD/elements/gp.php"
             "?GROUP=weather&FORMAT=tle")
MAX_AGE_S = 24 * 3600


def tle_path(cfg) -> Path:
    d = data_dir(cfg) / "tle"
    d.mkdir(parents=True, exist_ok=True)
    return d / "weather.tle"


def fetch(cfg, force=False) -> Path:
    """Download the weather-satellite TLE set if the cache is stale."""
    path = tle_path(cfg)
    fresh = path.exists() and (time.time() - path.stat().st_mtime) < MAX_AGE_S
    if fresh and not force:
        return path
    print(f"fetching TLEs from Celestrak -> {path}")
    with urllib.request.urlopen(CELESTRAK, timeout=30) as r:
        path.write_bytes(r.read())
    return path


def load_satellites(cfg):
    """Return {norad_id: EarthSatellite} for the enabled config entries."""
    path = fetch(cfg)
    all_sats = {s.model.satnum: s for s in sf_load.tle_file(str(path))}
    out = {}
    for entry in cfg.satellites:
        if not entry["enabled"]:
            continue
        sat = all_sats.get(entry["norad_id"])
        if sat is None:
            print(f"warning: {entry['name']} (NORAD {entry['norad_id']}) "
                  f"not in Celestrak weather set — skipping")
            continue
        out[entry["norad_id"]] = (sat, entry)
    return out

"""The station daemon: predict -> sleep -> capture -> repeat, forever.

Run in a terminal (`python -m station run`) or under systemd/tmux for a
24/7 station. Ctrl-C between passes is always safe.
"""

import time
from datetime import datetime, timezone

from . import predict
from .capture import capture_pass


def run(cfg):
    print(f"station '{cfg.station.name}' up — Ctrl-C to stop\n")
    while True:
        passes = predict.upcoming(cfg, hours=24)
        nxt = next((p for p in passes
                    if p.aos > datetime.now(timezone.utc)), None)
        if nxt is None:
            print("no passes in 24 h?! retrying in an hour")
            time.sleep(3600)
            continue

        wait = (nxt.aos - datetime.now(timezone.utc)).total_seconds() - 60
        print(f"next: {nxt.sat_name}, peak {nxt.peak_el:.0f}°, "
              f"AOS {nxt.aos:%H:%M:%S} UTC "
              f"(in {int(max(wait, 0)) // 60} min)")
        if wait > 0:
            time.sleep(wait)          # wake 60 s before AOS

        try:
            capture_pass(cfg, nxt)
        except RuntimeError as e:
            print(f"capture failed: {e}")
            time.sleep(60)
        # small cushion so we don't re-trigger on the same pass
        time.sleep(120)

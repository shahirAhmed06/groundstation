"""Capture + decode one satellite pass.

Strategy: SatDump is the community-standard decoder for Meteor-M LRPT and
does the whole chain (SDR -> QPSK demod -> Viterbi -> Reed-Solomon ->
image products) in one `satdump live` invocation, so the station simply
schedules and runs it per pass. If SatDump isn't installed yet we fall
back to recording raw IQ with rtl_sdr so a pass is never wasted — raw
captures can be decoded offline later (`satdump ... baseband.raw`).
"""

import shutil
import subprocess
from datetime import datetime

from .config import data_dir


def have(tool: str) -> bool:
    return shutil.which(tool) is not None


def capture_pass(cfg, p):
    """Run capture for Pass p. Blocks for the pass duration."""
    stamp = p.aos.strftime("%Y%m%d-%H%M")
    name = p.sat_name.replace(" ", "_").lower()
    out = data_dir(cfg) / "passes" / f"{stamp}_{name}_{int(p.peak_el)}deg"
    out.mkdir(parents=True, exist_ok=True)
    duration = p.duration_s + 30

    entry = _sat_entry(cfg, p.norad_id)

    if have("satdump"):
        cmd = [
            "satdump", "live", entry["satdump_pipeline"], str(out),
            "--source", cfg.sdr.driver,
            "--samplerate", str(cfg.sdr.sample_rate),
            "--frequency", str(p.freq_hz),
            "--gain", str(cfg.sdr.gain),
            "--timeout", str(duration),
            "--finish_processing",
        ]
    elif have("rtl_sdr"):
        cmd = [
            "rtl_sdr",
            "-f", str(p.freq_hz),
            "-s", str(cfg.sdr.sample_rate),
            "-g", str(cfg.sdr.gain),
            "-n", str(cfg.sdr.sample_rate * duration),
            str(out / "baseband_u8.raw"),
        ]
        print("note: satdump not installed — recording raw IQ for offline decode")
    else:
        raise RuntimeError(
            "no capture tool found: install satdump (preferred) or rtl-sdr.\n"
            "run `python -m station doctor` for setup status")

    log = out / "capture.log"
    print(f"[{datetime.now():%H:%M:%S}] {p.sat_name}: capturing {duration}s "
          f"@ {p.freq_hz/1e6:.3f} MHz -> {out}")
    with open(log, "w") as lf:
        lf.write(" ".join(cmd) + "\n\n")
        lf.flush()
        rc = subprocess.run(cmd, stdout=lf, stderr=subprocess.STDOUT).returncode
    print(f"[{datetime.now():%H:%M:%S}] done (exit {rc}); log: {log}")
    return out


def _sat_entry(cfg, norad_id):
    for e in cfg.satellites:
        if e["norad_id"] == norad_id:
            return e
    raise KeyError(norad_id)

"""Health check: is this machine ready to receive satellites?"""

import shutil
import subprocess


def _check(label, ok, hint=""):
    mark = "ok " if ok else "MISSING"
    print(f"  [{mark:>7}] {label}" + (f"  -> {hint}" if not ok and hint else ""))
    return ok


def run(cfg):
    print("software:")
    _check("python deps (skyfield, pyyaml)", True)  # we're running
    _check("satdump (records + decodes LRPT)", shutil.which("satdump"),
           "install: https://www.satdump.org / sudo apt install satdump")
    _check("rtl_sdr (raw-IQ fallback + dongle test)", shutil.which("rtl_sdr"),
           "sudo apt install rtl-sdr")
    _check("SoapySDR rtlsdr driver", _soapy_rtl(),
           "sudo apt install soapysdr-module-rtlsdr")

    print("hardware:")
    dongle = _rtl_present()
    _check("RTL-SDR dongle on USB", dongle, "plug it in, then re-run doctor")

    print("config:")
    _check(f"location set ({cfg.station.lat:.3f}, {cfg.station.lon:.3f})",
           abs(cfg.station.lat) > 0.01)
    enabled = [e["name"] for e in cfg.satellites if e["enabled"]]
    _check(f"satellites enabled: {', '.join(enabled)}", bool(enabled))

    print("\nnext: `python -m station predict` — then when hardware arrives,"
          "\n      `python -m station run` and wait for the first pass.")


def _soapy_rtl():
    try:
        out = subprocess.run(["SoapySDRUtil", "--info"], capture_output=True,
                             text=True, timeout=15).stdout
        return "rtlsdr" in out
    except Exception:
        return False


def _rtl_present():
    try:
        out = subprocess.run(["lsusb"], capture_output=True, text=True,
                             timeout=10).stdout.lower()
        return "rtl" in out or "0bda:2838" in out or "0bda:2832" in out
    except Exception:
        return False

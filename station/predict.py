"""Pass prediction.

Weather satellites are in low polar orbits (~820 km up, one lap every ~101
minutes). From any fixed point they are only above the horizon for 8–15
minutes at a time, a few times a day. This module answers: when, exactly,
and how high?

"AOS"/"LOS" = acquisition/loss of signal (rise/set above our threshold).
Peak elevation is the quality metric: an 80° pass goes nearly overhead
(strong signal, long duration); a 20° pass skims the trees.
"""

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from skyfield.api import load as sf_load, wgs84

from .tle import load_satellites

ts = sf_load.timescale(builtin=True)


@dataclass
class Pass:
    sat_name: str
    norad_id: int
    freq_hz: int
    mode: str
    aos: datetime          # UTC
    los: datetime
    peak_time: datetime
    peak_el: float         # degrees
    aos_az: float          # azimuth at AOS, degrees (0=N, 90=E)

    @property
    def duration_s(self) -> int:
        return int((self.los - self.aos).total_seconds())


def upcoming(cfg, hours=24):
    """All passes for enabled satellites in the next `hours`, sorted by AOS."""
    observer = wgs84.latlon(cfg.station.lat, cfg.station.lon,
                            elevation_m=cfg.station.alt_m)
    t0 = ts.now()
    t1 = ts.from_datetime(datetime.now(timezone.utc) + timedelta(hours=hours))
    horizon = cfg.passes.aos_elevation_deg
    min_peak = cfg.passes.min_peak_elevation_deg

    passes = []
    for norad, (sat, entry) in load_satellites(cfg).items():
        times, events = sat.find_events(observer, t0, t1,
                                        altitude_degrees=horizon)
        # events: 0 = rise above threshold, 1 = culminate, 2 = set.
        # Walk rise->culminate->set triples; skip a pass already in progress.
        cur = {}
        for t, ev in zip(times, events):
            if ev == 0:
                cur = {"aos": t}
            elif ev == 1 and "aos" in cur:
                cur["peak"] = t
            elif ev == 2 and "aos" in cur and "peak" in cur:
                topo = (sat - observer)
                alt, _, _ = topo.at(cur["peak"]).altaz()
                _, az, _ = topo.at(cur["aos"]).altaz()
                if alt.degrees >= min_peak:
                    passes.append(Pass(
                        sat_name=entry["name"],
                        norad_id=norad,
                        freq_hz=entry["freq_hz"],
                        mode=entry["mode"],
                        aos=cur["aos"].utc_datetime(),
                        los=t.utc_datetime(),
                        peak_time=cur["peak"].utc_datetime(),
                        peak_el=alt.degrees,
                        aos_az=az.degrees,
                    ))
                cur = {}

    passes.sort(key=lambda p: p.aos)
    return passes


def compass(az: float) -> str:
    dirs = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    return dirs[int((az + 22.5) % 360 // 45)]


def format_table(cfg, passes) -> str:
    tz = ZoneInfo(cfg.station.timezone)
    lines = [f"{'local time':<17}{'satellite':<14}{'peak el':>8}"
             f"{'dur':>7}{'rises':>7}  {'freq':<9}{'mode'}",
             "-" * 68]
    for p in passes:
        local = p.aos.astimezone(tz)
        stars = "***" if p.peak_el >= 60 else (" **" if p.peak_el >= 40 else "  *")
        lines.append(
            f"{local:%a %m-%d %H:%M}   {p.sat_name:<14}"
            f"{p.peak_el:>6.0f}°{stars}"
            f"{p.duration_s // 60:>4}m{p.duration_s % 60:02d}s"
            f"{compass(p.aos_az):>6}  "
            f"{p.freq_hz / 1e6:<8.3f} {p.mode}")
    if not passes:
        lines.append("(no passes above threshold in this window)")
    return "\n".join(lines)

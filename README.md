# groundstation

An automated satellite ground station for East Lansing: predicts passes of
the Meteor-M weather satellites, captures their 137.9 MHz LRPT downlink
with an RTL-SDR, and decodes it into imagery — pictures of Earth taken
minutes earlier, received by an antenna in the yard.

**New here?** `docs/HARDWARE.md` is the shopping list, placement advice and
first-light procedure.

## State of the sky (July 2026)

The NOAA APT satellites — the classic analog 137 MHz birds — were all
decommissioned in 2025. The active imagery targets are **Meteor-M N2-3 and
N2-4** (digital LRPT, QPSK @ 72k, ~137.9 MHz). Frequencies occasionally
move between 137.9/137.1 as operators switch transmitters; `config.yaml`
is where to update them.

## Setup

```sh
python3 -m venv venv
./venv/bin/pip install -r requirements.txt
```

Pass prediction works with nothing but the config file. Capture additionally
needs an RTL-SDR and [SatDump](https://www.satdump.org) — `doctor` reports
what is missing.

## Usage

```sh
./venv/bin/python -m station predict          # upcoming passes
./venv/bin/python -m station next             # just the next one
./venv/bin/python -m station doctor           # readiness check
./venv/bin/python -m station run              # the 24/7 capture daemon
```

Set your own latitude/longitude in `config.yaml` before the predictions mean
anything.

## How it works

```
celestrak TLEs ──▶ predict.py (skyfield) ──▶ scheduler.py sleeps until AOS
                                                    │
data/passes/<time>_<sat>/  ◀── satdump live ◀───────┘
  (decoded images + logs)      (records + demods QPSK → Viterbi → RS → image)
```

- `station/tle.py` — orbital elements, cached daily
- `station/predict.py` — pass prediction (when, how high, which direction)
- `station/capture.py` — one pass: SatDump live decode (raw-IQ fallback)
- `station/scheduler.py` — the forever loop
- `station/doctor.py` — tools/hardware/config readiness report

## Status

- [x] Pass prediction working (verified against live Celestrak data)
- [x] Capture + scheduler code ready (SatDump-based)
- [ ] Hardware: RTL-SDR + 137 MHz antenna (see docs/HARDWARE.md)
- [ ] SatDump installed (needs sudo, day-one task)
- [ ] First decoded image
- [ ] Gallery page, pass notifications, own QPSK demodulator (stretch)

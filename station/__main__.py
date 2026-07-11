"""CLI:  python -m station <command>

  predict [--hours N]   table of upcoming passes over the station
  next                  just the next pass
  fetch-tle             force-refresh orbital elements from Celestrak
  run                   the daemon: capture every pass, forever
  doctor                readiness check (tools, hardware, config)
"""

import argparse

from . import config as config_mod


def main():
    ap = argparse.ArgumentParser(prog="station")
    ap.add_argument("--config", default=None)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("predict")
    p.add_argument("--hours", type=int, default=24)
    sub.add_parser("next")
    sub.add_parser("fetch-tle")
    sub.add_parser("run")
    sub.add_parser("doctor")
    args = ap.parse_args()

    cfg = config_mod.load(args.config)

    if args.cmd == "predict":
        from . import predict
        passes = predict.upcoming(cfg, hours=args.hours)
        print(predict.format_table(cfg, passes))
    elif args.cmd == "next":
        from . import predict
        passes = predict.upcoming(cfg, hours=48)
        print(predict.format_table(cfg, passes[:1]))
    elif args.cmd == "fetch-tle":
        from . import tle
        tle.fetch(cfg, force=True)
    elif args.cmd == "run":
        from . import scheduler
        scheduler.run(cfg)
    elif args.cmd == "doctor":
        from . import doctor
        doctor.run(cfg)


if __name__ == "__main__":
    main()

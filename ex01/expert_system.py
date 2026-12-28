#!/usr/bin/env python3
"""Simple rule-based expert system to regulate indoor temperature from stdin."""

import sys

DEFAULT_MIN_TEMP = 18.0
DEFAULT_MAX_TEMP = 22.0
AC_RAMP_STEP = 0.5
AC_MAX_STEP = 2.5
PASSIVE_DRIFT = 0.25


def parse_thresholds(argv):
    args = argv[1:]
    if len(args) == 0:
        return DEFAULT_MIN_TEMP, DEFAULT_MAX_TEMP
    if len(args) == 1:
        try:
            target = float(args[0])
        except ValueError:
            print("Error: threshold must be a number.", file=sys.stderr)
            sys.exit(1)
        return target - 1.0, target + 1.0
    if len(args) == 2:
        try:
            low = float(args[0])
            high = float(args[1])
        except ValueError:
            print("Error: min and max thresholds must be numbers.", file=sys.stderr)
            sys.exit(1)
        if low > high:
            low, high = high, low
        return low, high

    print(
        "Usage: python expert_system.py [min_temp max_temp]\n"
        "Example: python environment.py spring | python expert_system.py 13.0 15.0",
        file=sys.stderr,
    )
    sys.exit(1)


def apply_passive_drift(indoor, ext):
    diff = ext - indoor
    if abs(diff) > 10.0:
        # Extreme external spikes or drops affect the house faster.
        return indoor + 0.25 * diff
    if diff > 0:
        return indoor + min(PASSIVE_DRIFT, diff)
    if diff < 0:
        return indoor - min(PASSIVE_DRIFT, -diff)
    return indoor


def main():
    min_temp, max_temp = parse_thresholds(sys.argv)
    target_mid = (min_temp + max_temp) / 2.0

    indoor = None
    heat_step = 0.0
    cool_step = 0.0

    try:
        for raw_line in sys.stdin:
            text = raw_line.strip()
            if not text:
                continue
            try:
                ext = float(text)
            except ValueError:
                print(f"Warning: ignoring invalid temperature '{text}'.", file=sys.stderr)
                continue

            if indoor is None:
                indoor = ext
            else:
                indoor = apply_passive_drift(indoor, ext)

            if indoor < min_temp:
                action = "heating"
                heat_step = min(heat_step + AC_RAMP_STEP, AC_MAX_STEP)
                cool_step = 0.0
                # Clamp step slightly so indoor settles smoothly inside the band.
                needed = max(AC_RAMP_STEP, target_mid - indoor + AC_RAMP_STEP)
                indoor += min(heat_step, needed)
            elif indoor > max_temp:
                action = "cooling"
                cool_step = min(cool_step + AC_RAMP_STEP, AC_MAX_STEP)
                heat_step = 0.0
                needed = max(AC_RAMP_STEP, indoor - target_mid + AC_RAMP_STEP)
                indoor -= min(cool_step, needed)
            else:
                action = "nothing"
                heat_step = 0.0
                cool_step = 0.0

            print(f"{ext} - {action} - {round(indoor, 2)}", flush=True)
    except (KeyboardInterrupt, BrokenPipeError):
        return 0


if __name__ == "__main__":
    sys.exit(main())

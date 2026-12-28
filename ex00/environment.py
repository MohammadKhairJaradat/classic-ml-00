#!/usr/bin/env python3
"""Simulate daily outside temperature variations based on the chosen season."""

import math
import random
import sys
import time

SEASONS = {
    "spring": (11.5, 4.5),
    "1": (11.5, 4.5),
    "summer": (27.0, 7.0),
    "2": (27.0, 7.0),
    "autumn": (13.0, 5.0),
    "fall": (13.0, 5.0),
    "3": (13.0, 5.0),
    "winter": (2.0, 5.0),
    "4": (2.0, 5.0),
}

SLICES_PER_DAY = 48  # 30-minute intervals -> 48 seconds per full day loop


def parse_args(argv):
    season_key = None
    delay = 1.0
    i = 1
    while i < len(argv):
        arg = argv[i]
        if arg == "--delay":
            if i + 1 >= len(argv):
                print("Error: --delay requires a numeric value.", file=sys.stderr)
                sys.exit(1)
            try:
                delay = float(argv[i + 1])
                if delay < 0:
                    raise ValueError
            except ValueError:
                print("Error: --delay must be a non-negative number.", file=sys.stderr)
                sys.exit(1)
            i += 2
        elif season_key is None:
            season_key = arg.strip().lower()
            i += 1
        else:
            print(f"Error: Unexpected argument '{arg}'.", file=sys.stderr)
            sys.exit(1)

    if season_key is None:
        print(
            "Error: Please specify a season as a parameter.\n"
            "Usage: python environment.py <spring|summer|autumn|winter|1|2|3|4>",
            file=sys.stderr,
        )
        sys.exit(1)

    if season_key not in SEASONS:
        print(
            f"Error: Unknown season '{season_key}'.\n"
            "Valid seasons: spring (1), summer (2), autumn/fall (3), winter (4).",
            file=sys.stderr,
        )
        sys.exit(1)

    return SEASONS[season_key], delay


def main():
    (mean_temp, amplitude), delay = parse_args(sys.argv)
    step = 0
    day_offset = 0.0

    try:
        while True:
            slot = step % SLICES_PER_DAY
            if step > 0 and slot == 0:
                # Slight day-to-day drift so consecutive cycles feel natural.
                day_offset = max(-2.0, min(2.0, day_offset + random.uniform(-0.75, 0.75)))

            # Cosine curve starts at the coolest point (morning) and peaks midday.
            wave = -math.cos(2.0 * math.pi * slot / SLICES_PER_DAY)
            noise = random.uniform(-0.4, 0.4)
            temp = mean_temp + amplitude * wave + day_offset + noise
            rounded_temp = round(temp * 4) / 4

            print(f"{rounded_temp}", flush=True)
            step += 1
            if delay > 0:
                time.sleep(delay)
    except (KeyboardInterrupt, BrokenPipeError):
        return 0


if __name__ == "__main__":
    sys.exit(main())

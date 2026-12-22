# SPDX-License-Identifier: GPL-3.0-only
"""Build a portable, synthetic two-answer table from the Study 3k pairs."""

import json

from contact import readings
from eight_press import PILOT, TABLE
from minimum_press import pairs
from press_bounds import COUNT_SCALE, ERROR, check

UNIT = 10**6


def example():
    frames = sorted({*PILOT, *(i for plan in TABLE["plans"] for i in plan[0])})
    cases = []
    old = readings(2)
    for j, pair in enumerate(pairs(), 1):
        for answer, model in zip(("step", "rise"), pair, strict=True):
            wave = check(model, old)
            # Round to a millionth of a count using integers. One extra unit
            # covers half a unit of rounding plus the waveform enclosure.
            values = [(wave[i]*UNIT+COUNT_SCALE//2)//COUNT_SCALE for i in frames]
            if any(abs(wave[i]*UNIT-x*COUNT_SCALE)+ERROR*UNIT > COUNT_SCALE
                   for i, x in zip(frames, values, strict=True)):
                raise ValueError("inadequate rounding allowance")
            cases.append([f"{answer}-{j}", answer, values])
    return {"columns": list(map(str, frames)), "errors": [7*UNIT+1]*len(frames),
            "pilot": list(map(str, PILOT)), "weights": [-11, 10],
            "cuts": [10*UNIT*q for q in TABLE["cuts"]],
            "plans": [list(map(str, plan[0])) for plan in TABLE["plans"]],
            "cases": cases}


if __name__ == "__main__":
    print(json.dumps(example(), separators=(",", ":")))

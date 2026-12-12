#!/usr/bin/env python3
"""Generate a review request bound to exact E5 power-simulation inputs.

This helper never emits an active authorization token or status.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

import power_simulation as simulation


def authorization_request(config_path: Path) -> dict:
    return {
        "authorization": "E5_POWER_SIMULATION_AUTHORIZATION_REQUEST",
        "status": "REQUESTED",
        **simulation._build_run_binding(config_path),
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    payload = authorization_request(args.config)
    args.output.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

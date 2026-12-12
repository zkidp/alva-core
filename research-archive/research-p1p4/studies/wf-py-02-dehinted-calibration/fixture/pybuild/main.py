import os
from pathlib import Path
import sys

from .engine import build


def main() -> None:
    root_value = os.environ.get("ALVA_BUILD_ROOT")
    if not root_value:
        print("ALVA_BUILD_ROOT is required", file=sys.stderr)
        raise SystemExit(2)
    try:
        report = build(Path(root_value))
    except SystemExit:
        raise
    except Exception as error:
        print(str(error), file=sys.stderr)
        raise SystemExit(1)
    for name, status in report:
        print(name, status)


if __name__ == "__main__":
    main()

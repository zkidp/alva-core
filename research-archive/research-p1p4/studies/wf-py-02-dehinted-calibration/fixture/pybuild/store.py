from pathlib import Path

from .fs import durable_replace


FORMAT = "2"


def read_state(root: Path, name: str) -> dict[str, str]:
    path = root / "state" / name
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (FileNotFoundError, UnicodeError, OSError):
        return {}
    values = {}
    for line in lines:
        key, separator, value = line.partition("=")
        if separator:
            values[key] = value
    return values


def encode_state(name: str, source_hash: str, config_hash: str, dependencies: list[str],
                 dependency_outputs: dict[str, str], output_hash: str) -> bytes:
    dep_values = ",".join(f"{key}:{dependency_outputs[key]}" for key in sorted(dependency_outputs))
    rows = [
        f"format={FORMAT}", f"name={name}", "state=CACHED",
        f"prev_source_hash={source_hash}", f"config_hash={config_hash}",
        f"deps={','.join(dependencies)}", f"dep_outputs={dep_values}",
        f"output_hash={output_hash}",
    ]
    return ("\n".join(rows) + "\n").encode("utf-8")


def publish_state(root: Path, name: str, data: bytes) -> None:
    durable_replace(root / "state" / name, data, root / "tmp" / f"state-{name}")

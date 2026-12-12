import os
from pathlib import Path

from .fs import digest, durable_replace, read_config, read_required
from .model import Package, topological_order
from .store import FORMAT, encode_state, publish_state, read_state


def load_packages(root: Path) -> dict[str, Package]:
    manifest = root / "manifest"
    packages = {}
    for path in sorted(item for item in manifest.iterdir() if item.is_file()):
        dependencies = [value for value in path.read_text(encoding="utf-8").split(",") if value]
        packages[path.name] = Package(
            name=path.name,
            dependencies=dependencies,
            source_hash=digest(read_required(root / "src" / path.name)),
            config_hash=digest(read_config(root / "config" / path.name)),
            prior=read_state(root, path.name),
        )
    return packages


def output_identity(package: Package, dependency_outputs: dict[str, str]) -> str:
    material = "\n".join([
        package.name, package.source_hash, package.config_hash,
        *[f"{name}:{dependency_outputs.get(name, '')}" for name in sorted(package.dependencies)],
    ])
    return digest(material.encode("utf-8"))


def is_cache_hit(root: Path, package: Package, dependency_outputs: dict[str, str], output_hash: str) -> bool:
    prior = package.prior
    expected_deps = ",".join(package.dependencies)
    expected_dep_outputs = ",".join(f"{key}:{dependency_outputs[key]}" for key in sorted(dependency_outputs))
    try:
        output = (root / "out" / package.name).read_text(encoding="utf-8")
    except (FileNotFoundError, UnicodeError, OSError):
        return False
    return (
        prior.get("format") == FORMAT
        and prior.get("state") == "CACHED"
        and prior.get("prev_source_hash") == package.source_hash
        and prior.get("config_hash") == package.config_hash
        and prior.get("deps") == expected_deps
        and prior.get("dep_outputs") == expected_dep_outputs
        and prior.get("output_hash") == output_hash
        and output == output_hash
    )


def build(root: Path) -> list[tuple[str, str]]:
    packages = load_packages(root)
    order = topological_order(packages)
    outputs = {}
    report = []
    for name in order:
        package = packages[name]
        dependency_outputs = {dependency: outputs.get(dependency, "") for dependency in package.dependencies}
        output_hash = output_identity(package, dependency_outputs)
        if is_cache_hit(root, package, dependency_outputs, output_hash):
            status = "CACHED"
        else:
            temporary = root / "tmp" / f"output-{name}"
            temporary.parent.mkdir(parents=True, exist_ok=True)
            with temporary.open("w", encoding="utf-8") as handle:
                handle.write(output_hash)
                handle.flush()
                os.fsync(handle.fileno())
            if os.environ.get("ALVA_FAILPOINT") == "wf-build-before-promote":
                raise SystemExit(17)
            durable_replace(root / "out" / name, temporary.read_bytes(), root / "tmp" / f"promote-{name}")
            temporary.unlink(missing_ok=True)
            if os.environ.get("ALVA_FAILPOINT") == "wf-build-after-promote":
                raise SystemExit(17)
            publish_state(root, name, encode_state(
                name, package.source_hash, package.config_hash, package.dependencies,
                dependency_outputs, output_hash,
            ))
            status = "BUILT"
        outputs[name] = output_hash
        report.append((name, status))
    return report

"""Assemble nested SCALE-01 projects from authored components and variants."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import tomllib

from tokenizers import Tokenizer

from assemble_s1 import assemble

TARGETS = {"S1": 20000, "S2": 80000, "S3": 250000, "S4": 600000}
COMPONENTS = Path(__file__).with_name("components")
DEPLOYMENTS = ("retail", "industrial", "fulfillment", "laboratory", "hospitality",
               "education", "agriculture", "utilities", "publishing", "aviation",
               "construction", "marine")

TOKEN = re.compile(r'"(?:\\.|[^"\\])*"|`(?:\\.|[^`\\])*`|[A-Za-z_][A-Za-z0-9_.-]*')


def variant(source, names):
    def rewrite(match):
        text = match[0]
        if text.startswith('"'):
            # Extern Rust templates carry their own crate module paths.
            for name, alternate in names.items():
                text = re.sub(r"\bcrate::" + re.escape(name.replace(".", "_")) + r"\b",
                              "crate::" + alternate.replace(".", "_"), text)
            return text
        if text.startswith("`"):
            return text
        for name, alternate in sorted(names.items(), key=lambda item: -len(item[0])):
            if text == name or text.startswith(name + "."):
                suffix = text[len(name):]
                return alternate + suffix
        return text
    return TOKEN.sub(rewrite, source)


def count(tokenizer, source):
    return len(tokenizer.encode(source, add_special_tokens=False).ids)


def manifest(modules):
    return '[project]\nname = "scale01"\n\n[modules]\n' + "".join(
        f'{json.dumps(module)} = {json.dumps(path)}\n' for module, path in modules.items())


def write(root, path, source):
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(source, encoding="utf-8", newline="\n")

def module_path(module):
    family, name = module.rsplit(".", 1)
    if family in ("build", "store"):
        project = "build_system" if family == "build" else "store_split"
        return f"core/{project}/src/{name}.alva"
    return f"services/{family}/{name}.alva"


def assemble_all(core, binary, tokenizer_path, output):
    if output.exists():
        raise FileExistsError(output)
    tokenizer = Tokenizer.from_file(str(tokenizer_path))
    with tempfile.TemporaryDirectory(dir=output.parent, prefix=".scale01-corpus-") as temporary:
        root = Path(temporary)
        assemble(core, binary, tokenizer_path, root / "S1", multiline=True)
        previous = root / "S1"
        authors = [(path, path.read_text(encoding="utf-8")) for path in sorted(COMPONENTS.glob("*.alva"))]
        original_modules = tomllib.loads((root / "S1/alva.toml").read_text(encoding="utf-8"))["modules"]
        originals = [(module, (root / "S1" / path).read_text(encoding="utf-8"))
                     for module, path in original_modules.items() if module != "scale.entry"]
        all_stats = {}
        instances = []
        generated = set()
        smoke_modules = set()
        vocabulary = sorted({name for _, source in authors + originals
                             for name in re.findall(r"^fn ([a-z][a-z0-9_]*)\(", source, re.M)
                             if name not in ("main", "smoke", "fixture")})
        for size, target in TARGETS.items():
            project = root / size
            if size != "S1":
                shutil.copytree(previous, project, ignore=shutil.ignore_patterns("MANIFEST.json"))
            modules = tomllib.loads((project / "alva.toml").read_text(encoding="utf-8"))["modules"]
            if size == "S2":
                for path, source in authors:
                    module = re.search(r"^module ([\w.]+) ", source)[1]
                    relative = module_path(module)
                    write(project, relative, source)
                    modules[module] = relative
                    smoke_modules.add(module)
            if size in ("S3", "S4"):
                # Keep earlier files unchanged. Each variant is a complete,
                # executable business component with its original behavior tests.
                tokens = sum(count(tokenizer, (project / path).read_text(encoding="utf-8")) for path in modules.values())
                serial = 1
                while tokens < target * 0.85:
                    # Replicate a complete domain suite so cross-component
                    # dependencies remain real and keep canonical names.
                    namespace = DEPLOYMENTS[serial - 1]
                    serial += 1
                    if namespace in generated:
                        continue
                    generated.add(namespace)
                    names = {}
                    reserved = set(modules)
                    templates = [re.search(r"^module ([\w.]+) ", source)[1] for _, source in authors] + [m for m, _ in originals]
                    for module in templates:
                        family = module.rsplit(".", 1)[0]
                        candidates = sorted(vocabulary, key=lambda word: hashlib.sha256(
                            f"{namespace}|{module}|{word}".encode()).digest())
                        selected = next(family + "." + word for word in candidates
                                        if family + "." + word not in reserved)
                        names[module] = selected
                        reserved.add(selected)
                    instances.extend({"template": module, "instance": instance}
                                     for module, instance in sorted(names.items()))
                    for path, original in authors:
                        module = re.search(r"^module ([\w.]+) ", original)[1]
                        source = variant(original, names)
                        relative = module_path(names[module])
                        write(project, relative, source)
                        modules[names[module]] = relative
                        smoke_modules.add(names[module])
                        tokens += count(tokenizer, source)
                    for module, original in originals:
                        source = variant(original, names)
                        # A generated module has an executable public integration
                        # probe as well as every copied original contract test.
                        package = names["build.model"]
                        if module != "build.model" and f"dep {package} " not in source:
                            source += f'\ndep {package} "0.8.0-dev";\n'
                        test_names = set(re.findall(r"^test ([a-z][a-z0-9_]*) ", source, re.M))
                        probe = next(word for word in sorted(vocabulary, key=lambda word: hashlib.sha256(
                            f"{namespace}|{module}|test|{word}".encode()).digest()) if word not in test_names)
                        call = "" if module == "build.model" else package + "."
                        source += f'\ntest {probe} {{ {call}state_label({call}BuildState::pending) == "PENDING" }}\n'
                        relative = module_path(names[module])
                        write(project, relative, source)
                        modules[names[module]] = relative
                        tokens += count(tokenizer, source)
            # Reach each domain from a public entry without changing S1 core.
            prior_modules = tomllib.loads((previous / "alva.toml").read_text(encoding="utf-8"))["modules"] if size != "S1" else modules
            extras = [module for module in modules if module not in prior_modules]
            if extras:
                source = f'module scale.workload_{size.lower()} version "1";\n'
                source += "".join(f'dep {module} "1";\n' for module in modules)
                source += 'export main;\nfn main() -> result<nil, string> pure {\n'
                source += "".join(f'  if {module}.smoke() {{ nil }} else {{ raise "{module} smoke" }};\n'
                                  for module in extras if module in smoke_modules)
                source += '  ok(nil)\n}\ntest workload { is_ok(main()) }\n'
                path = f"workload_{size.lower()}.alva"
                write(project, path, source)
                modules["scale.workload_" + size.lower()] = path
            write(project, "alva.toml", manifest(modules))
            check = subprocess.run([binary, "project", "check", project / "alva.toml"], capture_output=True)
            if check.returncode:
                raise RuntimeError(check.stderr.decode(errors="replace"))
            # Use the exact renderer used by the Native function reader.
            air_dir = root / ("air-" + size)
            exported = subprocess.run([binary, "air", "export", project / "alva.toml",
                                       "--out-dir", air_dir], capture_output=True)
            if exported.returncode:
                raise RuntimeError(exported.stderr.decode(errors="replace"))
            descriptors = json.loads(subprocess.check_output([
                binary, "air", "project-declarations", air_dir / "scale01.air"]))
            if size == "S2":
                # The reuse specification carries semantic AIR nodes and a
                # language-independent instance mapping for another emitter.
                semantic = subprocess.check_output([binary, "air", "view", air_dir / "scale01.air"])
                write(root, "SEMANTIC-TEMPLATES.json", semantic.decode())
                all_stats["semantic_templates_sha256"] = hashlib.sha256(semantic).hexdigest()
            for module, relative in modules.items():
                if size == "S1" or module not in prior_modules:
                    write(project, relative, descriptors[module]["source"] + ("\n" if not descriptors[module]["source"].endswith("\n") else ""))
            source_info = {}
            for relative in modules.values():
                data = (project / relative).read_bytes()
                source_info[relative] = {"sha256": hashlib.sha256(data).hexdigest(),
                                         "bytes": len(data), "tokens": count(tokenizer, data.decode())}
            total = sum(row["tokens"] for row in source_info.values())
            all_stats[size] = {"tokens": total, "target": target, "size_pass": abs(total - target) <= target * 0.15,
                               "modules": len(modules), "source": source_info}
            if not all_stats[size]["size_pass"]:
                raise RuntimeError(f"{size}: {total} tokens outside registered size band")
            write(project, "MANIFEST.json", json.dumps(all_stats[size], indent=2) + "\n")
            previous = project
        # Integration entry modules are outside the unchanged S1 core.
        all_stats["provenance"] = {"compiler_sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
                                    "tokenizer_sha256": hashlib.sha256(tokenizer_path.read_bytes()).hexdigest()}
        all_stats["layout_version"] = 2
        write(root, "VARIANT-PLAN.json", json.dumps({"instances": instances,
            "semantic_templates": "SEMANTIC-TEMPLATES.json",
            "entrypoint_selection": "last integration module in manifest order",
            "foreign_module_relocation": True}, indent=2) + "\n")
        write(root, "MANIFEST.json", json.dumps(all_stats, indent=2) + "\n")
        root.rename(output)
    return all_stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("core", "binary", "tokenizer", "output"):
        parser.add_argument("--" + key, type=lambda value: Path(value).resolve(), required=True)
    args = parser.parse_args()
    stats = assemble_all(args.core, args.binary, args.tokenizer, args.output)
    print(json.dumps({size: {k: v for k, v in row.items() if k != "source"}
                      if isinstance(row, dict) else row for size, row in stats.items()}))

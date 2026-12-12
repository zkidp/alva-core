"""Lossless representation adapter for the pinned upstream SWE-bench renderer.

Compact starts from the NORMAL RENDERED TEXT, not hidden raw output fields.
The inverse recovers every normal byte, including warning advice and whitespace
inside retained command output. Unknown shapes use a lossless opaque fallback.
"""
import json
import re
from jinja2 import StrictUndefined, Template

RC = re.compile(r"<returncode>(-?\d+)</returncode>\n")

def normal(output, template):
    return Template(template, undefined=StrictUndefined).render(output=output)

def parse_normal(text):
    # Use only an unambiguous top-level prefix. If exception strings contain
    # delimiter-like text, preserve the original instead of guessing boundaries.
    exception = None
    rest = text
    if rest.startswith("<exception>"):
        delimiter = "</exception>\n"
        if rest.count(delimiter) != 1:
            return {"normal_text": text}
        exception, rest = rest[len("<exception>"):].split(delimiter, 1)
    m = RC.match(rest)
    if not m:
        return {"normal_text": text}
    rc, body = m.group(1), rest[m.end():]
    if body.startswith("<output>\n") and body.endswith("</output>"):
        return {"returncode":rc,"exception":exception,"output":body[9:-9]}
    # Keep the default long-output warning verbatim, including its advice.
    if body.startswith("<warning>\n"):
        delim = "\n</warning><output_head>\n"
        if delim in body:
            warning, body2 = body[10:].split(delim,1)
            head = body2[:5000]
            mid = body2[5000:]
            m2 = re.match(r"\n</output_head>\n<elided_chars>\n(\d+) characters elided\n</elided_chars>\n<output_tail>\n",mid)
            if m2 and mid[m2.end():].endswith("\n</output_tail>"):
                tail = mid[m2.end():-15]
                if len(head)==len(tail)==5000:
                    return {"returncode":rc,"exception":exception,"warning":warning,"head":head,"elided_characters":int(m2.group(1)),"tail":tail}
    return {"normal_text":text}

def restore_normal(atoms):
    if "normal_text" in atoms:
        return atoms["normal_text"]
    prefix = "" if atoms["exception"] is None else "<exception>"+atoms["exception"]+"</exception>\n"
    prefix += "<returncode>"+atoms["returncode"]+"</returncode>\n"
    if "output" in atoms:
        return prefix+"<output>\n"+atoms["output"]+"</output>"
    return (prefix+"<warning>\n"+atoms["warning"]+"\n</warning><output_head>\n"+atoms["head"]+
            "\n</output_head>\n<elided_chars>\n"+str(atoms["elided_characters"])+" characters elided\n</elided_chars>\n<output_tail>\n"+atoms["tail"]+"\n</output_tail>")

def compact_from_normal(text):
    atoms = parse_normal(text)
    if restore_normal(atoms) != text:
        raise ValueError("TRANSFER_TREATMENT_NOT_INFORMATION_EQUIVALENT")
    return json.dumps(atoms,ensure_ascii=False,separators=(",",":"))

def parse_compact(text):
    atoms = json.loads(text)
    original = restore_normal(atoms)
    if parse_normal(original) != atoms:
        raise ValueError("NON_CANONICAL_COMPACT_OBSERVATION")
    return atoms

def render(output, template, arm):
    n = normal(output,template)
    c = compact_from_normal(n)
    if parse_normal(n)!=parse_compact(c) or restore_normal(parse_compact(c))!=n:
        raise ValueError("TRANSFER_TREATMENT_NOT_INFORMATION_EQUIVALENT")
    if arm not in ("Normal","Compact"):
        raise ValueError("UNKNOWN_ARM")
    return (n if arm=="Normal" else c), parse_normal(n)

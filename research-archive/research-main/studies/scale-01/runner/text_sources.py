"""Text-side operations on an immutable project source snapshot."""
from dataclasses import dataclass
import re
from pathlib import PurePosixPath

from plain_reply import Page, code_page, source_fragment


@dataclass(frozen=True)
class Replacement:
    path: str
    old: str
    new: str


class TextSources:
    def __init__(self, files: dict[str, bytes]):
        self.files = {}
        for path, data in sorted(files.items()):
            relative = PurePosixPath(path)
            if relative.is_absolute() or ".." in relative.parts or "\\" in path:
                raise ValueError("Source path must be project-relative")
            self.files[path] = data.decode("utf-8")

    def list_files(self, offset=0):
        return code_page("project-files", "\n".join(self.files), offset)

    def read_lines(self, path, start, count, offset=0):
        if type(start) is not int or type(count) is not int or not 1 <= start or not 1 <= count <= 120:
            raise ValueError("Invalid line range")
        lines = self.files[path].splitlines(keepends=True)
        return code_page(f"{path}:{start}", "".join(lines[start - 1:start - 1 + count]), offset)

    def search(self, pattern, offset=0, *, wall_seconds=120):
        from regex_search import search
        if not isinstance(pattern, str) or not 0 < len(pattern.encode()) <= 256:
            raise ValueError("Invalid regex length")
        if type(offset) is not int or offset < 0:
            raise ValueError("Invalid continuation offset")
        return search(self.files, pattern, offset, wall_seconds)

    def _search(self, pattern, offset):
        if not 0 < len(pattern.encode()) <= 256:
            raise ValueError("Invalid regex length")
        regex = re.compile(pattern)
        matches = []
        ranges = []
        position = 0
        for path, text in self.files.items():
            for line_no, line in enumerate(text.splitlines(), 1):
                if regex.search(line):
                    prefix = f"{path}:{line_no}: "
                    rendered = prefix + line
                    ranges.append((position + len(prefix.encode()), position + len(rendered.encode())))
                    matches.append(rendered)
                    position += len(rendered.encode()) + 1
        text = "\n".join(matches)
        page = code_page("project-search", text, offset)
        return Page(page.text, page.next_offset, page.code,
                    source_fragment(text, ranges, offset, len(page.code.encode())))

    def replace(self, edits, authorized_paths):
        draft = self.files.copy()
        for edit in edits:
            if edit.path not in authorized_paths or not edit.path.endswith(".alva"):
                raise ValueError("Edit outside authorized source")
            if not edit.old or draft[edit.path].count(edit.old) != 1:
                raise ValueError("Expected exactly one matching source fragment")
            draft[edit.path] = draft[edit.path].replace(edit.old, edit.new, 1)
        return {path: text.encode("utf-8") for path, text in draft.items()}

"""T1 navigation backed by compiler AST locations across the entire project."""
import json
from pathlib import Path
import tempfile

from plain_reply import code_page
from shared_pipeline import CompilerDrafts
from text_sources import TextSources


class Navigation:
    def __init__(self, files, binary):
        compiler = CompilerDrafts(binary)
        with tempfile.TemporaryDirectory(prefix="scale01-navigation-") as tmp:
            root = Path(tmp)
            for name, data in TextSources(files).files.items():
                target = root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data.encode())
            self.index = json.loads(compiler._run("air", "project-index", root / "alva.toml"))

    def definitions(self, symbol, offset=0):
        rows = (row for row in self.index["definitions"] if row["symbol"] == symbol)
        return code_page(f"definition {symbol}", "\n".join(map(self._definition, rows)), offset)

    def references(self, symbol, kind, offset=0):
        if kind not in ("function", "type"):
            raise ValueError("Reference kind must be function or type")
        rows = (row for row in self.index["references"] if row["symbol"] == symbol and row["kind"] == kind)
        return code_page(f"references {symbol}", "\n".join(
            f'{row["path"]}:{row["line"]}:{row["column"]} {row["owner"]}' for row in rows), offset)

    def outline(self, module, offset=0):
        rows = (row for row in self.index["definitions"] if row["module"] == module)
        return code_page(f"outline {module}", "\n".join(map(self._definition, rows)), offset)

    @staticmethod
    def _definition(row):
        return f'{row["path"]}:{row["line"]}:{row["column"]} {row["kind"]} {row["symbol"]}'

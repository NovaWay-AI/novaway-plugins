"""Create a new editable document from JSON in the current workspace."""
from contextlib import contextmanager
import json
import os
import sys
import shutil
from tempfile import TemporaryDirectory
from pathlib import Path

if hasattr(os.path, "isreserved"):
    reserved = os.path.isreserved
else:
    from pathlib import PureWindowsPath

    def reserved(name):
        return PureWindowsPath(name).is_reserved()

from excel_engine import create
from office_native import ppt_create, word_create


def workspace_file(value):
    path = Path(value).resolve()
    path.relative_to(Path.cwd().resolve())
    return path


@contextmanager
def publish(output):
    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as directory:
        stage = Path(directory) / output.name
        yield stage
        with stage.open("rb") as source_file, output.open("xb") as final:
            try:
                shutil.copyfileobj(source_file, final)
                final.flush()
            except OSError:
                final.close()
                output.unlink(missing_ok=True)
                raise


def render(data, stage):
    kind = stage.suffix.lower()
    if kind == ".docx" and data.get("sections"):
        from docx import Document
        word_create(stage, data["title"], data["sections"])
        result = Document(stage)
        if result.paragraphs[0].text != data["title"]:
            raise ValueError("Word title mismatch")
        tables = [b["table"] for _, b in data["sections"] if isinstance(b, dict) and b.get("table")]
        if len(result.tables) != len(tables):
            raise ValueError("Word table count mismatch")
        for table, rows in zip(result.tables, tables):
            if [[c.text for c in row.cells] for row in table.rows] != [["" if v is None else str(v) for v in row] for row in rows]:
                raise ValueError("Word table content mismatch")
        summary = {"paragraphs": len(result.paragraphs), "tables": len(result.tables)}
    elif kind == ".xlsx" and data.get("sheets"):
        from openpyxl import load_workbook
        create(stage, data["sheets"])
        result = load_workbook(stage, read_only=True)
        try:
            if result.sheetnames != list(data["sheets"]):
                raise ValueError("Worksheet names changed")
            formulas = 0
            for sheet in result:
                rows = data["sheets"][sheet.title]
                if sheet.max_row != len(rows):
                    raise ValueError("Worksheet row count mismatch")
                for actual, expected in zip(sheet.rows, rows):
                    for cell, value in zip(actual, expected):
                        if isinstance(value, dict):
                            if cell.data_type != "f" or cell.value != value["formula"]:
                                raise ValueError("Formula mismatch")
                            formulas += 1
                        elif cell.data_type == "f" or cell.value != (None if value == "" else value):
                            raise ValueError("Excel data mismatch")
            summary = {"formulas": formulas, "rows": {s.title: s.max_row for s in result}, "recalculated": False}
        finally:
            result.close()
    elif kind == ".pptx" and data.get("slides"):
        from pptx import Presentation
        ppt_create(stage, data["title"], data["slides"])
        result = Presentation(stage)
        if len(result.slides) != len(data["slides"]):
            raise ValueError("Slide count mismatch")
        from io import BytesIO
        from openpyxl import load_workbook
        charts = 0
        for slide, item in zip(result.slides, data["slides"]):
            if not item.get("chart"):
                continue
            chart, = [shape.chart for shape in slide.shapes if shape.has_chart]
            book = load_workbook(BytesIO(chart.part.chart_workbook.xlsx_part.blob), read_only=True)
            try:
                spec = item["chart"]
                series = list(spec["series"].values())
                expected = list(zip(spec["categories"], *series))
                rows = list(book.active.values)
                if rows[1:] != expected or list(rows[0][1:]) != list(spec["series"]):
                    raise ValueError("Embedded chart workbook mismatch")
                if [list(s.values) for s in chart.series] != series:
                    raise ValueError("Chart cache mismatch")
                charts += 1
            finally:
                book.close()
        summary = {"charts": charts, "slides": len(result.slides), "visual_review": False}
    else:
        raise ValueError("Expected .docx sections, .xlsx sheets or .pptx slides")
    return summary


def main(source, destination):
    data = json.loads(workspace_file(source).read_text(encoding="utf-8-sig"))
    output = workspace_file(destination)
    if "files" not in data:
        with publish(output) as stage:
            summary = render(data, stage)
        print(json.dumps({"file": output.relative_to(Path.cwd().resolve()).as_posix(), **summary}))
        return

    files = data["files"]
    if not isinstance(files, dict) or not files or output.exists():
        raise ValueError("Expected files object and a new output directory")
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as temp:
        folder = Path(temp) / "delivery"
        folder.mkdir()
        results = []
        for name, spec in files.items():
            if not name or any(c in name for c in "/\\:") or reserved(name):
                raise ValueError("Expected plain output filenames")
            stage = folder / name
            if stage.exists():
                raise FileExistsError(name)
            summary = render(spec, stage)
            results.append({"file": (output / name).relative_to(Path.cwd().resolve()).as_posix(), **summary})
        # Reserve the directory exclusively after all formats pass validation.
        if sys.platform == "win32":
            folder.rename(output)
            print(json.dumps({"files": results}))
            return
        output.mkdir()
        for stage in folder.iterdir():
            with stage.open("rb") as src, (output / stage.name).open("xb") as dst:
                shutil.copyfileobj(src, dst)
    print(json.dumps({"files": results}))


if __name__ == "__main__":
    main(*sys.argv[1:])

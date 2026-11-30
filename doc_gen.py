import csv
import sys
from pathlib import Path

import keysight.ads.de as de
from keysight.ads.de import db_uu as db

# generates a csv file with hierarchy library->cells->views->params
#
# ADS hierarchy: workspace -> library -> cell -> view
#   - cell-level "parameters" are the component's item definition (cell.model_def),
#     e.g. ads_rflib:R has R, Temp, Tnom, ... This is what you see in the
#     component's edit dialog.
#   - cell-level design variables (VAR-block style, read_design_variables)
#   - views are just containers (schematic, symbol, layout, ...). For schematic
#     views in *writable* libraries we also open the design and dump each
#     instance's parameter values (opening every built-in schematic is slow).
#
# usage: python doc_gen.py [project_dir] [output.csv]

PROJECT_NAME = "impedence_matching"
CUR_DIR = Path.cwd()
PROJECT_DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else CUR_DIR / PROJECT_NAME
OUTPUT_CSV = Path(sys.argv[2]) if len(sys.argv) > 2 else PROJECT_DIR / "outputs" / "library_dump.csv"

FIELDS = ["library", "cell", "view", "view_type", "kind", "name", "value", "label", "unit"]


def safe(fn, default=""):
    """Many ADS properties throw for odd cells; don't let one kill the whole dump."""
    try:
        v = fn()
        return default if v is None else v
    except Exception:
        return default


def enum_str(e):
    return getattr(e, "value", str(e)) if e is not None else ""


def param_item_str(item):
    """ParamItemString -> its string; ParamItemConst (dropdown-style) -> its form name."""
    if item is None:
        return ""
    v = safe(lambda: item.value, None)
    if isinstance(v, str):
        return v
    return safe(lambda: item.form_name) or str(item)


def cell_rows(lib, cell):
    base = {"library": lib.name, "cell": cell.name, "view": "", "view_type": ""}

    model_def = safe(lambda: cell.model_def, None)
    if model_def is not None:
        for p in safe(lambda: model_def.parameters, []):
            yield base | {
                "kind": "cell_param",
                "name": p.name,
                "value": param_item_str(safe(lambda: p.default_value, None)),
                "label": safe(lambda: p.label),
                "unit": enum_str(safe(lambda: p.unit_type, None)),
            }

    for name, value in safe(lambda: cell.read_design_variables(), []):
        yield base | {"kind": "design_var", "name": name, "value": value, "label": "", "unit": ""}


def view_rows(lib, cell, view, dump_instances):
    base = {
        "library": lib.name,
        "cell": cell.name,
        "view": view.name,
        "view_type": safe(lambda: view.view_type_name),
    }
    # always emit one row per view so views with no params still show up
    yield base | {"kind": "view", "name": "", "value": "", "label": "", "unit": ""}

    if not (dump_instances and safe(lambda: view.is_schematic_view, False)):
        return

    design = safe(lambda: db.open_design(f"{lib.name}:{cell.name}:{view.name}"), None)
    if design is None:
        return
    for inst in design.instances:
        comp = safe(lambda: f"{inst.library_name}:{inst.cell_name}")
        for p in safe(lambda: inst.parameters, []):
            yield base | {
                "kind": "instance_param",
                "name": f"{inst.name}.{p.name}",
                "value": str(safe(lambda: p.value)),
                "label": comp,
                "unit": "",
            }


def main():
    if not PROJECT_DIR.exists():
        sys.exit(f"workspace not found: {PROJECT_DIR}")

    workspace = de.open_workspace(PROJECT_DIR)
    writable = safe(lambda: workspace.writable_library_names, set())

    OUTPUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_CSV, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()

        for lib in sorted(workspace.libraries, key=lambda l: l.name):
            cells = sorted(safe(lambda: lib.cells, []), key=lambda c: c.name)
            print(f"{lib.name}: {len(cells)} cells")
            for cell in cells:
                writer.writerows(cell_rows(lib, cell))
                for view in sorted(safe(lambda: cell.views, []), key=lambda v: v.name):
                    writer.writerows(view_rows(lib, cell, view, lib.name in writable))

    print(f"wrote {OUTPUT_CSV}")


if __name__ == "__main__":
    main()

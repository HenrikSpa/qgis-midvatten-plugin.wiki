"""Fieldlogger import dialog, opened with the tutorial CSV pre-selected.

FieldloggerImport.show() opens its own file-select dialog synchronously
while building the GUI (parameter rows included), so
midvatten_utils.select_files is monkeypatched (like settings.py patches
addDockWidget) to return the tutorial file without a native file picker.
No import is started, so the tutorial DB is untouched.
"""
from midvatten.tools.utils import midvatten_utils

FIGURES = ["import_fieldlogger_dialog"]

FIELDLOGGER_PATH = "/wiki/tutorial_data/build/fieldlogger/fieldlogger_tutorial.csv"


def scene(ctx):
    original_select_files = midvatten_utils.select_files
    midvatten_utils.select_files = lambda *a, **kw: [FIELDLOGGER_PATH]
    try:
        dlg = ctx.open_action("import_fieldlogger")
    finally:
        midvatten_utils.select_files = original_select_files

    ctx.wait(500)
    ctx.grab(dlg, "import_fieldlogger_dialog")

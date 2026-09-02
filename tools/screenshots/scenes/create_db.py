"""Create-a-new-database dialog, captured while its modal exec() loop runs."""
FIGURES = ["getting_started_new_db_dialog"]


def scene(ctx):
    ctx.grab_modal("getting_started_new_db_dialog")
    ctx.open_action("new_db")

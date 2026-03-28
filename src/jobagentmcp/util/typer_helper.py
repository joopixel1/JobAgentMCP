import click
import typer

from jobagentmcp.util import helper


def typer_non_empty(ctx: click.Context, param: click.Parameter, value: str) -> str:
    try:
        helper.non_empty(value)
    except ValueError as err:
        raise typer.BadParameter("Value cannot be empty") from err
    return value

import typer

from jobagentmcp.command.block import app as block_app
from jobagentmcp.command.fetch import app as fetch_app
from jobagentmcp.dependency import bootstrap_dependencies

app = typer.Typer(help="JobAgentMCP - AI-powered CLI job agent", no_args_is_help=True)

app.add_typer(fetch_app, name="fetch")
app.add_typer(block_app, name="block")


@app.callback()
def main(ctx: typer.Context) -> None:
    """
    Initialize shared dependencies for the CLI.
    """
    ctx.obj = bootstrap_dependencies()

import sys
import asyncio
import click
from gaze.utils.config import ConfigLoader
from gaze.core.state import AutonomousExecutionEngine
from gaze.tui.layout import TerminalMonitorDashboard
from rich.live import Live

@click.group(invoke_without_command=True)
@click.option("--gui", is_flag=True, help="Launch the high-performance desktop graphical dashboard interface module.")
@click.pass_context
def main(ctx, gui: bool):
    """
    👁️ GAZE: Fully autonomous localized AI execution engine with Git and GitHub tracking hooks.
    """
    if gui or (ctx.invoked_subcommand is None and "--gui" in sys.argv):
        from gaze.gui.app import main as run_gui_app
        run_gui_app()
        sys.exit(0)
    elif ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())
        sys.exit(0)

@main.command()
@click.option("--objective", "-o", required=True, help="The target text programming objective for the agent.")
@click.option("--repo", "-r", default=None, help="Optional GitHub repository target slug formatted as 'owner/repository'.")
def autonomous(objective: str, repo: str):
    """
    Launches the autonomous core engine utilizing interactive TUI terminal layouts.
    """
    config = ConfigLoader.load()
    if not config.api_key:
        click.secho("Error: GAZE_API_KEY environment setting parameters are currently unconfigured.", fg="red", bold=True)
        sys.exit(1)

    tui = TerminalMonitorDashboard(objective)
    
    def handle_engine_logs(cat: str, msg: str):
        tui.update_state(cat, msg)

    engine = AutonomousExecutionEngine(config, handle_engine_logs)
    
    with Live(tui.layout, refresh_per_second=4, screen=True):
        try:
            asyncio.run(engine.execute_mission(objective, repo))
        except KeyboardInterrupt:
            pass

if __name__ == "__main__":
    main()

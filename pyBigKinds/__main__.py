"""CLI entry point: ``pybigkinds app`` (or ``python -m pyBigKinds app``)."""
import argparse
import sys
import threading
import webbrowser


def main(argv=None):
    """Runs the Dash app for `pybigkinds app`; returns a process exit code."""
    parser = argparse.ArgumentParser(prog="pybigkinds")
    commands = parser.add_subparsers(dest="command", required=True)
    app_parser = commands.add_parser("app", help="run the no-code web app")
    app_parser.add_argument("--port", type=int, default=8050)
    args = parser.parse_args(argv)

    try:
        import dash  # noqa: F401  pylint: disable=C0415,W0611
        import dash_ag_grid  # noqa: F401  pylint: disable=C0415,W0611
    except ImportError:
        print("the app requires the 'app' extra: pip install 'pyBigKinds[app]'", file=sys.stderr)
        return 1
    from .app import app  # pylint: disable=C0415

    opener = threading.Timer(1, webbrowser.open, [f"http://127.0.0.1:{args.port}"])
    opener.daemon = True
    opener.start()
    app.run(host="127.0.0.1", port=args.port)
    return 0


if __name__ == "__main__":
    sys.exit(main())

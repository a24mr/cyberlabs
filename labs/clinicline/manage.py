"""Run or reset the ClinicLine lab."""

import argparse
import socket
import sys

from clinicline import DEFAULT_DATA_DIR, create_app
from clinicline.seed import reset_database

# Fixed on purpose: this application is vulnerable and must stay on this computer.
HOST = "127.0.0.1"


def run(port):
    from waitress import serve

    with socket.socket() as probe:
        if probe.connect_ex((HOST, port)) == 0:
            sys.exit(f"Port {port} is already in use. Try: lab start --port {port + 1}")
    print(f"ClinicLine is running at http://{HOST}:{port}")
    print(f"Mission board: http://{HOST}:{port}/lab")
    print("Press Ctrl+C to stop.", flush=True)
    serve(create_app(), host=HOST, port=port, threads=4, ident=None)


def reset():
    DEFAULT_DATA_DIR.mkdir(parents=True, exist_ok=True)
    reset_database(DEFAULT_DATA_DIR / "clinicline.db")
    print("Lab reset. Accounts, bookings, and progress were cleared, and new flags were generated.")


def main():
    parser = argparse.ArgumentParser(prog="lab", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    start = commands.add_parser("start", help="start the lab on this computer")
    start.add_argument("--port", type=int, default=5080)
    commands.add_parser("reset", help="restore the original data and generate new flags")
    args = parser.parse_args()
    if args.command == "start":
        run(args.port)
    else:
        reset()


if __name__ == "__main__":
    main()

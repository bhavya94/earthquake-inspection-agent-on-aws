"""`quake-desk`: the one command. Each concept the repo adds becomes a subcommand here."""

import argparse


def main() -> None:
    parser = argparse.ArgumentParser(prog="quake-desk", description="An earthquake inspection desk, one concept at a time.")
    parser.parse_args()
    parser.print_help()

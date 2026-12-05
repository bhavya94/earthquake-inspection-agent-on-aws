"""`quake-desk`: the one command. Each concept the repo adds becomes a subcommand here."""

import argparse
import logging
import os

import boto3

from quake_desk.model import DEFAULT_MODEL_ID, PRICES_PER_MILLION, ask, cost
from quake_desk.quakes import find_quakes

# Each log line starts with the ms since the program started, then the module that wrote it.
LOG_FORMAT = "%(relativeCreated)7.0fms  %(name)-16s  %(message)s"


def _ask(args: argparse.Namespace) -> None:
    model_id = os.environ.get("QUAKE_DESK_MODEL_ID", DEFAULT_MODEL_ID)
    input_price, output_price = PRICES_PER_MILLION[model_id]  # before the call: no price, no call
    # Region and credentials come from the standard AWS settings, such as AWS_PROFILE and AWS_REGION.
    reply = ask(boto3.client("bedrock-runtime"), model_id, args.prompt)
    input_cost = cost(reply.input_tokens, input_price)
    output_cost = cost(reply.output_tokens, output_price)
    print(f"\n{reply.text}\n")
    print(f"input tokens:  {reply.input_tokens} × ${input_price} per million = ${input_cost:.8f}")
    print(f"output tokens: {reply.output_tokens} × ${output_price} per million = ${output_cost:.8f}")
    print(f"cost:          ${input_cost:.8f} + ${output_cost:.8f} = ${input_cost + output_cost:.8f}")


def _quakes(args: argparse.Namespace) -> None:
    print()
    for quake in find_quakes(args.min_magnitude, args.limit):
        print(f"{quake['id']}  M{quake['magnitude']}  {quake['time_utc']}  {quake['place']}")


def main() -> None:
    parser = argparse.ArgumentParser(prog="quake-desk", description="An earthquake inspection desk, one concept at a time.")
    commands = parser.add_subparsers(dest="command", title="commands")
    asker = commands.add_parser("ask", help="send one prompt to a model on Amazon Bedrock; show the tokens and the cost")
    asker.add_argument("prompt", help="what to ask the model")
    asker.set_defaults(run=_ask)
    quakes = commands.add_parser("quakes", help="list the largest earthquakes in the snapshot; no model call")
    quakes.add_argument("--min-magnitude", type=float, default=6.0, help="the smallest magnitude to list (default 6.0)")
    quakes.add_argument("--limit", type=int, default=10, help="list at most this many (default 10)")
    quakes.set_defaults(run=_quakes)
    args = parser.parse_args()
    if args.command is None:
        parser.print_help()
        return
    # Only this package narrates. boto3's own logs stay at warnings and errors.
    logging.basicConfig(level=logging.WARNING, format=LOG_FORMAT)
    logging.getLogger("quake_desk").setLevel(logging.INFO)
    args.run(args)

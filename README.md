# earthquake-inspection-agent-on-aws

An agent for an earthquake inspection desk, built on AWS one concept per pull request. Each concept is a small
command that you can run, with a test.

## The inspection desk

After a strong earthquake, the owner of many sites must check them for damage. A site can be a bridge, an office
or a plant. An inspection desk is the team that finds the sites close to the earthquake and opens an inspection
ticket for each one.

The agent in this repo works that desk. You ask it questions in plain English:
1. "Which earthquakes of magnitude 6 or more are in the data?" It looks them up and lists them.
2. "Which of our sites are within 100 km of the first one?" It measures the distance to each site.
3. "Open an inspection for that site." It asks you for a yes first. Then it opens one ticket.
4. "Will Tokyo have an earthquake next week?" It refuses, because nobody can predict earthquakes. It offers the
   past records instead.

The earthquakes are real. They come from the public feed of the US Geological Survey (USGS). The sites are
invented for this repo. Code can compute every correct answer, so we can check the agent's answers without
opinion.

## The plan

Each pull request adds one piece:
1. The structure: the package, the `quake-desk` command, the tests and the CI.
2. One call to a model on Amazon Bedrock, with its token counts and its cost.
3. A snapshot of real earthquakes, and the first tool, `find_quakes`.
4. The agent loop, written by hand: the model asks for a tool, the code runs it, and the result goes back.
5. The same loop on the Strands Agents library.
6. The invented list of sites, and a tool that finds the sites near an earthquake.
7. An inspection ticket that opens only after a yes, and the refusal to predict.
8. A gold set: 30 questions with answers that code can check.
9. A model that grades the refusals, checked against labels from a person.
10. A trace of one request, read from end to end.
11. The agent on Amazon Bedrock AgentCore Runtime, in the cloud.
12. A release gate: one command that fails when a score drops.

## Run it

Needs [uv](https://docs.astral.sh/uv/). It installs Python 3.12 if you don't have it.

```console
uv sync
uv run pytest
uv run quake-desk --help
```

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

The tests need no AWS account. Only the commands that call a model do.

## One call to a model

Amazon Bedrock is an AWS service that runs large language models for you. You send text to a model through an
API, and the model sends text back. You pay for each token. A token is a piece of a word. The tokens that you
send are input tokens, and the tokens in the reply are output tokens. Output tokens cost more.

`quake-desk ask` sends one prompt through Bedrock's `converse` API. It prints the reply, the two token counts and
the cost. It needs an AWS account with access to Amazon Bedrock. Set `AWS_PROFILE` to your AWS profile, with the
Region `us-east-2` (US East, Ohio) in the profile or in `AWS_REGION`.

```console
$ AWS_PROFILE=your-profile uv run quake-desk ask "What does the magnitude of an earthquake measure? Answer in one sentence."
    158ms  quake_desk.model  converse: one user message to us.amazon.nova-2-lite-v1:0, at most 200 tokens back
   1693ms  quake_desk.model  converse: stop reason end_turn after 1253 ms; 60 tokens in, 25 tokens out

The magnitude of an earthquake measures the amount of energy released during the seismic event, indicating its size and intensity.

input tokens:  60 × $0.33 per million = $0.00001980
output tokens: 25 × $2.75 per million = $0.00006875
cost:          $0.00001980 + $0.00006875 = $0.00008855
```

- The cost of each part is its tokens × its price per million tokens. The cost of the call is the sum of the two
  parts. This call cost less than a hundredth of a cent.
- The model is Amazon Nova 2 Lite. Its ID starts with `us.`, so Bedrock may run the call in any US Region. You
  still pay the price of the Region that you call from.
- The prices are in one table in `src/quake_desk/model.py`, with their source and the date we read them. The
  table holds the prices for calls from `us-east-2`.
- The setting `QUAKE_DESK_MODEL_ID` picks another model. Add its prices to the table first. Without them, the
  command stops before it calls the model.

## Real earthquakes and the first tool

`data/quakes.csv` is a snapshot of real earthquakes: the 489 earthquakes of magnitude 4.5 or more from
2026-11-01 to 2026-12-01 (UTC). Each row is one earthquake, with the columns
`id, time_utc, magnitude, place, latitude, longitude, depth_km`.

The source is the USGS feed
[Magnitude 4.5+ Earthquakes, Past Month](https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_month.geojson).
We took the snapshot from the feed that USGS generated on 2026-12-01 at 02:31 UTC. The USGS
[copyrights and credits page](https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits)
says: "USGS-authored or produced data and information are considered to be in the U.S. Public Domain."
Credit: U.S. Geological Survey.

The repo keeps this one snapshot, so the counts here and in the tests stay the same. To take a new one, run
`uv run python scripts/fetch_snapshot.py`.

A tool is a normal function that the model may ask the code to run. The model never reads the file. It can only
ask for a call, such as `find_quakes(6.0, 5)`. Then the code runs the function and sends the result back to the
model. Here no model takes part yet. `find_quakes` is a plain loop over the rows: it keeps the earthquakes of
the magnitude or more, and it puts the largest first.

```console
$ uv run quake-desk quakes --min-magnitude 6 --limit 5
    143ms  quake_desk.quakes  find_quakes: 14 earthquakes of magnitude 6.0 or more in the snapshot
    143ms  quake_desk.quakes  find_quakes: returning the 5 largest

us6000uee5  M7.4  2026-11-30T03:07:41Z  295 km ESE of Attu Station, Alaska
us6000uei4  M6.8  2026-11-30T13:36:01Z  4 km ESE of Nueva Palestina, Mexico
us6000ucij  M6.8  2026-11-21T09:42:09Z  105 km NE of Lospalos, Timor Leste
us6000ue3p  M6.7  2026-11-28T13:15:07Z  62 km NNW of Yelizovo, Russia
us6000ucfm  M6.7  2026-11-21T00:09:21Z  7 km ENE of Carhuamayo, Peru
```

The snapshot has 14 earthquakes of magnitude 6 or more. You can count them a second way, without Python:

```console
$ awk -F, 'NR > 1 && $3 >= 6' data/quakes.csv | wc -l
      14
```

`-F,` splits each line at the commas, and `NR > 1` skips the header. A place can hold a comma, but it comes after
the magnitude. So the third field is always the magnitude.

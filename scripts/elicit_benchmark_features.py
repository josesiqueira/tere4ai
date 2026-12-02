"""Elicit system_features for the benchmark's free-text scenarios (paid).

@implements: DEC-13, DEC-18
@grounded_by: REF-17

Checkpointed per item; resume by re-running. An inference backend overload is
waited out under the terminal policy; a stop or an inference backend refusal keeps the
checkpoint and prints the command that resumes it (spec F D-F30). Every
checkpoint entry and the output name the model declaration they were
elicited under (`models`, spec F D-F29), and a rerun over entries of another
declaration is refused. Writes eval/gold/benchmark_features.json with
provenance llm_elicited so ablation summaries can separate authored from
elicited features.

B10: the run serves the build load_active reads from the directory
served_build.resolve_served names (DEC-29: TERE4AI_DUMP_DIR when pinned, else
the newest published build of TERE4AI_BUILDS_DIR, else data/graph_dumps, as
the facade and the MCP server do) and
renders the prompt over it once before the first item (render_prompt; a
provision that does not resolve refuses the run before any model call).
Each item is elicited with elicit(); every checkpoint entry carries its
quotes, dropped facts and prompt record, and the output names the prompt
once (the run is on one build) beside quotes_by_item, dropped_by_item and
the unchanged features_by_item. A rerun over entries of another prompt
version, template or build is refused, as one under other models is.

B164 (spec F D-F30 as amended 2026-10-12): --max-in-flight (default 8)
scenarios are elicited at once; the checkpoint lines are written and the items
printed in the benchmark's order, and the output lists the items in that order
(ruling R16), so a run at 8 writes the files a run at 1 writes; the output names
the setting (max_in_flight).

--max-usd (required) is the ceiling of this run's spend, at the list prices of
config/model_prices.json over the usage the inference backend reports: before
a scenario's call starts, the run stops when the spend so far plus a reserve
for the calls in flight (the dearest finished call times --max-in-flight)
would pass the ceiling; the checkpoint is kept and the exit code is 6. The
spend of an earlier, stopped run is not in a rerun's count. --dry-run prints
the priced plan and makes no model call.

B193 (thesis plan sdd/2026-12-02-B193-fable-elicitation, rulings R1 to R8):
--elicitor-model names a Claude model declared in config/model_parameters.json
(an anthropic row) and priced in config/model_prices.json with its cache
prices; the run elicits with AnthropicGenerator, built from that row and
ANTHROPIC_API_KEY, a comparison set beside the facts of record, never the
facts of record. Without the option the run is the one above, unchanged.
With it: the output defaults to
eval/gold/benchmark_features_<benchmark>_<prompt version>_<model>.json, the
benchmark part being the --benchmark file's stem without _payload ("full" for
the full payload), with its checkpoint beside it (R7, fix round 1 F5); an --out
whose name does not hold the model id, and an output that exists with no
checkpoint beside it (a finished run), are refused before any call (F2);
--max-in-flight above 1 is refused, since R4's cache premise and the client's
ceiling need one call at a time (F1); every entry and the output name the
model declaration of the model that elicited (elicitor_public_dict); the spend
counts the cache writes and reads at their prices and the attempts that failed
(F3); the client refuses, before every request it sends, a request whose worst
case would bring the spend past --max-usd, which stops the run as the ceiling
does (F1); a refusal or a reply cut by max_tokens is recorded on its item
(stop) with no facts, beside the note of an unparseable first attempt, the run
going on to the next item (R5, F6), and the output lists them in
stops_by_item and every item's notes in notes_by_item; --dry-run prices the
plan by R8 (2.92 characters per token, the visible reply of 1,100 tokens over
1 - r for the judge's reasoning shares, and the input as one cache write and
reads beside the case where no call reads the cache) and builds no client.
"""

from __future__ import annotations

import argparse
import json
import shlex
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from tere4ai import parallel_calls  # noqa: E402
from tere4ai.elicit_features import elicit, render_prompt  # noqa: E402
from tere4ai.elicit_features.elicitor import (  # noqa: E402
    DEFAULT_PROMPT_VERSION,
    SNAPSHOTS_DIR,
)
from tere4ai.elicit_features.provisions import ProvisionUnresolved  # noqa: E402
from tere4ai.eval import harness  # noqa: E402
from tere4ai.extract_norms.model_clients import (  # noqa: E402
    CHARS_PER_TOKEN_ANTHROPIC,
    GENERATOR_MAX_TOKENS,
    REQUEST_FRAMING_TOKENS,
    TERMINAL_POLICY,
    AnthropicGenerator,
    InferenceBackendRefused,
    InferenceBackendUnavailable,
    OpenAIGenerator,
    ReplyNotUsable,
    request_worst_case_usd,
    usage_snapshot,
)
from tere4ai.graph_store.publication import load_active  # noqa: E402
from tere4ai.graph_store.served_build import resolve_served  # noqa: E402
from tere4ai.judge.config import (  # noqa: E402
    ConfigurationError,
    ModelConfigError,
    anthropic_api_key,
    elicitor_public_dict,
    load_elicitor_parameters,
    load_model_config,
    load_model_prices,
    missing_cache_prices,
)
from tere4ai.parallel_calls import run_in_flight  # noqa: E402
from tere4ai.rejudge.cost import CostStop, usage_cost, usd  # noqa: E402

DEFAULT_OUT = ROOT / "eval" / "gold" / "benchmark_features.json"
# B10: the prompt record's fields a resumed entry must share with the run:
# the version and template (the instrument) and the build it was rendered
# over (graph_version, rendered_sha256), so the output's one record is true
# of every item
PROMPT_RESUME_KEYS = ("version", "template_sha256", "rendered_sha256", "graph_version")
# --dry-run: characters per token of the plan's input count, and the reply
# size (reasoning included) it assumes per call; docs/benchmark_cost_estimate.md
# holds the measured ratio and the band
DRY_RUN_CHARS_PER_TOKEN = 4.0
DRY_RUN_OUTPUT_TOKENS_PER_CALL = 1100
# B193 (plan R8), --dry-run with --elicitor-model: characters per token of an
# anthropic model, chars_per_token_anthropic of scripts/estimate_benchmark_cost.py
# (measured on Opus 5, whose tokenizer Fable 5.2 shares), and the judge's
# reasoning shares r of billed output of docs/benchmark_cost_estimate.md (low
# 0.446 measured at the API default, central 0.82 and high 0.90; none measured
# on Fable 5.2); billed output per call = the visible reply / (1 - r)
DRY_RUN_CHARS_PER_TOKEN_ANTHROPIC = CHARS_PER_TOKEN_ANTHROPIC
DRY_RUN_REASONING_SHARES = (("low", 0.446), ("central", 0.82), ("high", 0.90))


def _elicitor_out(benchmark: Path, prompt_version: str, model: str) -> Path:
    """B193 (plan R7, fix round 1 F5): the output a run with --elicitor-model
    writes when --out is not given, named after the benchmark file (its stem
    without _payload: "full" for data/snapshots/benchmark/full_payload.json,
    "benchmark_sample" for the frozen sample), the prompt version and the model."""
    part = benchmark.stem.removesuffix("_payload")
    return DEFAULT_OUT.with_name(f"benchmark_features_{part}_{prompt_version}_{model}.json")


def _anthropic_dry_run(system: str, texts: list[str], price: dict, model: str, prompt_version: str,
                       graph_version: str, max_usd: float) -> None:
    """B193 (plan R8): the priced plan of a run with --elicitor-model."""
    calls = len(texts)
    system_tokens = int(round(len(system) / DRY_RUN_CHARS_PER_TOKEN_ANTHROPIC))
    user_tokens = int(round(sum(len(t) for t in texts) / DRY_RUN_CHARS_PER_TOKEN_ANTHROPIC))
    reads = max(calls - 1, 0)
    cached = {"input_tokens": user_tokens,
              "cache_creation_input_tokens": system_tokens if calls else 0,
              "cache_read_input_tokens": system_tokens * reads}
    missed = {"input_tokens": user_tokens, "cache_creation_input_tokens": system_tokens * calls}
    print(f"dry run, no model call made: {calls} calls to {model} (prompt {prompt_version}, build {graph_version})")
    print(f"  input at {DRY_RUN_CHARS_PER_TOKEN_ANTHROPIC} characters per token: the system prompt about "
          f"{system_tokens} tokens per call, the scenarios about {user_tokens} tokens in all at "
          f"{price['input']} USD per million")
    print(f"  cache read by every call after the first: 1 write of {system_tokens} tokens at "
          f"{price['cache_write_5m']} USD per million and {reads} reads at {price['cache_read']} USD per million "
          f"(one call at a time, --max-in-flight 1)")
    print(f"  no call reads the cache: {calls} writes of {system_tokens} tokens at {price['cache_write_5m']} USD "
          "per million")
    for name, share in DRY_RUN_REASONING_SHARES:
        billed = int(round(DRY_RUN_OUTPUT_TOKENS_PER_CALL / (1 - share))) * calls
        output = {"output_tokens": billed}
        with_cache = usage_cost({**cached, **output}, price)
        without = usage_cost({**missed, **output}, price)
        print(f"  reasoning share {name} {share} (not measured on {model}): {billed} output tokens "
              f"({DRY_RUN_OUTPUT_TOKENS_PER_CALL} visible per call / (1 - {share})) at {price['output']} USD per "
              f"million: about {usd(with_cache)} USD with the cache read, {usd(without)} USD with no call reading it")
    # fix round 2 (G1): the reserve the client's ceiling holds before each request,
    # an upper bound, beside the estimate above
    reserve = max((request_worst_case_usd(system, t, price, GENERATOR_MAX_TOKENS) for t in texts), default=0.0)
    print(f"  the ceiling holds per request at most {usd(reserve)} USD before it is sent (its input as UTF-8 bytes "
          f"plus {REQUEST_FRAMING_TOKENS} tokens at {price['cache_write_5m']} USD per million, "
          f"{GENERATOR_MAX_TOKENS} output tokens at {price['output']} USD per million)")
    print(f"  ceiling {usd(max_usd)} USD")


def _max_usd(text: str) -> float:
    """The argparse type of --max-usd: a positive amount in USD."""
    try:
        value = float(text)
    except ValueError:
        value = 0.0
    if not value > 0:
        raise argparse.ArgumentTypeError(f"{text!r} is not a positive amount in USD")
    return value


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--benchmark", type=Path, default=harness.BENCHMARK_SAMPLE_PATH,
        help="benchmark payload (default: the frozen 32+15 sample)",
    )
    parser.add_argument("--out", type=Path, default=None,
                        help="the output (default eval/gold/benchmark_features.json; with --elicitor-model "
                             "eval/gold/benchmark_features_<benchmark>_<prompt version>_<model>.json, <benchmark> "
                             "the --benchmark file's stem without _payload)")
    parser.add_argument(
        "--prompt-version", default=DEFAULT_PROMPT_VERSION,
        help="elicitor prompt version, recorded in the output (default: the elicitor's own)",
    )
    parser.add_argument("--elicitor-model", default=None,
                        help="a Claude model declared in config/model_parameters.json that elicits in place of the "
                             "generator of record, for a comparison set (B193); needs --max-in-flight 1 and an "
                             "--out whose name holds the model id, and never writes over a finished output")
    parser.add_argument("--max-usd", type=_max_usd, required=True,
                        help="ceiling of this run's spend in USD at list price; the run stops before passing it")
    parser.add_argument("--dry-run", action="store_true",
                        help="print the priced plan and make no model call")
    parallel_calls.add_max_in_flight_argument(parser)
    args = parser.parse_args(argv)
    run_argv = list(sys.argv[1:] if argv is None else argv)
    elicitor = args.elicitor_model
    OUT = args.out or (DEFAULT_OUT if elicitor is None else _elicitor_out(args.benchmark, args.prompt_version,
                                                                         elicitor))
    CKPT = OUT.with_suffix(".checkpoint.jsonl")
    if elicitor is not None:
        # B193 fix round 1: one call at a time (the cache premise and the client's
        # ceiling, F1), and an output that can never be another run's facts (F2)
        if args.max_in_flight > 1:
            print("refusing to elicit: --elicitor-model runs one call at a time; pass --max-in-flight 1; "
                  "no model call made")
            return 2
        if elicitor not in OUT.name:
            print(f"refusing to elicit: the output {OUT.name} does not name the elicitor model {elicitor!r}; "
                  "no model call made")
            return 2
        if OUT.exists() and not CKPT.exists():
            print(f"refusing to elicit: {OUT.name} exists and has no checkpoint beside it (a finished run); move it "
                  "away to elicit again; no model call made")
            return 2

    items = [
        i
        for i in harness.load_benchmark_items(args.benchmark)
        if i.get("kind") == "classification" and not i.get("system_features")
    ]
    print(f"scenarios needing elicitation: {len(items)}")

    done: dict[str, dict] = {}
    if CKPT.exists():
        for line in CKPT.read_text(encoding="utf-8").splitlines():
            e = json.loads(line)
            done[e["item_id"]] = e
        print(f"resume: {len(done)} already elicited")

    if elicitor is None:
        cfg = load_model_config()
        # spec F D-F29: the entries and the output name the declaration, so the
        # cache never mixes items elicited under two (a missing one differs too)
        models = cfg.as_public_dict()
        elicitor_name = cfg.generator_model
    else:
        # B193: the named model's own row, never the generator's; the
        # configuration of the generator of record is not read
        try:
            declared = load_elicitor_parameters(elicitor)
        except ConfigurationError as exc:
            print(f"refusing to elicit: {exc}; no model call made")
            return 2
        models = elicitor_public_dict(declared)
        elicitor_name = elicitor
    if any((e.get("models") or {}).get("model_parameters_sha256") != models["model_parameters_sha256"]
           for e in done.values()):
        print(f"refusing to resume {CKPT.name}: an elicited item was run under different models: "
              "model_parameters_sha256; restore the row in config/model_parameters.json to resume it, or move "
              "the checkpoint away to start again")
        return 2
    # B10: the build is loaded and the prompt rendered before any client is
    # built, so a build or a provision that does not resolve costs nothing
    resolution = resolve_served()
    if resolution.error:
        print(f"refusing to elicit: no build is served: {resolution.error}")
        return 2
    loaded = load_active(resolution.dump_dir)
    if loaded.dump is None:
        print(f"refusing to elicit: no build is served: {loaded.error}")
        return 2
    dump = loaded.dump
    prices = load_model_prices()
    if elicitor_name not in prices:
        role = "generator" if elicitor is None else "elicitor"
        print(f"refusing to elicit: config/model_prices.json has no price row for the {role} model "
              f"{elicitor_name!r}, so the spend cannot be known; no model call made")
        return 2
    price = prices[elicitor_name]
    if elicitor is not None and missing_cache_prices(price):
        # B193 (R3): the client sends cache_control, so the cache prices are needed
        print(f"refusing to elicit: config/model_prices.json gives the elicitor model {elicitor_name!r} no "
              f"{' and no '.join(missing_cache_prices(price))} price, so the spend cannot be known; "
              "no model call made")
        return 2
    try:
        system, prompt = render_prompt(dump, SNAPSHOTS_DIR, args.prompt_version)
    except ProvisionUnresolved as exc:
        print(f"refusing to elicit: definition {exc.node_id} does not resolve in {exc.build}: {exc.reason}; "
              "no model call made")
        return 2
    differing = sorted({k for e in done.values() for k in PROMPT_RESUME_KEYS
                        if (e.get("prompt") or {}).get(k) != prompt[k]})
    if differing:
        print(f"refusing to resume {CKPT.name}: an elicited item was run under a different prompt: "
              f"{', '.join(differing)}; rerun with the prompt version and the build the checkpoint names to "
              "resume it, or move the checkpoint away to start again")
        return 2
    if args.dry_run and elicitor is not None:
        texts = [i.get("system_text") or "" for i in items if i["id"] not in done]
        texts = [t for t in texts if len(t) >= 10]
        _anthropic_dry_run(system, texts, price, elicitor, args.prompt_version, prompt["graph_version"],
                           args.max_usd)
        return 0
    if args.dry_run:
        texts = [i.get("system_text") or "" for i in items if i["id"] not in done]
        texts = [t for t in texts if len(t) >= 10]
        tokens_in = int(round(sum(len(system) + len(t) for t in texts) / DRY_RUN_CHARS_PER_TOKEN))
        tokens_out = DRY_RUN_OUTPUT_TOKENS_PER_CALL * len(texts)
        cost = usage_cost({"input_tokens": tokens_in, "output_tokens": tokens_out}, price)
        print(f"dry run, no model call made: {len(texts)} calls to {cfg.generator_model} (prompt "
              f"{args.prompt_version}, build {prompt['graph_version']}); about {tokens_in} input tokens "
              f"({DRY_RUN_CHARS_PER_TOKEN} characters per token) at {price['input']} USD per million and "
              f"{tokens_out} output tokens ({DRY_RUN_OUTPUT_TOKENS_PER_CALL} per call, reasoning included, "
              f"assumed) at {price['output']} USD per million: about {usd(cost)} USD; ceiling {usd(args.max_usd)} USD")
        return 0
    if elicitor is None:
        generator = OpenAIGenerator(cfg, retry_policy=TERMINAL_POLICY)  # spec F D-F30: a terminal run with a checkpoint waits out an overload
    else:
        try:
            api_key = anthropic_api_key()
        except ModelConfigError as exc:
            print(f"refusing to elicit: {exc}; no model call made")
            return 2
        # F1: the client checks the ceiling before every request it sends
        generator = AnthropicGenerator(declared, api_key, price, retry_policy=TERMINAL_POLICY, max_usd=args.max_usd)
    print(f"calls in flight: at most {args.max_in_flight} (--max-in-flight)", flush=True)

    def spent() -> float:
        return usage_cost(usage_snapshot(generator), price)

    dearest = [0.0]  # the dearest finished call so far, the reserve per call in flight

    def entry_for(item: dict) -> tuple[dict, str]:
        """One scenario's entry and the word printed for it (B164: on a worker thread when
        --max-in-flight > 1; it writes nothing)."""
        description = item.get("system_text") or ""
        so_far = spent()
        if len(description) >= 10 and so_far + dearest[0] * args.max_in_flight >= args.max_usd:
            raise CostStop(so_far, args.max_usd)
        if len(description) < 10:
            return {
                "item_id": item["id"],
                "features": None,
                "quotes": {},
                "dropped": [],
                "notes": ["no usable system_text; skipped without a model call"],
                "prompt": prompt,
                "provenance": "llm_elicited",
                "elicitor_model": elicitor_name,
                "models": models,
            }, "SKIPPED (no text)"
        try:
            result = elicit(description, generator, dump=dump, snapshots_dir=SNAPSHOTS_DIR,
                            prompt_version=args.prompt_version)
        except InferenceBackendRefused as exc:
            # spec F D-F30, B101 ruling S5: the reason names the item, which is
            # fixed before the rerun, never skipped
            raise InferenceBackendRefused(f"{exc.cause} (item {item['id']})") from exc
        except ReplyNotUsable as exc:
            # B193 (R5): a refusal or a cut reply is recorded on the item, with no
            # facts; it is never sent again or to another model, and the run goes on
            return {
                "item_id": item["id"],
                "features": None,
                "quotes": {},
                "dropped": [],
                # F6: attempt 1's note, when attempt 2 stopped, beside the stop's
                "notes": [*getattr(exc, "__notes__", []), str(exc)],
                "prompt": prompt,
                "stop": exc.as_record(),
                "provenance": "llm_elicited",
                "elicitor_model": elicitor_name,
                "models": models,
            }, f"STOPPED ({exc.stop_reason})"
        features = result.features
        return {
            "item_id": item["id"],
            "features": features,
            "quotes": result.quotes,
            "dropped": result.dropped,
            "notes": result.notes,
            "prompt": result.prompt,
            "provenance": "llm_elicited",
            "elicitor_model": elicitor_name,
            "models": models,
        }, ("ok" if features else "FAILED")

    try:
        with CKPT.open("a", encoding="utf-8") as ckpt:
            def keep(_index: int, outcome: tuple[dict, str]) -> None:
                entry, word = outcome
                ckpt.write(json.dumps(entry, ensure_ascii=False) + "\n")
                ckpt.flush()
                done[entry["item_id"]] = entry
                now = spent()
                dearest[0] = max(dearest[0], now - keep.last)
                keep.last = now
                print(f"  {entry['item_id']}: {word}", flush=True)

            keep.last = 0.0
            run_in_flight([item for item in items if item["id"] not in done], entry_for,
                          max_in_flight=args.max_in_flight, on_result=keep)
    except (InferenceBackendUnavailable, InferenceBackendRefused) as exc:
        # spec F D-F30: the checkpoint stays; re-running the same command resumes
        print(f"stopped: {exc}", file=sys.stderr)
        # B193: every stop reports what the run spent, as the cost stop does
        print(f"the checkpoint {CKPT.name} is kept ({sum(i['id'] in done for i in items)} of {len(items)} "
              f"items done); this run spent {usd(spent())} USD at list price; continue with:", file=sys.stderr)
        print("  " + shlex.join([".venv/bin/python", "scripts/elicit_benchmark_features.py", *run_argv]),
              file=sys.stderr)
        return 3 if isinstance(exc, InferenceBackendUnavailable) else 5
    except CostStop as exc:
        print(f"stopped: {exc}, with the reserve for the calls in flight counted", file=sys.stderr)
        print(f"the checkpoint {CKPT.name} is kept ({sum(i['id'] in done for i in items)} of {len(items)} "
              f"items done); this run spent {usd(spent())} USD at list price", file=sys.stderr)
        return 6
    except ConfigurationError as exc:
        # spec F D-F29: a declared parameter the inference backend refused stops the run
        print(f"stopped: {exc}", file=sys.stderr)
        return 4

    # B164 (R16): the items in the benchmark's order, then any checkpoint entry for an
    # item the benchmark no longer lists, in the file's order; a run with one call at a
    # time, whose checkpoint is always a prefix, writes the order it always wrote
    listed = [i["id"] for i in items if i["id"] in done]
    seen = set(listed)
    order = listed + [k for k in done if k not in seen]
    payload = {
        "provenance": "llm_elicited",
        "elicitor_model": elicitor_name,
        "models": models,
        "prompt_version": args.prompt_version,
        "prompt": prompt,
        "max_in_flight": args.max_in_flight,
        "note": (
            "Machine-elicited features for benchmark free-text scenarios. The "
            "deterministic classifier still decides; elicitation only supplies "
            "facts, and omitted flags surface as missing_facts. Human-verified "
            "features per the annotation protocol supersede these."
        ),
        "features_by_item": {k: done[k]["features"] for k in order},
        "quotes_by_item": {k: done[k]["quotes"] for k in order},
        "dropped_by_item": {k: done[k]["dropped"] for k in order},
    }
    if elicitor is not None:
        # B193: the comparison set says what it is, and names each item the model
        # refused or whose reply was cut (R5)
        payload["comparison_set"] = (f"Elicited by {elicitor} for comparison beside the facts of record "
                                     "(card B193); not the facts of record.")
        payload["stops_by_item"] = {k: done[k]["stop"] for k in order if done[k].get("stop")}
        payload["notes_by_item"] = {k: done[k]["notes"] for k in order}
    tmp = OUT.with_suffix(".writing.json")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(OUT)
    CKPT.unlink(missing_ok=True)
    failed = sum(1 for v in done.values() if not v["features"])
    print(f"wrote {OUT} ({len(done)} items, {failed} failed elicitations)")
    if elicitor is not None:
        print(f"of them stopped by the model (a refusal or a cut reply): {len(payload['stops_by_item'])}")
    print(f"spent {usd(spent())} USD at list price of {usd(args.max_usd)} USD; usage {usage_snapshot(generator)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Run repeatable, offline evaluations of synthetic-review adapters.

This is deliberately a small CLI rather than an agent framework.  A config
selects an adapter endpoint and records the exact version/pricing assumptions
used for one run.  ``fixture://`` endpoints are local deterministic fixtures;
an HTTP adapter can be added later without changing scoring or report shapes.
"""
import argparse
import html
import json
import shutil
import sys
import time
from pathlib import Path
from typing import Any, Dict, Iterable, List, Tuple


ROOT = Path(__file__).parent
WORKFLOWS = ("rules", "basic_summary", "grounded")


def read_jsonl(path: Path) -> List[Dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def require_config(path: Path) -> Dict[str, Any]:
    config = json.loads(path.read_text())
    required = {"config_version", "endpoint", "adapter_version", "pricing"}
    missing = required - config.keys()
    if missing:
        raise ValueError("config missing: " + ", ".join(sorted(missing)))
    if not str(config["endpoint"]).startswith("fixture://"):
        raise ValueError("offline evaluator supports only fixture:// endpoints")
    pricing = config["pricing"]
    if not {"input_per_million", "output_per_million"} <= pricing.keys():
        raise ValueError("pricing must include input_per_million and output_per_million")
    return config


def run_fixture(case: Dict[str, Any], workflow: str, config: Dict[str, Any]) -> Dict[str, Any]:
    """A stable local endpoint fixture, intentionally not an LLM simulation."""
    started = time.perf_counter()
    overrides = config.get("fixture_overrides", {})
    override = overrides.get(case["id"], {}).get(workflow)
    if override == "provider_error":
        return {"state": "provider_error", "facts": {}, "source_ids": [],
                "abstained": True, "error": "configured fixture failure",
                "input_tokens": 0, "output_tokens": 0, "latency_ms": 0}

    expected = case["expected_facts"]
    if workflow == "rules":
        facts, sources = {"case_state": expected["case_state"]}, []
    elif workflow == "basic_summary":
        facts, sources = dict(expected), []
    else:
        facts, sources = dict(expected), list(case["relevant_evidence_ids"])

    abstained = not case["answerable"]
    if abstained:
        facts, sources = {}, []
    # Counts are transparent deterministic estimates for local fixture runs,
    # not provider-reported token usage.
    input_tokens = len(json.dumps(case, sort_keys=True)) // 4
    output_tokens = len(json.dumps(facts, sort_keys=True)) // 4
    return {"state": "insufficient_evidence" if abstained else "success", "facts": facts,
            "source_ids": sources, "abstained": abstained, "error": None,
            "input_tokens": input_tokens, "output_tokens": output_tokens,
            "latency_ms": int((time.perf_counter() - started) * 1000)}


def score(case: Dict[str, Any], result: Dict[str, Any], top_k: int) -> Dict[str, Any]:
    expected = case["expected_facts"]
    answered = bool(case["answerable"])
    errors = 1 if result["state"] == "provider_error" else 0
    fact_denominator = len(expected) if answered and not errors else 0
    fact_numerator = sum(result["facts"].get(key) == value for key, value in expected.items()) if fact_denominator else 0
    evidence = list(case["relevant_evidence_ids"])
    retrieval_denominator = min(top_k, len(evidence)) if answered and not errors else 0
    retrieval_numerator = len(set(result["source_ids"][:top_k]) & set(evidence)) if retrieval_denominator else 0
    abstention_denominator = 1 if not errors else 0
    abstention_numerator = int(result["abstained"] == (not answered)) if abstention_denominator else 0
    return {
        "fact_match": {"numerator": fact_numerator, "denominator": fact_denominator},
        "retrieval_recall_at_k": {"k": top_k, "numerator": retrieval_numerator, "denominator": retrieval_denominator},
        "abstention": {"numerator": abstention_numerator, "denominator": abstention_denominator},
        "errors": errors,
        # Claim support remains a human-review field. A structural fixture must
        # never be promoted into an automated truth judgement.
        "manual_claim_support": "unscored",
    }


def add(pair: Dict[str, int], value: Dict[str, int]) -> None:
    pair["numerator"] += value["numerator"]
    pair["denominator"] += value["denominator"]


def summarize(rows: Iterable[Dict[str, Any]], top_k: int, pricing: Dict[str, float]) -> Dict[str, Any]:
    summary = {"case_count": 0, "errors": 0,
               "fact_match": {"numerator": 0, "denominator": 0},
               "retrieval_recall_at_k": {"k": top_k, "numerator": 0, "denominator": 0},
               "abstention": {"numerator": 0, "denominator": 0},
               "tokens": {"input": 0, "output": 0}, "latency_ms": 0,
               "manual_claim_support": "unscored"}
    for row in rows:
        result, scoring = row["result"], row["scoring"]
        summary["case_count"] += 1
        summary["errors"] += scoring["errors"]
        add(summary["fact_match"], scoring["fact_match"])
        add(summary["retrieval_recall_at_k"], scoring["retrieval_recall_at_k"])
        add(summary["abstention"], scoring["abstention"])
        summary["tokens"]["input"] += result["input_tokens"]
        summary["tokens"]["output"] += result["output_tokens"]
        summary["latency_ms"] += result["latency_ms"]
    summary["estimated_cost_usd"] = round(
        summary["tokens"]["input"] * float(pricing["input_per_million"]) / 1_000_000
        + summary["tokens"]["output"] * float(pricing["output_per_million"]) / 1_000_000, 8)
    return summary


def report_html(run: Dict[str, Any]) -> str:
    sections = []
    for workflow, summary in run["summaries"].items():
        sections.append("<tr><td>%s</td><td>%d</td><td>%d/%d</td><td>%d/%d</td><td>%d/%d</td><td>%d</td><td>%d/%d</td><td>%s</td></tr>" % (
            html.escape(workflow), summary["case_count"], summary["fact_match"]["numerator"], summary["fact_match"]["denominator"],
            summary["retrieval_recall_at_k"]["numerator"], summary["retrieval_recall_at_k"]["denominator"],
            summary["abstention"]["numerator"], summary["abstention"]["denominator"], summary["errors"],
            summary["tokens"]["input"], summary["tokens"]["output"], html.escape(summary["manual_claim_support"])))
    return """<!doctype html><meta charset=\"utf-8\"><title>Eval Gate report</title>
<style>body{font:16px system-ui;margin:2rem;color:#172b4d}table{border-collapse:collapse}td,th{border:1px solid #bcc;padding:.5rem;text-align:left}code{background:#eef;padding:.15rem}</style>
<h1>Reusable AI Eval Gate — offline report</h1>
<p>Endpoint <code>%s</code>; adapter <code>%s</code>; config <code>%s</code>.</p>
<p>All rows are synthetic development data. “unscored” claim support requires human review.</p>
<table><thead><tr><th>Workflow</th><th>Cases</th><th>Facts</th><th>Recall@k</th><th>Abstention</th><th>Errors</th><th>Tokens in/out</th><th>Manual claims</th></tr></thead><tbody>%s</tbody></table>""" % (
        html.escape(run["endpoint"]), html.escape(run["adapter_version"]), html.escape(run["config_version"]), "\n".join(sections))


def main(argv: List[str]) -> int:
    parser = argparse.ArgumentParser(description="Offline reusable Eval Gate")
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--top-k", type=int, default=2)
    args = parser.parse_args(argv)
    if args.top_k < 1:
        raise ValueError("top-k must be positive")
    config, cases = require_config(args.config), read_jsonl(args.dataset)
    if not cases or any(case.get("split") != "development" for case in cases):
        raise ValueError("only nonempty development data may be evaluated by this CLI")
    if not all(case.get("synthetic_only") is True for case in cases):
        raise ValueError("all cases must be synthetic_only")
    if args.output_dir.exists():
        shutil.rmtree(args.output_dir)
    args.output_dir.mkdir(parents=True)
    run = {"config_version": config["config_version"], "endpoint": config["endpoint"],
           "adapter_version": config["adapter_version"], "dataset": str(args.dataset),
           "pricing": config["pricing"], "workflows": {}, "summaries": {}}
    for workflow in WORKFLOWS:
        rows = []
        for case in cases:
            result = run_fixture(case, workflow, config)
            rows.append({"case_id": case["id"], "workflow": workflow, "result": result,
                         "scoring": score(case, result, args.top_k)})
        run["workflows"][workflow] = rows
        run["summaries"][workflow] = summarize(rows, args.top_k, config["pricing"])
        (args.output_dir / (workflow + ".json")).write_text(json.dumps(rows, indent=2, sort_keys=True) + "\n")
    (args.output_dir / "run.json").write_text(json.dumps(run, indent=2, sort_keys=True) + "\n")
    (args.output_dir / "report.html").write_text(report_html(run))
    print("PASS: %d synthetic development cases x %d workflows -> %s" % (len(cases), len(WORKFLOWS), args.output_dir))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""Controlled, mock-only latency benchmark for the reusable Eval Gate.

The benchmark repeats synthetic development cases at a declared concurrency.
It measures real local wall-clock work, but it is not a capacity forecast and
must never be presented as live-model latency.
"""
import argparse
import concurrent.futures
import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "evals"))
from eval_gate import read_jsonl, require_config, run_fixture, score  # noqa: E402


def percentile(values, percent):
    if not values:
        return 0.0
    ordered = sorted(values)
    return ordered[round((len(ordered) - 1) * percent / 100)]


def one_request(index, case, adapter_config, use_cache, context_cache, top_k):
    total_started = time.perf_counter_ns()
    retrieval_started = time.perf_counter_ns()
    # Baseline reconstructs the canonical context every request. The improved
    # path caches only this immutable synthetic context; it changes no facts,
    # source IDs, rubric, prompt, or adapter behavior.
    if use_cache:
        context = context_cache[case["id"]]
    else:
        context = json.loads(json.dumps(case, sort_keys=True))
    retrieval_ms = (time.perf_counter_ns() - retrieval_started) / 1_000_000
    provider_started = time.perf_counter_ns()
    result = run_fixture(context, "grounded", adapter_config)
    provider_ms = (time.perf_counter_ns() - provider_started) / 1_000_000
    tool_started = time.perf_counter_ns()
    scoring = score(context, result, top_k)
    tool_ms = (time.perf_counter_ns() - tool_started) / 1_000_000
    total_ms = (time.perf_counter_ns() - total_started) / 1_000_000
    return {
        "request_index": index,
        "case_id": case["id"],
        "retrieval_ms": round(retrieval_ms, 4),
        "provider_ms": round(provider_ms, 4),
        "tool_ms": round(tool_ms, 4),
        "total_ms": round(total_ms, 4),
        "state": result["state"],
        "input_tokens": result["input_tokens"],
        "output_tokens": result["output_tokens"],
        "error": result["error"],
        "scoring": scoring,
    }


def summarize(rows, adapter_config):
    def timing(name):
        values = [row[name] for row in rows]
        return {"p50_ms": round(percentile(values, 50), 4), "p95_ms": round(percentile(values, 95), 4),
                "mean_ms": round(statistics.mean(values), 4)}
    tokens_in = sum(row["input_tokens"] for row in rows)
    tokens_out = sum(row["output_tokens"] for row in rows)
    pricing = adapter_config["pricing"]
    return {
        "request_count": len(rows),
        "errors": sum(row["state"] == "provider_error" for row in rows),
        "failed_attempts_included": sum(row["state"] == "provider_error" for row in rows),
        "timings": {"retrieval": timing("retrieval_ms"), "provider": timing("provider_ms"),
                    "tools": timing("tool_ms"), "total": timing("total_ms")},
        "tokens": {"input": tokens_in, "output": tokens_out},
        "estimated_cost_usd": round(tokens_in * float(pricing["input_per_million"]) / 1_000_000
                                    + tokens_out * float(pricing["output_per_million"]) / 1_000_000, 8),
        "quality": {"fact_match": {"numerator": sum(row["scoring"]["fact_match"]["numerator"] for row in rows),
                                      "denominator": sum(row["scoring"]["fact_match"]["denominator"] for row in rows)},
                    "retrieval_recall_at_k": {"numerator": sum(row["scoring"]["retrieval_recall_at_k"]["numerator"] for row in rows),
                                                "denominator": sum(row["scoring"]["retrieval_recall_at_k"]["denominator"] for row in rows)},
                    "manual_claim_support": "unscored"},
    }


def run_variant(name, cases, adapter_config, config, use_cache):
    context_cache = {case["id"]: json.loads(json.dumps(case, sort_keys=True)) for case in cases}
    work = [(index, cases[index % len(cases)]) for index in range(config["request_count"])]
    with concurrent.futures.ThreadPoolExecutor(max_workers=config["concurrency"]) as pool:
        rows = list(pool.map(lambda item: one_request(item[0], item[1], adapter_config, use_cache, context_cache, config["top_k"]), work))
    return {"variant": name, "cache_enabled": use_cache, "samples": rows, "summary": summarize(rows, adapter_config)}


def main(argv):
    parser = argparse.ArgumentParser(description="Run a controlled offline Eval Gate benchmark")
    parser.add_argument("--performance-config", type=Path, required=True)
    parser.add_argument("--dataset", type=Path, default=ROOT / "evals" / "development-v1.jsonl")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    config = json.loads(args.performance_config.read_text())
    if config.get("mode") != "mock-only":
        raise ValueError("performance benchmark only permits mock-only mode")
    cases = read_jsonl(args.dataset)
    if not cases or any(case.get("split") != "development" or not case.get("synthetic_only") for case in cases):
        raise ValueError("benchmark requires synthetic development data only")
    adapter_config = require_config(args.performance_config.parent / config["adapter_config"])
    baseline = run_variant("baseline_rebuild_context", cases, adapter_config, config, False)
    cached = run_variant("cached_immutable_context", cases, adapter_config, config, True)
    report = {"performance_config": config, "dataset": str(args.dataset), "adapter_endpoint": adapter_config["endpoint"],
              "adapter_version": adapter_config["adapter_version"], "live_model_latency": "not_measured",
              "warning": "Mock-only local workload. Do not extrapolate this small run to production capacity or provider latency.",
              "variants": [baseline, cached]}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print("PASS: mock-only workload %d requests at concurrency %d -> %s" % (config["request_count"], config["concurrency"], args.output))


if __name__ == "__main__":
    main(sys.argv[1:])

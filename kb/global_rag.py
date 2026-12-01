"""Summarize graph communities once, then benchmark global answers against local GraphRAG.

    python -m kb.global_rag --ids q07,q21

Requires the full graph from ``python -m kb.graph_build``. The experiment writes
``out/global_bonus.json`` and leaves the six-system benchmark untouched.
"""
from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict

import networkx as nx

from . import benchmark, config, graph_rag, llm
from .crawl import load_pages
from .flat_rag import generate
from .retriever import BM25, tokenize

SEED = 17
SUMMARY_SYSTEM = """Summarize one community from Graph Nexus SDK documentation. Write a compact
bulleted digest of capabilities, enumerated alternatives, prerequisites, and caveats. Preserve exact
API names and report disagreements between sources. Every bullet must cite its supplied source slug
in [square brackets]. Use only the supplied documents. Prefer details that help answer questions
across several pages. Do not infer relationships from community membership."""


def communities(g, seed: int = SEED) -> list[list[str]]:
    """Louvain on a page projection, preserving isolates and downweighting broad concepts."""
    projection = nx.Graph()
    projection.add_nodes_from(sorted(n for n, d in g.nodes(data=True) if d.get("type") == "Page"))
    counts = defaultdict(set)
    for u, v, edge in g.edges(data=True):
        relation = edge.get("relation")
        if relation == "MENTIONS":
            counts[v].add(u)
        elif relation == "MENTIONED_IN":
            counts[u].add(v)
        elif relation == "LINKS_TO" and u != v:
            projection.add_edge(u, v, weight=1.0)
    for pages in counts.values():
        ordered = sorted(p for p in pages if p in projection)
        for i, u in enumerate(ordered):
            for v in ordered[i + 1:]:
                previous = projection.get_edge_data(u, v, {}).get("weight", 0)
                projection.add_edge(u, v, weight=previous + 1 / (len(ordered) - 1))
    if not projection.number_of_edges():
        return [[n[5:]] for n in projection]
    groups = nx.community.louvain_communities(projection, seed=seed, weight="weight")
    return sorted(sorted(node[5:] for node in group) for group in groups)


def summarize(g, groups: list[list[str]]) -> list[dict]:
    pages = {p["slug"]: p for p in load_pages()}
    facts = defaultdict(list)
    for u, v, edge in g.edges(data=True):
        if edge.get("layer") == "llm":
            facts[edge["source"]].append(
                f"{g.nodes[u]['label']} -[{edge['relation']}]-> {g.nodes[v]['label']} "
                f"(quote: {edge['evidence']})"
            )

    def one(group):
        blocks = []
        for slug in group:
            page = pages[slug]
            triples = "\n".join(facts[slug])
            blocks.append(f"[{slug}] {page['title']}\n{triples}\n{page['markdown'][:3000]}")
        text = llm.chat("\n\n".join(blocks), system=SUMMARY_SYSTEM, tier="strong", max_tokens=3500).strip()
        cited = set(re.findall(r"\[([a-z0-9-]+)\]", text))
        if not cited.intersection(group):
            raise ValueError(f"Community summary has no source citation: {group[0]}")
        return {"members": group, "text": text}

    return llm.pmap(one, groups)


def answer(question: str, summaries: list[dict], k: int = 8) -> dict:
    index = BM25([tokenize(summary["text"]) for summary in summaries])
    selected = [summaries[i] for i, _ in index.top(tokenize(question), k)]
    context = "\n\n".join(s["text"] for s in selected)
    known = {slug for s in selected for slug in s["members"]}
    sources = [slug for slug in re.findall(r"\[([a-z0-9-]+)\]", context) if slug in known]
    return {"answer": generate(question, context), "pages": list(dict.fromkeys(sources)),
            "context_tokens": llm.approx_tokens(context)}


def run(ids: list[str] | None = None) -> dict:
    questions = [q for q in benchmark.load_questions()
                 if q["type"] == "aggregation" and (ids is None or q["id"] in ids)]
    if not questions or (ids is not None and {q["id"] for q in questions} != set(ids)):
        raise ValueError("Select existing aggregation questions")
    g = graph_rag.graph()
    if not any(d.get("layer") == "llm" for *_, d in g.edges(data=True)):
        raise ValueError("Build the graph with the LLM layer before running global RAG")
    groups = communities(g)
    llm.reset_usage()
    summaries = summarize(g, groups)
    usage = llm.reset_usage()
    rows = [benchmark.run_one(name, fn, q) for q in questions for name, fn in (
        ("graph", graph_rag.answer), ("global", lambda question: answer(question, summaries)),
    )]
    result = {"seed": SEED, "communities": len(groups), "community_sizes": [len(g) for g in groups],
              "provider": config.LLM_PROVIDER, "generator_and_judge": config.MODEL_STRONG,
              "index": {"calls": usage.calls, "input_tokens": usage.input_tokens,
                        "output_tokens": usage.output_tokens, "cost_usd": usage.cost_usd()},
              "rows": rows}
    (config.OUT / "global_bonus.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ids", help="comma-separated aggregation question ids")
    args = parser.parse_args()
    print(json.dumps(run(args.ids.split(",") if args.ids else None), indent=2, ensure_ascii=False))

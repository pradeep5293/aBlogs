#!/usr/bin/env python3
import argparse
import os
import sys
import json
from typing import Optional, Dict, Any

from pdf_text import acquire_pdf_text
from metrics_parser import extract_key_metrics
from ai_summarizer import generate_summary


def read_text_from_file(path: str) -> str:
    with open(path, 'r', encoding='utf-8', errors='ignore') as f:
        return f.read()


def write_text_to_file(path: str, content: str) -> None:
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)


def build_prompt(metrics: Dict[str, Any], full_forms: bool) -> str:
    # Provide explicit instructions to produce a one-page report with full forms
    instructions = (
        "You are an expert financial analyst. Create a single-page executive report for Reliance Industries Limited "
        "based on the provided structured metrics. Use clear, concise prose and bullet points. Use full forms of all "
        "abbreviations and include the abbreviation in brackets immediately after the full form, e.g., Profit After Tax (PAT). "
        "Reflect the data as provided; do not fabricate figures. Include: Executive snapshot, Segment performance, "
        "Strategy and execution, New Energy, Environmental, Social, and Governance (ESG), Outlook and risks, Capital allocation."
    )
    style = "Use a professional tone suitable for board-level communication."
    if full_forms:
        style += " Ensure full forms with abbreviations in brackets are consistently used."

    return (
        f"{instructions}\n\n{style}\n\nData (JSON):\n" + json.dumps(metrics, ensure_ascii=False, indent=2)
    )


def format_with_template(metrics: Dict[str, Any], full_forms: bool) -> str:
    # Fallback deterministic formatter if no AI provider is configured
    # Ensures full forms with abbreviations in brackets
    def fmt(value: Optional[str]) -> str:
        return value if value not in (None, "",) else "Not available"

    # Pull top-level metrics safely
    company = "Reliance Industries Limited"
    revenue = fmt(metrics.get("consolidated", {}).get("revenue"))
    pat = fmt(metrics.get("consolidated", {}).get("profit_after_tax"))
    eps = fmt(metrics.get("consolidated", {}).get("earnings_per_share"))
    net_worth = fmt(metrics.get("consolidated", {}).get("net_worth"))
    debt_equity = fmt(metrics.get("consolidated", {}).get("debt_to_equity"))
    market_cap = fmt(metrics.get("consolidated", {}).get("market_capitalization"))

    seg = metrics.get("segments", {})
    retail = seg.get("retail", {})
    digital = seg.get("digital_services", {})
    o2c = seg.get("oil_to_chemicals", {})
    ep = seg.get("exploration_and_production", {})

    # Build one-page textual report
    lines = []
    lines.append(f"{company} Integrated Annual Report Fiscal Year (FY) 2024–2025 — One‑Page Summary")
    lines.append("")
    lines.append("Executive snapshot (consolidated)")
    lines.append(f"- Revenue: {revenue}")
    lines.append(f"- Profit After Tax (PAT): {pat}")
    lines.append(f"- Earnings Per Share (EPS): {eps}")
    lines.append(f"- Net worth: {net_worth}")
    lines.append(f"- Debt to equity ratio: {debt_equity}")
    lines.append(f"- Market capitalization: {market_cap}")

    def seg_block(name: str, d: Dict[str, Any]) -> None:
        lines.append(f"{name}")
        lines.append(f"- Revenue: {fmt(d.get('revenue'))}")
        lines.append(f"- Earnings Before Interest, Taxes, Depreciation and Amortization (EBITDA): {fmt(d.get('ebitda'))}")
        # Optional operational KPIs
        for k in ("stores", "area_sqft", "subscribers", "data_traffic", "throughput_mmt", "gas_bcf", "oil_bbl"):
            if d.get(k):
                label = {
                    "stores": "Store count",
                    "area_sqft": "Retail area (square feet)",
                    "subscribers": "Subscriber base",
                    "data_traffic": "Data traffic",
                    "throughput_mmt": "Throughput (million metric tonnes)",
                    "gas_bcf": "Natural gas production (billion cubic feet)",
                    "oil_bbl": "Oil and condensate (barrels)",
                }[k]
                lines.append(f"- {label}: {fmt(d.get(k))}")

    lines.append("")
    lines.append("Segment performance")
    seg_block("Retail", retail)
    seg_block("Digital Services (Reliance Jio)", digital)
    seg_block("Oil to Chemicals (O2C)", o2c)
    seg_block("Exploration and Production (E&P)", ep)

    lines.append("")
    lines.append("Strategy and execution priorities")
    lines.append("- Digital Services: densify True Fifth Generation (True 5G), scale Fixed Wireless Access (FWA), expand enterprise, cloud and edge platforms, and pursue targeted pricing to improve Average Revenue Per User (ARPU)")
    lines.append("- Retail: expand physical network and digital commerce, increase own‑brand penetration, deepen supply chain, and scale quick commerce in top cities")
    lines.append("- Oil to Chemicals: maintain feedstock and product flexibility, and invest selectively in specialty chemicals and decarbonization")
    lines.append("- Exploration and Production: sustain reliable Krishna Godavari Dhirubhai 6 (KGD6) production and explore debottlenecking")

    lines.append("")
    lines.append("New Energy")
    lines.append("- Dhirubhai Ambani Green Energy Giga Manufacturing Complex (Jamnagar): five giga factories covering solar photovoltaic (PV), energy storage, electrolyzers, fuel cells, and power electronics; pathway to Net Carbon Zero by 2035")

    lines.append("")
    lines.append("Environmental, Social, and Governance (ESG)")
    lines.append(f"- Energy efficiency and renewable usage: {fmt(metrics.get('esg', {}).get('energy_efficiency'))}")
    lines.append(f"- Biodiversity and afforestation: {fmt(metrics.get('esg', {}).get('afforestation'))}")
    lines.append(f"- Supply chain sustainability: {fmt(metrics.get('esg', {}).get('supply_chain'))}")

    lines.append("")
    lines.append("Outlook and risks")
    lines.append("- Growth drivers: Fifth Generation (5G) monetization and Fixed Wireless Access (FWA) scale, retail footprint and digital commerce expansion, Oil to Chemicals cycle normalization, steady KGD6 volumes, and New Energy ramp‑up")
    lines.append("- Key risks: global oil and petrochemical cycles, telecom pricing and Average Revenue Per User (ARPU) dynamics, retail competition, giga‑factory execution, and regulatory or commodity price volatility")

    return "\n".join(lines)


def main(argv: Optional[list] = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a one-page RIL report from the Integrated Annual Report PDF.")
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--pdf", type=str, help="Path to local PDF file")
    src.add_argument("--url", type=str, help="URL to download the PDF")
    parser.add_argument("--out", type=str, default="", help="Output file path. If empty, prints to stdout")
    parser.add_argument("--provider", type=str, default="none", choices=["none", "openai"], help="AI provider to use for summarization")
    parser.add_argument("--model", type=str, default="gpt-4o-mini", help="Model name for the selected AI provider (if applicable)")
    parser.add_argument("--full-forms", action="store_true", help="Use full forms with abbreviations in brackets in the summary")
    parser.add_argument("--max-chars", type=int, default=18000, help="Maximum characters to pass to the AI summarizer")
    args = parser.parse_args(argv)

    try:
        text_content, tmp_pdf = acquire_pdf_text(pdf_path=args.pdf, url=args.url)
        # Extract key metrics using heuristics/regex
        metrics = extract_key_metrics(text_content)
        # Attempt AI summarization if provider configured; otherwise fallback to template
        if args.provider != "none":
            prompt = build_prompt(metrics, full_forms=args.full_forms)
            summary = generate_summary(provider=args.provider, model=args.model, prompt=prompt, max_chars=args.max_chars)
            if not summary or not summary.strip():
                summary = format_with_template(metrics, full_forms=args.full_forms)
        else:
            summary = format_with_template(metrics, full_forms=args.full_forms)

        if args.out:
            write_text_to_file(args.out, summary)
        else:
            sys.stdout.write(summary + "\n")

        # Cleanup temporary file if we downloaded it
        if tmp_pdf and os.path.exists(tmp_pdf):
            try:
                os.remove(tmp_pdf)
            except Exception:
                pass
        return 0
    except Exception as exc:
        sys.stderr.write(f"Error: {exc}\n")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
from __future__ import annotations

import argparse
import json

from src.irctc_agent.chat import extract_pnr_from_text
from src.irctc_agent.dataset_agent import DatasetIRCTCAgent


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="IRCTC Dataset AI Agent")
    parser.add_argument("pnr", nargs="?", help="PNR number (e.g. PNR0000000001 or 0000000001)")
    parser.add_argument("--raw", action="store_true", help="Print raw dataset row as JSON")
    parser.add_argument("--chat", action="store_true", help="Start chat mode")
    parser.add_argument("--list", action="store_true", help="List sample PNR values")
    return parser.parse_args()


def print_result(result, raw: bool) -> None:
    print(result.summary)
    print("\nStatistics:")
    print(f"- Total passengers: {result.statistics.total_passengers}")
    print(f"- Confirmed: {result.statistics.confirmed_count}")
    print(f"- RAC: {result.statistics.rac_count}")
    print(f"- Waiting: {result.statistics.waiting_count}")
    print(f"- Confirmation rate: {result.statistics.confirmation_rate:.2%}")

    print("\nDataset Trend Context:")
    print(f"- Similar records: {result.trend.checks_count}")
    print(f"- Expected confirmation rate: {result.trend.average_confirmation_rate:.2%}")

    if raw:
        print("\nRaw record:")
        print(json.dumps(result.raw_response, indent=2, default=str))


def run_chat_mode(agent: DatasetIRCTCAgent, raw: bool) -> None:
    print("Chat mode started. Example: check PNR0000000007")
    print("Type 'exit' to quit.")

    while True:
        text = input("\nYou: ").strip()
        if text.lower() in {"exit", "quit"}:
            print("Agent: Goodbye.")
            return

        pnr = extract_pnr_from_text(text)
        if not pnr:
            if "PNR" in text.upper():
                parts = [p for p in text.split() if p.upper().startswith("PNR")]
                pnr = parts[0] if parts else None
        if not pnr:
            print("Agent: Please provide a PNR like PNR0000000007 or 0000000007.")
            continue

        try:
            result = agent.run(pnr)
            print_result(result, raw=raw)
        except Exception as exc:
            print(f"Agent: {exc}")


def main() -> None:
    args = parse_args()
    agent = DatasetIRCTCAgent("Railway Ticket Confirmation.csv")

    if args.list:
        print("Sample PNR values:")
        for p in agent.pnr_options(15):
            print(f"- {p}")
        return

    if args.chat:
        run_chat_mode(agent, raw=args.raw)
        return

    if not args.pnr:
        overview = agent.global_overview()
        print("Dataset loaded.")
        print(f"Total records: {overview['total_records']}")
        print(f"Overall confirmation rate: {overview['overall_confirmation_rate']:.2%}")
        print("Provide a PNR or use --list / --chat.")
        return

    result = agent.run(args.pnr)
    print_result(result, raw=args.raw)


if __name__ == "__main__":
    main()

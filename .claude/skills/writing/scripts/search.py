#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Writing search CLI.

Usage:
  python search.py "<query>" --domain platform
  python search.py "<query>" --brief
  python search.py "<query>" --brief --platform linkedin --tone professional
"""

import argparse
import io
import json
import sys

from core import (
    AVAILABLE_DOMAINS,
    format_brief,
    generate_brief,
    search,
    search_all,
)

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
if sys.stderr.encoding and sys.stderr.encoding.lower() != "utf-8":
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")


def format_row(domain, row):
    if domain == "platform":
        return "\n".join([
            f"**{row.get('platform', 'N/A')}**",
            f"  Limit: {row.get('char_limit', 'N/A')}",
            f"  Best length: {row.get('best_length', 'N/A')}",
            f"  Hook: {row.get('hook_rule', 'N/A')}",
            f"  Structure: {row.get('structure', 'N/A')}",
            f"  CTA: {row.get('cta_rule', 'N/A')}",
            f"  Hashtags: {row.get('hashtag_rule', 'N/A')}",
            f"  Do: {row.get('do', 'N/A')}",
            f"  Don't: {row.get('dont', 'N/A')}",
            f"  Best for: {row.get('best_for', 'N/A')}",
        ])
    if domain == "formula":
        return "\n".join([
            f"**{row.get('formula_name', 'N/A')}**",
            f"  Components: {row.get('components', 'N/A')}",
            f"  Use: {row.get('use_case', 'N/A')}",
            f"  Template: {row.get('template', 'N/A')}",
            f"  Emotion: {row.get('emotion', 'N/A')}",
            f"  Platforms: {row.get('best_platforms', 'N/A')}",
        ])
    if domain == "tone":
        return "\n".join([
            f"**{row.get('tone_name', 'N/A')}**",
            f"  Voice: {row.get('voice_traits', 'N/A')}",
            f"  Sentences: {row.get('sentence_style', 'N/A')}",
            f"  Do: {row.get('do', 'N/A')}",
            f"  Don't: {row.get('dont', 'N/A')}",
            f"  Openers: {row.get('example_openers', 'N/A')}",
        ])
    return "\n".join([
        f"**{row.get('format_name', 'N/A')}**",
        f"  Structure: {row.get('structure', 'N/A')}",
        f"  Length: {row.get('length', 'N/A')}",
        f"  Platforms: {row.get('best_platforms', 'N/A')}",
        f"  When: {row.get('when_to_use', 'N/A')}",
        f"  Template: {row.get('template', 'N/A')}",
        f"  Notes: {row.get('notes', 'N/A')}",
    ])


def main():
    parser = argparse.ArgumentParser(
        description="Search writing databases (platform, formula, tone, format)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  search.py "linkedin launch" -d platform
  search.py "aida cta" -d formula
  search.py "witty founder" -d tone
  search.py "x thread" --brief
  search.py "saas waitlist" --brief --platform x --tone casual
        """,
    )
    parser.add_argument("query", help="Search query")
    parser.add_argument("-d", "--domain", choices=AVAILABLE_DOMAINS,
                        help="Domain (auto-detected if omitted)")
    parser.add_argument("-n", "--max-results", type=int, default=3,
                        help="Maximum results (default: 3)")
    parser.add_argument("--all", action="store_true", help="Search every domain")
    parser.add_argument("--json", action="store_true", help="JSON output")
    parser.add_argument("--brief", action="store_true",
                        help="Build a combined writing brief")
    parser.add_argument("--platform", help="Bias platform selection (with --brief)")
    parser.add_argument("--tone", help="Bias tone selection (with --brief)")
    args = parser.parse_args()

    if args.brief:
        brief = generate_brief(args.query, platform=args.platform, tone=args.tone)
        if args.json:
            print(json.dumps(brief, ensure_ascii=False, indent=2))
        else:
            print(format_brief(brief))
        return

    if args.all:
        results = search_all(args.query, args.max_results)
        if args.json:
            print(json.dumps(results, ensure_ascii=False, indent=2))
            return
        if not results:
            print(f"No results found for: {args.query}")
            return
        for domain, data in results.items():
            print(f"\n=== {domain.upper()} ===")
            print(f"File: {data['file']} | Results: {data['count']}\n")
            for row in data["results"]:
                print(format_row(domain, row))
                print()
        return

    result = search(args.query, args.domain, args.max_results)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    if result.get("error"):
        print(f"Error: {result['error']}")
        sys.exit(1)
    note = result["domain"]
    if result.get("auto_detected"):
        note += " (auto-detected)"
    print(f"Domain: {note} | Query: {result['query']} | File: {result['file']} | Found: {result['count']}\n")
    if result["count"] == 0:
        print("No matches. Retry with broader keywords (platform name, formula, or tone).")
        return
    for i, row in enumerate(result["results"], 1):
        print(f"--- Result {i} ---")
        print(format_row(result["domain"], row))
        print()


if __name__ == "__main__":
    main()

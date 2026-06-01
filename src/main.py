#!/usr/bin/env python3
"""
Release Notes Generator - Main Entry Point

Usage:
  python -m src.main exports/Release_20260512.csv
  python -m src.main exports/Release_20260512.csv --with-prs
  python -m src.main --convert-response responses/Release_20260512_RESPONSE.txt
"""

import sys
import argparse
from pathlib import Path

from src.jira_loader import load_tickets_from_csv
from src.github_linker import link_prs_to_jira
from src.prompt_generator import generate_claude_prompt
from src.response_converter import response_to_docx
from src.utils import load_config, extract_release_date, ensure_folders


def main():
    parser = argparse.ArgumentParser(description="SunCentral Release Notes Generator")
    parser.add_argument(
        "csv_file",
        help="Path to Jira export CSV (e.g., exports/Release_20260512.csv)",
    )
    parser.add_argument(
        "--with-prs",
        action="store_true",
        help="Link GitHub PRs (requires GitHub token in config.yaml)",
    )
    args = parser.parse_args()

    config = load_config("config.yaml")
    ensure_folders(config)

    if not Path(args.csv_file).exists():
        print(f"❌ Error: File not found: {args.csv_file}")
        sys.exit(1)

    print("🚀 SunCentral Release Notes Generator\n")

    # Step 1: Load tickets
    print(f"📂 Loading tickets from: {args.csv_file}")
    tickets = load_tickets_from_csv(args.csv_file)

    if not tickets:
        print("❌ No completed tickets found in CSV file")
        sys.exit(1)

    print(f"✅ Loaded {len(tickets)} tickets")

    # Step 2: Link PRs (optional)
    prs = {}
    if args.with_prs:
        print("🔗 Linking GitHub PRs...")
        jira_keys = [t['key'] for t in tickets]
        try:
            prs = link_prs_to_jira(jira_keys, config)
            pr_count = sum(1 for v in prs.values() if v)
            print(f"✅ Linked {pr_count} PRs")
        except Exception as e:
            print(f"⚠️  Could not link PRs: {e}\n   Proceeding without PR data")

    # Step 3: Analysis summary
    major = sum(1 for t in tickets if t['type'] in ['story', 'epic', 'feature'])
    bugs = sum(1 for t in tickets if 'bug' in t['type'])
    updates = len(tickets) - major - bugs

    print(f"\n📊 RELEASE ANALYSIS:")
    print(f"   Total tickets : {len(tickets)}")
    print(f"   Major Features: {major}")
    print(f"   Other Updates : {updates}")
    print(f"   Bug Fixes     : {bugs}")

    # Step 4: Generate prompt
    print("\n🤖 Generating Claude prompt...")
    prompt = generate_claude_prompt(tickets, prs, config)

    # Step 5: Save prompt
    release_date = extract_release_date(args.csv_file)
    prompt_filename = f"Release_{release_date}_PROMPT.txt"
    prompt_path = Path(config['paths']['prompts_folder']) / prompt_filename

    with open(prompt_path, 'w', encoding='utf-8') as f:
        f.write(prompt)

    print(f"✅ Prompt saved: {prompt_path}")

    # Step 6: Instructions + inline prompt
    response_filename = f"Release_{release_date}_RESPONSE.txt"
    print(f"""
{"="*70}
🚀 NEXT STEPS:
{"="*70}

  1. COPY the prompt printed below
  2. OPEN  https://claude.ai
  3. PASTE the prompt and click Send (wait ~1-2 min)
  4. COPY Claude's full response
  5. SAVE it to:  responses/{response_filename}
  6. RUN:  python -m src.main --convert-response responses/{response_filename}
  7. 📁  .docx file saved to Google Drive!

{"-"*70}
PROMPT TO PASTE INTO CLAUDE:
{"-"*70}

{prompt}

{"-"*70}
""")


def convert_response(response_file: str, config: dict):
    """Convert a saved Claude response to a .docx file."""
    if not Path(response_file).exists():
        print(f"❌ Error: Response file not found: {response_file}")
        sys.exit(1)

    print(f"📝 Converting response to .docx...")

    with open(response_file, 'r', encoding='utf-8') as f:
        response = f.read()

    release_date = extract_release_date(response_file)
    output_path = response_to_docx(response, release_date, config)

    print(f"✅ Saved: {output_path}")
    print(f"\n📋 NEXT STEPS:")
    print(f"   1. Open in Google Docs: {output_path}")
    print(f"   2. Review and edit")
    print(f"   3. Done!")


if __name__ == "__main__":
    if "--convert-response" in sys.argv:
        idx = sys.argv.index("--convert-response")
        if idx + 1 >= len(sys.argv):
            print("❌ Error: --convert-response requires a file path argument")
            sys.exit(1)
        cfg = load_config("config.yaml")
        ensure_folders(cfg)
        convert_response(sys.argv[idx + 1], cfg)
    else:
        main()

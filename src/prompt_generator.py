"""Generate the prompt to paste into Claude"""

from typing import Dict, List, Optional

from src.jira_loader import categorize_tickets


def generate_claude_prompt(
    tickets: List[Dict],
    prs: Dict[str, Optional[dict]],
    config: dict,
) -> str:
    """
    Build a complete prompt ready to paste into the Claude web interface.

    Includes the system prompt from config, structured ticket data grouped
    by category, and instructions for the output format.
    """
    system_prompt = config.get('system_prompt', '').strip()
    categorized = categorize_tickets(tickets)
    data_section = _build_data_section(categorized, prs)

    return f"""{system_prompt}

---

## RELEASE TICKET DATA

{data_section}

---

## INSTRUCTIONS

Please generate the complete release notes following the structural requirements specified above.

Requirements:
1. Use the exact header format: [Month Day, Year]: [Main Feature 1], [Main Feature 2]
2. Include all major features with emoji headers and explanations
3. Include all updates in the "Other Updates" section (specific, not generic)
4. Include all bug fixes with component name and issue key
5. Bold all UI element names (e.g., **Invoice Only**, **Current ($)**)
6. Explain "why it matters" for each major feature from an operational perspective
7. Use active verbs: Introduced, Resolved, Fixed, Triggers, Updated, etc.
8. Maintain the operationally authoritative, narrative tone specified above

Generate the release notes now:
"""


def _build_data_section(categorized: dict, prs: dict) -> str:
    sections = []

    if categorized['major_features']:
        sections.append("### MAJOR FEATURES\n")
        for ticket in categorized['major_features']:
            sections.append(_format_ticket(ticket, prs))

    if categorized['other_updates']:
        sections.append("\n### OTHER UPDATES\n")
        for ticket in categorized['other_updates']:
            sections.append(_format_ticket(ticket, prs))

    if categorized['bug_fixes']:
        sections.append("\n### BUG FIXES\n")
        for ticket in categorized['bug_fixes']:
            sections.append(_format_ticket(ticket, prs))

    return "\n".join(sections)


def _format_ticket(ticket: dict, prs: dict) -> str:
    key = ticket['key']
    lines = [f"- **{key}**: {ticket['title']}"]

    if ticket['description']:
        lines.append(f"  Description: {ticket['description']}")

    pr_info = prs.get(key) if prs else None
    if pr_info:
        lines.append(f"  GitHub PR: {pr_info['title']}")
        if pr_info.get('description'):
            snippet = pr_info['description'][:200]
            lines.append(f"  PR Details: {snippet}{'...' if len(pr_info['description']) > 200 else ''}")

    return "\n".join(lines)

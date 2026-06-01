"""Load Jira tickets from CSV export"""

import csv
from pathlib import Path
from typing import List, Dict


def load_tickets_from_csv(csv_filepath: str) -> List[Dict]:
    """
    Load Jira tickets from a CSV export.

    Expected CSV columns (from Jira export):
      Key, Summary, Description, Type, Status

    Only tickets with status Done/Resolved/Closed are included.
    """
    tickets = []

    try:
        with open(csv_filepath, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)

            for row in reader:
                key = (row.get('Key') or row.get('key') or '').strip()
                summary = (row.get('Summary') or row.get('summary') or '').strip()
                description = (row.get('Description') or row.get('description') or '').strip()
                issue_type = (row.get('Type') or row.get('type') or '').strip()
                status = (row.get('Status') or row.get('status') or '').strip()

                if not key or not summary:
                    continue

                if status.lower() not in ['done', 'resolved', 'closed']:
                    continue

                tickets.append({
                    'key': key,
                    'title': summary,
                    'description': description,
                    'type': issue_type.lower(),
                    'status': status,
                })

    except Exception as e:
        print(f"❌ Error loading CSV: {e}")
        raise

    return tickets


def categorize_tickets(tickets: List[Dict]) -> Dict[str, List[Dict]]:
    """
    Split tickets into major features, other updates, and bug fixes.

    Returns:
        {'major_features': [...], 'other_updates': [...], 'bug_fixes': [...]}
    """
    categorized = {
        'major_features': [],
        'other_updates': [],
        'bug_fixes': [],
    }

    for ticket in tickets:
        t = ticket['type'].lower()
        if 'bug' in t:
            categorized['bug_fixes'].append(ticket)
        elif t in ['story', 'epic', 'feature']:
            categorized['major_features'].append(ticket)
        else:
            categorized['other_updates'].append(ticket)

    return categorized

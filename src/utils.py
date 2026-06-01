"""Utility functions"""

import yaml
from pathlib import Path
import re
from datetime import datetime


def load_config(config_file: str) -> dict:
    """Load configuration from YAML file"""
    with open(config_file, 'r') as f:
        return yaml.safe_load(f)


def extract_release_date(filepath: str) -> str:
    """
    Extract release date from filepath.

    Examples:
      exports/Release_20260512.csv  -> 2026-05-12
      exports/Release_2026-05-12.csv -> 2026-05-12
    """
    filename = Path(filepath).stem

    match = re.search(r'Release_(\d{4})(\d{2})(\d{2})', filename)
    if match:
        return f"{match.group(1)}-{match.group(2)}-{match.group(3)}"

    match = re.search(r'Release_([\d\-]+)', filename)
    if match:
        return match.group(1)

    return filename


def ensure_folders(config: dict):
    """Create necessary folders if they don't exist"""
    folders = [
        config['paths']['exports_folder'],
        config['paths']['prompts_folder'],
        config['paths']['responses_folder'],
    ]
    for folder in folders:
        Path(folder).mkdir(parents=True, exist_ok=True)


def format_date_friendly(date_str: str) -> str:
    """Convert 2026-05-12 to May 12, 2026"""
    try:
        dt = datetime.strptime(date_str, '%Y-%m-%d')
        return dt.strftime('%B %d, %Y')
    except Exception:
        return date_str

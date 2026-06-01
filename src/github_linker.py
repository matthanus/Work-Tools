"""Link GitHub PRs to Jira tickets"""

from typing import Dict, List, Optional


def link_prs_to_jira(jira_keys: List[str], config: dict) -> Dict[str, Optional[dict]]:
    """
    Search GitHub PRs for titles containing each Jira key.

    Returns a dict mapping each Jira key to PR metadata (or None if not found).
    Skips GitHub entirely if token or repo are not configured.
    """
    github_token = config.get('github', {}).get('token', '').strip()
    github_repo = config.get('github', {}).get('repo', '').strip()

    if not github_token or not github_repo:
        return {key: None for key in jira_keys}

    pr_data: Dict[str, Optional[dict]] = {key: None for key in jira_keys}

    try:
        from github import Github
        g = Github(github_token)
        repo = g.get_repo(github_repo)

        # Fetch all PRs once and scan; avoids per-key API calls
        for pr in repo.get_pulls(state='all', sort='updated', direction='desc'):
            for jira_key in jira_keys:
                if pr_data[jira_key] is None and jira_key in pr.title:
                    pr_data[jira_key] = {
                        'title': pr.title,
                        'description': pr.body or '',
                        'url': pr.html_url,
                        'merged_at': pr.merged_at,
                        'author': pr.user.login if pr.user else 'Unknown',
                    }

            # Stop early once all keys are matched
            if all(v is not None for v in pr_data.values()):
                break

    except ImportError:
        print("⚠️  PyGithub not installed — skipping PR linking")
    except Exception as e:
        print(f"⚠️  Warning: Could not connect to GitHub: {e}")

    return pr_data

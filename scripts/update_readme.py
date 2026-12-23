"""Refresh the list of latest public repos in README.md."""
import json
import os
import re
import urllib.request

START, END = "<!-- REPOS:START -->", "<!-- REPOS:END -->"
LIMIT = 6


def fetch_repos(user):
    req = urllib.request.Request(
        f"https://api.github.com/users/{user}/repos?sort=pushed&per_page=100",
        headers={"Accept": "application/vnd.github+json"},
    )
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.load(res)


def build_section(repos, user):
    """Return the section text, or "" when there are no projects to show."""
    shown = [
        r for r in repos
        if not r["fork"] and not r["archived"] and r["name"].lower() != user.lower()
    ][:LIMIT]
    if not shown:
        return ""
    lines = ["## Latest repositories", ""]
    for r in shown:
        text = " ".join((r["description"] or "").split())
        lines.append(f"- [{r['name']}]({r['html_url']})" + (f": {text}" if text else ""))
    return "\n".join(lines) + "\n"


def update(readme, section):
    if readme.count(START) != 1 or readme.count(END) != 1:
        raise SystemExit("README.md must contain each REPOS marker exactly once")
    pattern = re.escape(START) + ".*?" + re.escape(END)
    return re.sub(pattern, lambda _: f"{START}\n{section}{END}", readme, flags=re.S)


if __name__ == "__main__":
    user = os.environ["GITHUB_REPOSITORY_OWNER"]
    with open("README.md", encoding="utf-8") as f:
        old = f.read()
    new = update(old, build_section(fetch_repos(user), user))
    if new != old:
        with open("README.md", "w", encoding="utf-8") as f:
            f.write(new)

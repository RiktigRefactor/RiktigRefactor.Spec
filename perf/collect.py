#!/usr/bin/env python3
"""Rewrites the performance table in README.md from every language repo's perf/results.json.

The table sits between <!-- perf:start --> and <!-- perf:end -->, so running this again gives the same text.
See perf/README.md.
Standard library only.
"""

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request

ORGANIZATION = "RiktigRefactor"
LANGUAGES = [
    ("Python", "RiktigRefactor.Python"),
    ("C#", "RiktigRefactor.CSharp"),
    ("Java", "RiktigRefactor.Java"),
    ("TypeScript", "RiktigRefactor.TypeScript"),
    ("C++", "RiktigRefactor.CPP"),
]
COLUMNS = [("1-line", "1 line"), ("10k", "About 10,000 lines"), ("100k", "About 100,000 lines")]
START = "<!-- perf:start -->"
END = "<!-- perf:end -->"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--readme", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "README.md"))
    parser.add_argument("--results-directory", help="read <repo name>.json from here instead of from GitHub")
    args = parser.parse_args()

    rows = [render_row(name, repository, load(repository, args.results_directory)) for name, repository in LANGUAGES]
    table = "\n".join(
        ["| Language | " + " | ".join(label for _, label in COLUMNS) + " | Run |", "| --- | " + " | ".join("---" for _ in COLUMNS) + " | --- |"] + rows
    )
    with open(args.readme, encoding="utf-8", newline="") as file:
        readme = file.read()
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.DOTALL)
    if not pattern.search(readme):
        sys.exit(f"{args.readme} has no {START} ... {END} markers")
    updated = pattern.sub(lambda _: f"{START}\n\n{table}\n\n{END}", readme)
    if updated != readme:
        with open(args.readme, "w", encoding="utf-8", newline="") as file:
            file.write(updated)
    print("README.md updated" if updated != readme else "README.md already up to date")


def load(repository, results_directory):
    if results_directory:
        path = os.path.join(results_directory, f"{repository}.json")
        if not os.path.exists(path):
            return None
        with open(path, encoding="utf-8") as file:
            return json.load(file)
    url = f"https://raw.githubusercontent.com/{ORGANIZATION}/{repository}/main/perf/results.json"
    try:
        with urllib.request.urlopen(url, timeout=60) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise


def render_row(name, repository, results):
    link = f"[{name}](https://github.com/{ORGANIZATION}/{repository})"
    if results is None:
        return f"| {link} | " + " | ".join("pending" for _ in COLUMNS) + " | pending |"
    projects = {project["id"]: project for project in results["projects"]}
    cells = [render_cell(projects.get(identifier)) for identifier, _ in COLUMNS]
    return f"| {link} | " + " | ".join(cells) + f" | {render_run(results)} |"


def render_cell(project):
    if project is None:
        return "pending"
    if project["status"] != "ok":
        return f"failed: {project['error'].splitlines()[0][:80]}".replace("|", "/")
    lines = "1 line" if project["lines"] == 1 else f"{project['lines']:,} lines"
    if project.get("repository"):
        lines += f", [{project['name']}](https://github.com/{project['repository']}/tree/{project['commit']})"
    details = f"{lines}, {project['runs']} runs"
    if project["lines"] > 1:
        details += f", {project['filesEdited']} files edited"
    return f"{format_seconds(project['medianSeconds'])} ({details})"


def format_seconds(seconds):
    return f"{seconds:.2f} s" if seconds < 10 else f"{seconds:.1f} s"


def render_run(results):
    environment = results["environment"]
    date = results["generatedAt"][:10]
    if environment.get("runUrl"):
        return f"[{date}]({environment['runUrl']})"
    return f"{date}, local run on {environment['cores']} cores"


if __name__ == "__main__":
    main()

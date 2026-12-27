#!/usr/bin/env python3
"""Times a language tool's Rename on the projects named in a perf config, and writes the results as JSON.

See perf/README.md for the config format and the results format.
Standard library only.
"""

import argparse
import datetime
import glob
import json
import os
import platform
import re
import shlex
import shutil
import statistics
import subprocess
import sys
import time

SCHEMA_VERSION = 1
IGNORED_DIRECTORIES = {".git", "node_modules", "bin", "obj", "build", "dist", ".venv", "__pycache__"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, help="the language repo's perf/config.json")
    parser.add_argument("--tool", required=True, help="the command that runs the tool, with absolute paths, such as 'node /x/dist/src/cli.js'")
    parser.add_argument("--out", required=True, help="where to write the results JSON")
    parser.add_argument("--work-directory", default=".ignore/perf-work", help="where projects are checked out")
    parser.add_argument("--only", action="append", default=[], help="a project id to run; repeat for several; the default is all of them")
    parser.add_argument("--runs", type=int, help="override the number of timed runs of every project")
    args = parser.parse_args()

    config_path = os.path.abspath(args.config)
    with open(config_path, encoding="utf-8") as file:
        config = json.load(file)
    work_directory = os.path.abspath(args.work_directory)
    os.makedirs(work_directory, exist_ok=True)
    tool = shlex.split(args.tool)

    results = {
        "schemaVersion": SCHEMA_VERSION,
        "language": config["language"],
        "refactoring": "rename",
        "generatedAt": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "tool": {"name": config["toolName"], "repository": config["repository"], "commit": git_head(os.path.dirname(config_path)), "version": tool_version(tool)},
        "environment": environment(),
        "projects": [],
    }
    for project in config["projects"]:
        if args.only and project["id"] not in args.only:
            continue
        results["projects"].append(measure(project, config, tool, work_directory, args.runs))

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="\n") as file:
        json.dump(results, file, indent=2)
        file.write("\n")
    print(f"wrote {args.out}")
    return 1 if any(project["status"] != "ok" for project in results["projects"]) else 0


def measure(project, config, tool, work_directory, runs_override):
    checkout = prepare(project, work_directory)
    for command in project.get("setup", []):
        print(f"[{project['id']}] setup: {command}", flush=True)
        if subprocess.run(command, shell=True, cwd=checkout).returncode != 0:
            return fail({"id": project["id"], "name": project["name"]}, f"setup failed: {command}")
    project_directory = os.path.join(checkout, project.get("directory", "."))

    result = {
        "id": project["id"],
        "name": project["name"],
        "repository": project.get("repo"),
        "commit": project.get("commit"),
        "lines": count_lines(checkout, project.get("countPaths", ["."]), config["extensions"], project.get("countExclude")),
        "symbol": project["rename"]["description"],
    }
    rename = project["rename"]
    command = tool + [
        "rename",
        "--workspace", project["workspace"],
        "--file", rename["file"],
        "--at", f"{rename['line']}:{rename['column']}",
        "--new-name", rename["newName"],
        "--json",
    ]
    if config.get("experimental"):
        command.append("--experimental")
    command += rename.get("options", [])
    runs = runs_override or project.get("runs", config.get("runs", 5))
    timeout = project.get("timeoutSeconds", config.get("timeoutSeconds", 3600))
    seconds = []
    for index in range(runs):
        started = time.perf_counter()
        try:
            completed = subprocess.run(command, cwd=project_directory, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return fail(result, f"timed out after {timeout} seconds")
        elapsed = time.perf_counter() - started
        failure = check(completed)
        if failure:
            return fail(result, failure)
        outcome = json.loads(completed.stdout)
        result["filesEdited"] = len({edit["file"] for edit in outcome["edits"]})
        seconds.append(round(elapsed, 3))
        print(f"[{project['id']}] run {index + 1}/{runs}: {elapsed:.3f} s, {result['filesEdited']} files edited", flush=True)
    return {**result, "status": "ok", "runs": runs, "seconds": seconds, "medianSeconds": round(statistics.median(seconds), 3)}


def fail(result, error):
    print(f"[{result['id']}] failed: {error}", flush=True)
    return {**result, "status": "failed", "error": error}


def check(completed):
    try:
        outcome = json.loads(completed.stdout)
    except json.JSONDecodeError:
        outcome = None
    if outcome is None:
        return f"exit code {completed.returncode}, the output is not JSON: {(completed.stdout + completed.stderr)[-500:]}"
    if completed.returncode != 0 and outcome.get("status") == "success":
        return f"exit code {completed.returncode}: {completed.stderr[-500:]}"
    if outcome.get("status") != "success":
        reasons = "; ".join(f"{reason.get('code')}: {reason.get('message')}" for reason in outcome.get("reasons") or [])
        return f"status {outcome.get('status')}: {reasons[:500]}"
    return None


def prepare(project, work_directory):
    directory = os.path.join(work_directory, project["id"])
    if os.path.isdir(directory):
        shutil.rmtree(directory)
    os.makedirs(directory)
    if "files" in project:
        for relative_path, text in project["files"].items():
            path = os.path.join(directory, relative_path)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as file:
                file.write(text)
        return directory
    run(["git", "init", "--quiet"], directory)
    run(["git", "remote", "add", "origin", f"https://github.com/{project['repo']}"], directory)
    if "sparse" in project:
        run(["git", "sparse-checkout", "set", "--cone"] + project["sparse"], directory)
    run(["git", "fetch", "--quiet", "--depth", "1", "origin", project["commit"]], directory)
    run(["git", "checkout", "--quiet", "FETCH_HEAD"], directory)
    return directory


def count_lines(directory, paths, extensions, exclude=None):
    total = 0
    for path in paths:
        for root, directories, files in os.walk(os.path.join(directory, path)):
            directories[:] = [name for name in directories if name not in IGNORED_DIRECTORIES]
            for name in files:
                if name.endswith(tuple(extensions)) and not (exclude and re.search(exclude, name)):
                    with open(os.path.join(root, name), encoding="utf-8", errors="replace") as file:
                        total += sum(1 for line in file if line.strip())
    return total


def environment():
    run_url = None
    if os.environ.get("GITHUB_RUN_ID"):
        run_url = f"{os.environ['GITHUB_SERVER_URL']}/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{os.environ['GITHUB_RUN_ID']}"
    return {
        "os": f"{platform.system()} {platform.release()}",
        "cpu": cpu_name(),
        "cores": os.cpu_count(),
        "runner": "GitHub Actions" if run_url else "local",
        "runUrl": run_url,
    }


def cpu_name():
    try:
        with open("/proc/cpuinfo", encoding="utf-8") as file:
            for line in file:
                if line.startswith("model name"):
                    return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or "unknown"


def tool_version(tool):
    completed = subprocess.run(tool + ["--version"], capture_output=True, text=True)
    return (completed.stdout.strip() or completed.stderr.strip() or None) if completed.returncode == 0 else None


def git_head(directory):
    completed = subprocess.run(["git", "rev-parse", "HEAD"], cwd=directory, capture_output=True, text=True)
    return completed.stdout.strip() or None


def run(command, directory):
    subprocess.run(command, cwd=directory, check=True)


if __name__ == "__main__":
    sys.exit(main())

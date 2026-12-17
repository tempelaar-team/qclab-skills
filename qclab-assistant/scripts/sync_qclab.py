"""Sync local copies of QC Lab and the QC Lab skills for the qclab-assistant skill.

Clones two repositories on first use and fast-forwards them to the latest
commit of main on later uses: QC Lab itself (code and documentation sources)
and the QC Lab skills repository (which holds the sibling skills). It then
reports what the assistant needs to know: where the copies live, which commit
and version the QC Lab copy holds, whether the sibling skills are present, and
which QC Lab version (if any) is installed in the Python environment running
this script. Run it with the Python interpreter of the environment that will
run the simulations, so that the installed version reported is the one that
matters.

Exit status is 0 when the QC Lab copy is current, and 1 when it could not be
synced; then nothing stale is reported as current, and the assistant must stop.
If only the skills repository fails to sync, the report says so and marks the
siblings as missing, and the exit status stays 0.

Usage:
    python sync_qclab.py [--dest DIR] [--repo-url URL]
                         [--skills-dest DIR] [--skills-repo-url URL]

The URL options exist for testing against pre-release copies of the
repositories; in normal use, leave them at their defaults.
"""

import argparse
import importlib.metadata
import json
import pathlib
import re
import shutil
import subprocess
import sys

CACHE = pathlib.Path.home() / ".cache" / "qclab-assistant"
DEFAULT_REPO_URL = "https://github.com/tempelaar-team/qclab.git"
DEFAULT_DEST = CACHE / "qclab"
DEFAULT_SKILLS_REPO_URL = "https://github.com/tempelaar-team/qclab-skills.git"
DEFAULT_SKILLS_DEST = CACHE / "qclab-skills"
BRANCH = "main"
SIBLINGS = ("qclab-code-check", "qclab-docs")


def run_git(args, cwd=None):
    """Run a git command and return its stripped standard output."""
    result = subprocess.run(
        ["git", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=300,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip())
    return result.stdout.strip()


def same_url(url_a, url_b):
    """Return whether two repository URLs name the same repository."""

    def normalize(url):
        url = url.strip().rstrip("/")
        return url[:-4] if url.endswith(".git") else url

    return normalize(url_a) == normalize(url_b)


def sync(dest, repo_url):
    """Clone or update the copy at dest so it matches the remote main branch."""
    if (dest / ".git").is_dir():
        current_url = run_git(["remote", "get-url", "origin"], cwd=dest)
        if not same_url(current_url, repo_url):
            # A copy from another source is replaced rather than reused.
            shutil.rmtree(dest)
    if (dest / ".git").is_dir():
        run_git(["fetch", "--quiet", "origin", BRANCH], cwd=dest)
        run_git(["checkout", "--quiet", "--force", BRANCH], cwd=dest)
        run_git(["reset", "--quiet", "--hard", f"origin/{BRANCH}"], cwd=dest)
        run_git(["clean", "--quiet", "-fdx"], cwd=dest)
    else:
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists():
            shutil.rmtree(dest)
        run_git(
            ["clone", "--quiet", "--branch", BRANCH, repo_url, str(dest)]
        )


def read_version(dest):
    """Return the version string declared in the copy's pyproject.toml."""
    pyproject = dest / "pyproject.toml"
    if not pyproject.is_file():
        return None
    match = re.search(
        r'^version\s*=\s*"([^"]+)"', pyproject.read_text(), re.MULTILINE
    )
    return match.group(1) if match else None


def installed_version():
    """Return the QC Lab version installed for this interpreter, or None."""
    try:
        return importlib.metadata.version("qclab")
    except importlib.metadata.PackageNotFoundError:
        return None


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dest", type=pathlib.Path, default=DEFAULT_DEST)
    parser.add_argument("--repo-url", default=DEFAULT_REPO_URL)
    parser.add_argument(
        "--skills-dest", type=pathlib.Path, default=DEFAULT_SKILLS_DEST
    )
    parser.add_argument("--skills-repo-url", default=DEFAULT_SKILLS_REPO_URL)
    args = parser.parse_args()
    dest = args.dest.expanduser().resolve()
    skills_dest = args.skills_dest.expanduser().resolve()

    report = {"ok": False, "repo_url": args.repo_url, "path": str(dest)}
    if shutil.which("git") is None:
        report["error"] = "git is not installed or not on PATH."
        print(json.dumps(report, indent=2))
        return 1
    try:
        sync(dest, args.repo_url)
    except (RuntimeError, OSError, subprocess.TimeoutExpired) as exc:
        report["error"] = f"Could not sync {BRANCH}: {exc}"
        print(json.dumps(report, indent=2))
        return 1

    skills_report = {"repo_url": args.skills_repo_url, "path": str(skills_dest)}
    try:
        sync(skills_dest, args.skills_repo_url)
        skills_report["commit"] = run_git(["rev-parse", "HEAD"], cwd=skills_dest)
    except (RuntimeError, OSError, subprocess.TimeoutExpired) as exc:
        skills_report["error"] = f"Could not sync {BRANCH}: {exc}"

    report.update(
        {
            "ok": True,
            "branch": BRANCH,
            "commit": run_git(["rev-parse", "HEAD"], cwd=dest),
            "commit_date": run_git(
                ["log", "-1", "--format=%cs"], cwd=dest
            ),
            "main_version": read_version(dest),
            "installed_version": installed_version(),
            "python": sys.executable,
            "skills_repo": skills_report,
            "siblings_present": {
                name: "error" not in skills_report
                and (skills_dest / name / "SKILL.md").is_file()
                for name in SIBLINGS
            },
        }
    )
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())

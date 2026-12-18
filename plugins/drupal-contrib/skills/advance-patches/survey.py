"""Collect the upstream facts of drupal.org issues for the advance-patches survey.

Usage: python3 -I survey.py <output directory> <project>:<number> ...

Writes <output directory>/<project>-<number>.json per issue and prints one
summary line per issue. Reads drupal.org's api-d7 for an issue queue on
drupal.org, and git.drupalcode.org through `glab api` for work items and merge
requests.
"""

import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

DORG = "https://www.drupal.org"
GITLAB_ENV = {**os.environ, "GITLAB_HOST": "git.drupalcode.org"}

# drupal.org field_issue_status values.
STATUSES = {
    "1": "Active", "2": "Fixed", "3": "Closed (duplicate)",
    "4": "Postponed", "5": "Closed (won't fix)",
    "6": "Closed (works as designed)", "7": "Closed (fixed)",
    "8": "Needs review", "13": "Needs work",
    "14": "Reviewed & tested by the community", "15": "Patch (to be ported)",
    "16": "Postponed (maintainer needs more info)", "17": "Closed (outdated)",
    "18": "Closed (cannot reproduce)",
}


class Missing(Exception):
    """A resource that does not exist, such as an issue fork never created."""


def glab(path, paginate=True):
    """Return the JSON of a GitLab API path, with every page of a list."""
    result = subprocess.run(
        ["glab", "api", *(["--paginate"] if paginate else []), path],
        capture_output=True, text=True, env=GITLAB_ENV,
    )
    if result.returncode:
        message = (result.stderr or result.stdout).strip()
        if "404" in message:
            raise Missing(path)
        raise RuntimeError(f"glab api {path}: {message[:300]}")
    # --paginate prints one JSON document per page.
    decoder = json.JSONDecoder()
    text, position, pages = result.stdout, 0, []
    while True:
        while position < len(text) and text[position].isspace():
            position += 1
        if position == len(text):
            break
        page, position = decoder.raw_decode(text, position)
        pages.append(page)
    if len(pages) == 1:
        return pages[0]
    return [item for page in pages for item in page]


def dorg(url):
    """Return the JSON of a drupal.org api-d7 URL, retrying a failure twice."""
    error = None
    for _ in range(3):
        try:
            request = urllib.request.Request(
                url, headers={"User-Agent": "advance-patches-survey"})
            with urllib.request.urlopen(request, timeout=60) as response:
                return json.load(response)
        except Exception as exception:  # noqa: BLE001
            error = exception
    raise RuntimeError(f"{url}: {error}")


def text(html):
    """Return the text of an HTML fragment, with whitespace collapsed."""
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html or "")).strip()


def queue(project):
    """Return "gitlab" for a queue migrated to work items, else "drupal.org"."""
    result = subprocess.run(
        ["curl", "-sL", "-o", "/dev/null", "-w", "%{url_effective}",
         f"{DORG}/project/issues/{project}"],
        capture_output=True, text=True,
    )
    migrated = result.stdout.startswith("https://git.drupalcode.org/")
    return "gitlab" if migrated else "drupal.org"


def dorg_issue(number):
    """Return the issue, its comments and its files from drupal.org."""
    nodes = dorg(f"{DORG}/api-d7/node.json?nid={number}")["list"]
    if not nodes:
        raise Missing(f"node {number}")
    node = nodes[0]
    comments = []
    url = (f"{DORG}/api-d7/comment.json?node={number}"
           "&sort=cid&direction=ASC&limit=100")
    while url:
        page = dorg(url)
        for comment in page["list"]:
            body = comment.get("comment_body")
            comments.append({
                "id": comment["cid"],
                "author": comment.get("name"),
                "created": comment.get("created"),
                "body": text(body.get("value") if isinstance(body, dict) else ""),
            })
        url = page.get("next")
        if url:
            # api-d7 links to node pages without the .json extension.
            url = url.replace("/api-d7/comment?", "/api-d7/comment.json?")
    status = node.get("field_issue_status")
    return {
        "title": node.get("title"),
        "status": STATUSES.get(str(status), status),
        "version": node.get("field_issue_version"),
        "assigned": node.get("field_issue_assigned"),
        "changed": node.get("changed"),
        "summary": text((node.get("body") or {}).get("value")),
        "files": node.get("field_issue_files"),
        "comments": comments,
    }


def work_item(project_path, number):
    """Return the work item and its notes from git.drupalcode.org."""
    item = glab(f"projects/{project_path}/issues/{number}")
    notes = glab(f"projects/{project_path}/issues/{number}/notes"
                 "?per_page=100&sort=asc")
    return {
        "title": item["title"],
        "state": item["state"],
        "status": [label for label in item["labels"]
                   if label.startswith("state::")],
        "labels": item["labels"],
        "assignees": [user["username"] for user in item["assignees"]],
        "updated": item["updated_at"],
        "author": item["author"]["username"],
        "summary": item.get("description") or "",
        "comments": [
            {"id": note["id"], "author": note["author"]["username"],
             "created": note["created_at"], "system": note["system"],
             "body": note["body"]}
            for note in notes
        ],
    }


def candidate_merge_requests(project_path, project, number, migrated):
    """Return {iid: how it was found} for the issue's merge requests."""
    found = {}
    fork = f"issue%2F{project}-{number}"
    try:
        fork_project = glab(f"projects/{fork}")
        branches = glab(f"projects/{fork}/repository/branches?per_page=100")
    except Missing:
        fork_project, branches = None, []
    fork_id = fork_project and fork_project["id"]
    for branch in branches:
        # A fork copies every branch of the project when it is created; only a
        # branch committed to since then can hold work on the issue.
        committed = datetime.fromisoformat(branch["commit"]["committed_date"])
        if committed < datetime.fromisoformat(fork_project["created_at"]):
            continue
        name = urllib.parse.quote(branch["name"], safe="")
        for mr in glab(f"projects/{project_path}/merge_requests"
                       f"?state=all&per_page=100&source_branch={name}"):
            if mr["source_project_id"] == fork_id:
                found[mr["iid"]] = "issue fork"
    if migrated:
        try:
            for mr in glab(f"projects/{project_path}/issues/{number}"
                           "/related_merge_requests?per_page=100"):
                found.setdefault(mr["iid"], "related to the work item")
        except Missing:
            pass
    for mr in glab(f"projects/{project_path}/merge_requests"
                   f"?state=all&per_page=100&search={number}"):
        found.setdefault(mr["iid"], "mentions the number")
    return found


def threads(discussions):
    """Return the unresolved review threads, each with its first and last note."""
    unresolved = []
    for discussion in discussions:
        notes = [note for note in discussion["notes"] if note.get("resolvable")]
        if not notes or all(note.get("resolved") for note in notes):
            continue
        first, last = notes[0], notes[-1]
        position = first.get("position") or {}
        unresolved.append({
            "id": discussion["id"],
            "path": position.get("new_path") or position.get("old_path"),
            "line": position.get("new_line") or position.get("old_line"),
            "first": {"author": first["author"]["username"],
                      "created": first["created_at"], "body": first["body"]},
            "last": {"author": last["author"]["username"],
                     "created": last["created_at"], "body": last["body"]},
            "notes": len(notes),
        })
    return unresolved


def target_facts(project_path, branch, cache):
    """Return whether a target branch has CI, and its latest pipeline."""
    if branch not in cache:
        ref = urllib.parse.quote(branch, safe="")
        try:
            glab(f"projects/{project_path}/repository/files/.gitlab-ci.yml"
                 f"?ref={ref}")
            has_ci = True
        except Missing:
            has_ci = False
        pipelines = glab(f"projects/{project_path}/pipelines?ref={ref}&per_page=1",
                         paginate=False)
        latest = pipelines[0] if pipelines else None
        cache[branch] = {
            "has_ci": has_ci,
            "latest_pipeline": latest and {
                "id": latest["id"], "status": latest["status"],
                "sha": latest["sha"], "updated": latest["updated_at"],
                "url": latest["web_url"]},
        }
    return cache[branch]


def merge_request(project_path, iid, found_by, target_cache):
    """Return the facts of one merge request."""
    base = f"projects/{project_path}/merge_requests/{iid}"
    mr = glab(f"{base}?include_diverged_commits_count=true")
    versions = glab(f"{base}/versions")
    commits = glab(f"{base}/commits?per_page=100")
    approvals = glab(f"{base}/approvals")
    pipeline = mr.get("head_pipeline") or {}
    facts = {
        "iid": iid,
        "url": mr["web_url"],
        "found_by": found_by,
        "title": mr["title"],
        "state": mr["state"],
        "draft": mr["draft"],
        "author": mr["author"]["username"],
        "source_branch": mr["source_branch"],
        "target_branch": mr["target_branch"],
        "detailed_merge_status": mr.get("detailed_merge_status"),
        "has_conflicts": mr.get("has_conflicts"),
        "diverged_commits_count": mr.get("diverged_commits_count"),
        "updated": mr["updated_at"],
        "head_pipeline": pipeline and {
            "id": pipeline.get("id"), "status": pipeline.get("status"),
            "updated": pipeline.get("updated_at"),
            "url": pipeline.get("web_url")},
        "target": target_facts(project_path, mr["target_branch"], target_cache),
        "versions": [
            {"id": version["id"], "head": version["head_commit_sha"],
             "created": version["created_at"]}
            for version in versions
        ],
        "commits": [
            {"sha": commit["id"], "author": commit["author_name"],
             "created": commit["created_at"], "title": commit["title"]}
            for commit in commits
        ],
        "approved_by": [approval["user"]["username"]
                        for approval in approvals.get("approved_by", [])],
        "unresolved_threads": threads(
            glab(f"{base}/discussions?per_page=100")),
    }
    if mr["state"] == "merged":
        sha = mr.get("squash_commit_sha") or mr.get("merge_commit_sha") or mr["sha"]
        facts["fixing_commit"] = sha
        facts["releases"] = [
            ref["name"] for ref in glab(
                f"projects/{project_path}/repository/commits/{sha}/refs"
                "?type=tag&per_page=100")
        ]
    return facts


def survey(project, number, out):
    """Collect the facts of one issue and write them to its JSON file."""
    project_path = urllib.parse.quote(f"project/{project}", safe="")
    facts = {"project": project, "number": number, "queue": queue(project)}
    migrated = facts["queue"] == "gitlab"
    try:
        facts["issue"] = (work_item(project_path, number) if migrated
                          else dorg_issue(number))
    except Missing:
        facts["issue"] = {"error": "the issue does not resolve"}
    target_cache = {}
    found = candidate_merge_requests(project_path, project, number, migrated)
    facts["merge_requests"] = [
        merge_request(project_path, iid, found_by, target_cache)
        for iid, found_by in sorted(found.items())
    ]
    (out / f"{project}-{number}.json").write_text(json.dumps(facts, indent=1))
    issue = facts["issue"]
    mrs = ", ".join(f"!{mr['iid']} {mr['state']} ({mr['found_by']})"
                    for mr in facts["merge_requests"]) or "no merge request"
    return (f"{project}-{number}: {issue.get('status') or issue.get('error')}; "
            f"{mrs}")


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    out = Path(argv[1])
    out.mkdir(parents=True, exist_ok=True)
    issues = []
    for arg in argv[2:]:
        project, _, number = arg.partition(":")
        if not number.isdigit():
            sys.exit(f"Not <project>:<number>: {arg}")
        issues.append((project, int(number)))

    def run(issue):
        try:
            return survey(*issue, out)
        except Exception as exception:  # noqa: BLE001
            return f"{issue[0]}-{issue[1]}: FAILED: {exception}"

    with ThreadPoolExecutor(4) as executor:
        for line in executor.map(run, issues):
            print(line, flush=True)


if __name__ == "__main__":
    main(sys.argv)

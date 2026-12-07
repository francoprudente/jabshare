#!/usr/bin/env python3
"""Fetch wishlist tasks (with description and recent comments) from Jira Cloud or Data Center
as JSON. Standard library only. Same environment variables as the jira-tasks plugin."""
import argparse
import base64
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

FIELDS = "summary,description,status,priority,labels,duedate,comment"


def config():
    base = os.environ.get("JIRA_BASE_URL", "").rstrip("/")
    if not base:
        sys.exit("Missing JIRA_BASE_URL")
    pat = os.environ.get("JIRA_PAT")
    if pat:
        return base, {"Authorization": f"Bearer {pat}"}, "2"
    email, token = os.environ.get("JIRA_EMAIL"), os.environ.get("JIRA_API_TOKEN")
    if not (email and token):
        sys.exit("Missing credentials: set JIRA_EMAIL and JIRA_API_TOKEN (Cloud) or JIRA_PAT (Data Center)")
    auth = base64.b64encode(f"{email}:{token}".encode()).decode()
    return base, {"Authorization": f"Basic {auth}"}, "3"


def get(base, headers, path, params):
    url = f"{base}{path}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={**headers, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"Jira error {e.code}: {e.read().decode(errors='replace')[:500]}")
    except urllib.error.URLError as e:
        sys.exit(f"Cannot reach Jira: {e.reason}")


def text(value):
    """Flatten Atlassian Document Format (Cloud) or return plain text (DC)."""
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    out = []

    def walk(node):
        if node.get("type") == "text":
            out.append(node.get("text", ""))
        for child in node.get("content", []):
            walk(child)
        if node.get("type") in ("paragraph", "heading", "listItem"):
            out.append("\n")

    walk(value)
    return "".join(out).strip()


def search(base, headers, api, jql, limit):
    path = "/rest/api/3/search/jql" if api == "3" else "/rest/api/2/search"
    issues, token, start = [], None, 0
    while len(issues) < limit:
        params = {"jql": jql, "fields": FIELDS, "maxResults": min(100, limit - len(issues))}
        if api == "3" and token:
            params["nextPageToken"] = token
        if api == "2":
            params["startAt"] = start
        data = get(base, headers, path, params)
        batch = data.get("issues", [])
        issues += batch
        start += len(batch)
        token = data.get("nextPageToken")
        if not batch or (api == "3" and not token) or (api == "2" and start >= data.get("total", 0)):
            break
    return issues[:limit]


def task(base, issue):
    f = issue["fields"]
    status = f.get("status") or {}
    comments = (f.get("comment") or {}).get("comments", [])[-3:]
    return {
        "key": issue["key"],
        "summary": f.get("summary") or "",
        "description": text(f.get("description")),
        "status": status.get("name"),
        "done": (status.get("statusCategory") or {}).get("key") == "done",
        "priority": (f.get("priority") or {}).get("name"),
        "labels": f.get("labels") or [],
        "due": f.get("duedate"),
        "url": f"{base}/browse/{issue['key']}",
        "comments": [text(c.get("body")) for c in comments],
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--jql")
    g.add_argument("--project", help="Project key; open tasks only, in board order")
    p.add_argument("--max", type=int, default=100)
    a = p.parse_args()
    jql = a.jql or f"project = {a.project} AND statusCategory != Done ORDER BY rank ASC"
    base, headers, api = config()
    tasks = [task(base, i) for i in search(base, headers, api, jql, a.max)]
    print(json.dumps(tasks, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

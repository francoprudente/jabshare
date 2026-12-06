#!/usr/bin/env python3
"""Read tasks from Jira Cloud or Data Center. Standard library only."""
import argparse
import base64
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

DEFAULT_JQL = "assignee = currentUser() AND statusCategory != Done ORDER BY priority DESC, updated DESC"
FIELDS = "summary,status,priority,assignee,duedate,updated,issuetype"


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


def search(base, headers, api, jql, limit):
    # Cloud uses /rest/api/3/search/jql; Data Center uses /rest/api/2/search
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


def row(issue):
    f = issue["fields"]
    name = lambda x: (x or {}).get("name") or (x or {}).get("displayName") or "-"
    return {
        "key": issue["key"],
        "type": name(f.get("issuetype")),
        "summary": f.get("summary"),
        "status": name(f.get("status")),
        "priority": name(f.get("priority")),
        "assignee": name(f.get("assignee")),
        "due": f.get("duedate") or "-",
        "updated": (f.get("updated") or "")[:10],
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--jql", default=DEFAULT_JQL)
    p.add_argument("--issue", help="Show one issue, e.g. PROJ-123")
    p.add_argument("--max", type=int, default=50)
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    base, headers, api = config()

    if a.issue:
        f = get(base, headers, f"/rest/api/{api}/issue/{urllib.parse.quote(a.issue)}",
                {"fields": FIELDS + ",description,comment"})
        r = row(f)
        r["url"] = f"{base}/browse/{f['key']}"
        r["description"] = text(f["fields"].get("description"))
        comments = (f["fields"].get("comment") or {}).get("comments", [])[-5:]
        r["comments"] = [{"author": (c.get("author") or {}).get("displayName"),
                          "created": c.get("created", "")[:10], "body": text(c.get("body"))} for c in comments]
        if a.json:
            print(json.dumps(r, indent=2, ensure_ascii=False))
        else:
            print(f"{r['key']} [{r['status']}] {r['summary']}\n{r['url']}\n"
                  f"Type: {r['type']}  Priority: {r['priority']}  Assignee: {r['assignee']}  Due: {r['due']}\n\n"
                  f"{r['description']}")
            for c in r["comments"]:
                print(f"\n— {c['author']} ({c['created']}): {c['body']}")
        return

    rows = [row(i) for i in search(base, headers, api, a.jql, a.max)]
    if a.json:
        print(json.dumps(rows, indent=2, ensure_ascii=False))
        return
    if not rows:
        print("No issues found.")
        return
    print(f"{len(rows)} issue(s) — JQL: {a.jql}\n")
    for r in rows:
        print(f"{r['key']:<12} {r['status']:<15} {r['priority']:<8} due {r['due']:<10} {r['summary']}")


if __name__ == "__main__":
    main()

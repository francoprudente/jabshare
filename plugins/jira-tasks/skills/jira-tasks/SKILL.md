---
name: jira-tasks
description: Read tasks and issues from Jira (Cloud or Data Center) with JQL. Use when the user asks for their Jira tasks, open issues, a sprint's tickets, a specific issue key (e.g. PROJ-123), or anything they call "task su Jira" / "i miei ticket".
---

# Jira tasks

Read-only access to Jira through its REST API, using `scripts/jira_tasks.py` (Python 3, standard library only).

## Configuration

The script reads these environment variables:

| Variable | Required | Notes |
|---|---|---|
| `JIRA_BASE_URL` | yes | e.g. `https://yourcompany.atlassian.net` or your Data Center URL |
| `JIRA_EMAIL` + `JIRA_API_TOKEN` | Cloud | API token from https://id.atlassian.com/manage-profile/security/api-tokens |
| `JIRA_PAT` | Data Center | Personal Access Token (used instead of email + token) |

If a variable is missing, the script says which one. Tell the user to set it in their shell or in `~/.claude/settings.json` under `"env"`. Never ask the user to paste a token into the chat.

## Usage

```bash
# My open tasks (default)
python3 "${CLAUDE_PLUGIN_ROOT}/skills/jira-tasks/scripts/jira_tasks.py"

# Any JQL
python3 "${CLAUDE_PLUGIN_ROOT}/skills/jira-tasks/scripts/jira_tasks.py" --jql 'project = PROJ AND sprint in openSprints()'

# One issue, with description and recent comments
python3 "${CLAUDE_PLUGIN_ROOT}/skills/jira-tasks/scripts/jira_tasks.py" --issue PROJ-123

# Raw JSON for further processing
python3 "${CLAUDE_PLUGIN_ROOT}/skills/jira-tasks/scripts/jira_tasks.py" --json --max 100
```

## Useful JQL

- My open tasks: `assignee = currentUser() AND statusCategory != Done ORDER BY priority DESC, updated DESC`
- Current sprint: `project = PROJ AND sprint in openSprints()`
- Overdue: `assignee = currentUser() AND duedate < now() AND statusCategory != Done`
- Updated this week: `assignee = currentUser() AND updated >= startOfWeek()`

## How to answer

1. Translate the user's request into JQL; default to "my open tasks".
2. Run the script and present results grouped by status or priority: key, summary, status, due date.
3. Point out overdue and high-priority items first.
4. This skill only reads. Do not create, transition or comment on issues unless the user explicitly asks, and then confirm before doing it.

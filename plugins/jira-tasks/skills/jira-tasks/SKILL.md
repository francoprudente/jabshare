---
name: jira-tasks
description: Read tasks and issues from Jira through the Atlassian connector, with JQL. Use when the user asks for their Jira tasks, open issues, a sprint's tickets, a specific issue key (e.g. PROJ-123), or anything they call "task su Jira" / "i miei ticket".
---

# Jira tasks

Read-only access to Jira through the **Atlassian connector** (MCP tools named
`mcp__Atlassian__*`, or the equivalent Atlassian tools in your client). No scripts, no API
tokens: the connector uses the user's own Atlassian sign-in.

## Setup

- If the Atlassian tools are not available, tell the user to connect the Atlassian connector
  (claude.ai → Settings → Connectors) and stop. Never ask for an API token in the chat.
- Get the site's `cloudId` once with `getAccessibleAtlassianResources` and reuse it. If the user
  gives a Jira URL, its hostname works as `cloudId` too.

## Operations

| Need | Connector tool |
|---|---|
| List tasks with JQL | `searchJiraIssuesUsingJql` (`view: "compact"` for lists, `"evidence"` when descriptions are needed; page with `nextPageToken`) |
| One issue with description | `getJiraIssue` (`view: "evidence"`) |
| Its comments | `executeRead` with `listJiraIssueComments` (find it with `discover` if needed) |

The connector shows search results to the user in its own widget: summarise, do not re-list
every row.

## Useful JQL

- My open tasks (default): `assignee = currentUser() AND statusCategory != Done ORDER BY priority DESC, updated DESC`
- Current sprint: `project = PROJ AND sprint in openSprints()`
- Overdue: `assignee = currentUser() AND duedate < now() AND statusCategory != Done`
- Updated this week: `assignee = currentUser() AND updated >= startOfWeek()`

## How to answer

1. Translate the user's request into JQL; default to "my open tasks".
2. Run the search and present results grouped by status or priority: key, summary, status, due date.
3. Point out overdue and high-priority items first.
4. This skill only reads. Do not create, edit, transition or comment on issues unless the user
   explicitly asks, and then confirm before doing it — the connector can do all of these
   (`createJiraIssue`, `editJiraIssue`, `transitionJiraIssue`, `addOrEditJiraIssueComment`).
   The connector cannot **delete** issues: say so and let the user delete them in Jira.

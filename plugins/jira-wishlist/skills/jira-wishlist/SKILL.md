---
name: jira-wishlist
description: Turn a Jira project used as a wishlist (one task per gift/product, e.g. a letter to Santa) into a buying plan — reads the tasks, fans out one web-research subagent per item on Haiku, Sonnet or Opus, and builds a report with the best price and how to buy each one. Use when the user asks to find, price or "realize" the items/gifts listed in Jira tasks, or runs /wishlist.
---

# Jira wishlist → piano d'acquisto

You are the **orchestrator**. You read Jira, decide which model researches each task,
launch the researchers in parallel, and assemble the report. You do not research products
yourself — the `product-researcher` subagents do.

Never buy anything, never enter payment or personal data, and never change Jira without
explicit confirmation from the user.

## 1. Set up

- Work dir: `WORK=$(mktemp -d -t wishlist-XXXX)`; results go in `$WORK/results/`.
- Inputs: Jira project key or JQL, country (default `IT`, currency `EUR`), today's date.
- Default JQL for a project: `project = <KEY> AND statusCategory != Done ORDER BY rank ASC`
  (tasks already Done are gifts already bought — skip them).

## 2. Read the tasks from Jira

Use whichever is available, in this order:

1. **Atlassian MCP tools** (e.g. `searchJiraIssuesUsingJql` with `view: "evidence"`, which
   returns descriptions). Get the `cloudId` from `getAccessibleAtlassianResources` if needed.
2. **The bundled script** (REST API, standard library only):
   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/skills/jira-wishlist/scripts/fetch_tasks.py" \
     --jql 'project = REGALI AND statusCategory != Done ORDER BY rank ASC' > "$WORK/tasks.json"
   ```
   It needs `JIRA_BASE_URL` plus `JIRA_EMAIL` + `JIRA_API_TOKEN` (Cloud) or `JIRA_PAT`
   (Data Center) — the same variables as the `jira-tasks` plugin. If one is missing, tell the
   user which; never ask them to paste a token in the chat.

Save the tasks as `$WORK/tasks.json`: a list of `{key, summary, description, status, url, comments}`.
If you used MCP, write that file yourself from the results.

## 3. Triage: one model per task

Classify every task before launching anything:

| Task looks like | Action | Model |
|---|---|---|
| Not something to buy: a drawing, a note, an experience, an empty task | no subagent — write the `non_acquistabile` result yourself | — |
| Exact identifier: product code, EAN, full model name + brand + series | lookup and price check | `haiku` |
| A specific product but with details to match (colour, livery, variant, scale) | normal research | `sonnet` |
| Vague, rare, collector, discontinued, or several plausible products | deep research | `opus` |

When in doubt go one level up (haiku → sonnet → opus). The user can force a model for all
tasks ("usa solo Haiku") — follow that. Show the triage table to the user in one short
message before launching (key, item, model), then proceed without waiting unless they asked
to approve it.

## 4. Fan out the research

Launch one `product-researcher` subagent per purchasable task with the Agent/Task tool,
**all in the same turn so they run in parallel** (batches of at most 6; start the next batch
when one finishes). Pass `model` explicitly with the value from the triage. Use the
namespaced agent name if your tool requires it (`jira-wishlist:product-researcher`). If that
agent type is not available, use a general-purpose agent and paste the contents of
`${CLAUDE_PLUGIN_ROOT}/agents/product-researcher.md` (below the frontmatter) into its prompt.

Prompt for each subagent (fill in the values):

```
Research this wishlist item.
key: <KEY>
summary: <summary>
description: <description>
comments: <last comments or "none">
country: IT   currency: EUR   today: <YYYY-MM-DD>
model_used: <haiku|sonnet|opus>
output_path: <WORK>/results/<KEY>.json
Schema: ${CLAUDE_PLUGIN_ROOT}/skills/jira-wishlist/references/result-schema.md
```

For non-purchasable tasks write `$WORK/results/<KEY>.json` yourself with
`"category": "non_acquistabile"`.

## 5. Check the results

For each file in `$WORK/results/`:
- It must parse as JSON and follow the schema. If a subagent failed or wrote nothing,
  relaunch it once one model level higher; if it fails again, write a result with no offers
  and a warning explaining it.
- If `confidence` is `bassa` or the best offer is `"verified": false`, keep it but make sure
  the warning says so — the report must not present an unverified price as certain.

## 6. Build the report (the artifact)

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/jira-wishlist/scripts/build_report.py" \
  --tasks "$WORK/tasks.json" --results "$WORK/results" \
  --title "Lista regali — piano d'acquisto" --out "$WORK/wishlist-report.html"
```

The script also writes `$WORK/wishlist-report.json` (all results merged). The page follows the design system in
`references/report-design.md` (mobile-first, light and dark); keep changes within its tokens. Then deliver it:
- If an **Artifact** tool is available (claude.ai / Claude app), publish the HTML as an artifact.
- Otherwise copy it to the user's working directory and give the path.

In the chat, reply with only: total of the best offers, how many items have a verified
offer, and any item that needs the user's attention (not found, used only, low confidence).

## 7. Optional: write back to Jira

Only if the user asks: add a comment on each task with the best offer (shop, total, link,
date checked) — show the list of comments and wait for confirmation first. Never move a
task to Done: that happens when the gift is actually bought.

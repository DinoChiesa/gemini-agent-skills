---
name: gh-commit-activity
description: >-
  Generates a GitHub repository commit activity line chart (SVG) similar to
  GitHub Insights/Pulse. Use when the user asks for a GitHub activity chart,
  commit frequency graph, or repository pulse chart for a GitHub repo or local
  git repository.
---

# GitHub Commit Activity Chart

Generate a succinct report on the commit activity in a particular GitHub project, or across a GitHub account, including a line chart depicting that activity, formatted within an SVG file.

## Prerequisites

- Python 3
- For remote GitHub repositories: `gh` CLI (authenticated) or network access to `api.github.com`
- For local repositories: `git`

## Steps

1. **Resolve the target** (`--repo owner/name`, `--local <path>`, or `--user [username]`), in this order:
   - An argument or target the user passed to `/gh-commit-activity`.
   - Otherwise, infer from the current directory's `origin` remote:
     ```bash
     gh repo view --json nameWithOwner -q .nameWithOwner
     ```
   - If neither works, ask the user which repo, local path, or user to chart.

2. **Query the Emacs theme colors** once (reuse if already known this session):
   ```bash
   emacsclient --eval '(face-foreground (quote default))'
   emacsclient --eval '(face-background (quote default))'
   ```
   Use the returned hex colors (e.g. `"#eeffff"`) so the chart's text/lines and background (or transparent background) blend into the Emacs buffer. If `emacsclient` fails or times out, omit `--fg` and `--bg` in step 3 to use the script's defaults. If emacsclient does not work, then use a dark background. 

3. **Run [generate_activity_chart.py](./scripts/generate_activity_chart.py)** writing to a **timestamped filename** in a temp directory (never overwrite a fixed name like `activity.svg` in the working directory), passing `--fg` and `--bg` from step 2 if available:
   ```bash
   python ./scripts/generate_activity_chart.py --repo xenodium/agent-shell --fg "#eeffff" --bg "#263238" --output /tmp/gh-commit-activity-YYYYMMDD-HHMMSS.svg
   ```
   For a local git repository:
   ```bash
   python ./scripts/generate_activity_chart.py --local . --output /tmp/gh-commit-activity-YYYYMMDD-HHMMSS.svg
   ```
   For all GitHub activity of a user (omit username to use the authenticated `gh` user):
   ```bash
   python ./scripts/generate_activity_chart.py --user --output /tmp/gh-commit-activity-YYYYMMDD-HHMMSS.svg
   ```
4. Verify the output SVG file was created and is non-empty.

5. Display the generated SVG chart directly in your response using markdown image syntax (e.g., `![GitHub Activity Chart](file:///path/to/gh-commit-activity-YYYYMMDD-HHMMSS.svg)`). Do not just report the file path.

6. Also generate a brief report on the activity. How active is the project, how consistentg is the activity, how current? 


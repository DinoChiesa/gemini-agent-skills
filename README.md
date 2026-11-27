# gemini-agent-skills

Personal agent skills for Antigravity CLI, stored in `~/.gemini/skills`.
I borrowed the emacs{open,client} skills from [xenodium](https://github.com/xenodium/emacs-skills).

## Skills

- `apigeelint-release` — Automates the release process for apigeelint.
- `emacsclient` — Uses `emacsclient` for Emacs operations. You can tell your agent to do things in emacs (via emacsclient)
- `emacsopen` — Opens files you specify in Emacs buffers via `emacsclient`. Eg "Open my ssh config file"
- `gh-commit-activity` — Generates a GitHub repository commit activity SVG chart.
- `gh-repo-pr-issue-activity` — Analyzes GitHub repository PR and issue activity.

## Installing

Just clone the repo and copy to your `~/.gemini/skills` dir, or other skills dir for other agents.

import argparse
import datetime
import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path


def fetch_github_weekly_commits(repo: str) -> list[tuple[str, int]]:
    url = f"https://api.github.com/repos/{repo}/stats/commit_activity"
    data = None
    for attempt in range(3):
        try:
            res = subprocess.run(
                ["gh", "api", f"repos/{repo}/stats/commit_activity"],
                capture_output=True,
                text=True,
                check=True,
            )
            data = json.loads(res.stdout)
        except (FileNotFoundError, subprocess.CalledProcessError):
            req = urllib.request.Request(
                url, headers={"Accept": "application/vnd.github+json", "User-Agent": "github-activity-chart"}
            )
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))

        if isinstance(data, list) and data:
            break
        if attempt < 2:
            time.sleep(2)

    if not isinstance(data, list) or not data:
        raise RuntimeError(f"No commit activity data returned for {repo}. GitHub may still be computing stats; retry shortly.")

    weeks = []
    for entry in data:
        dt = datetime.datetime.fromtimestamp(entry["week"], tz=datetime.timezone.utc)
        weeks.append((dt.strftime("%Y-%m-%d"), int(entry["total"])))
    return weeks


def fetch_local_weekly_commits(repo_path: str) -> list[tuple[str, int]]:
    now = datetime.datetime.now(datetime.timezone.utc)
    start = now - datetime.timedelta(weeks=52)
    res = subprocess.run(
        ["git", "-C", repo_path, "log", f"--since={start.strftime('%Y-%m-%d')}", "--format=%ct"],
        capture_output=True,
        text=True,
        check=True,
    )
    timestamps = [int(line.strip()) for line in res.stdout.splitlines() if line.strip().isdigit()]

    # Align to Sunday-start weeks for the past 52 weeks
    today_sunday = now - datetime.timedelta(days=(now.weekday() + 1) % 7)
    week_starts = [
        (today_sunday - datetime.timedelta(weeks=51 - i)).replace(hour=0, minute=0, second=0, microsecond=0)
        for i in range(52)
    ]
    counts = [0] * 52
    base_ts = week_starts[0].timestamp()
    for ts in timestamps:
        idx = int((ts - base_ts) // (7 * 86400))
        if 0 <= idx < 52:
            counts[idx] += 1

    return [(ws.strftime("%Y-%m-%d"), c) for ws, c in zip(week_starts, counts)]


def fetch_user_github_activity(username: str | None = None) -> tuple[str, list[tuple[str, int]]]:
    if not username:
        res = subprocess.run(
            ["gh", "api", "user", "--jq", ".login"],
            capture_output=True,
            text=True,
            check=True,
        )
        username = res.stdout.strip()
        if not username:
            raise RuntimeError("Could not determine authenticated GitHub username via 'gh api user'.")

    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            weeks {
              firstDay
              contributionDays {
                contributionCount
              }
            }
          }
        }
      }
    }
    """
    res = subprocess.run(
        ["gh", "api", "graphql", "-f", f"query={query}", "-f", f"login={username}"],
        capture_output=True,
        text=True,
        check=True,
    )
    payload = json.loads(res.stdout)
    raw_weeks = (
        payload.get("data", {})
        .get("user", {})
        .get("contributionsCollection", {})
        .get("contributionCalendar", {})
        .get("weeks", [])
    )
    if not raw_weeks:
        raise RuntimeError(f"No GitHub contribution activity returned for user '{username}'.")

    weeks = []
    for w in raw_weeks[-52:]:
        total = sum(int(d.get("contributionCount", 0)) for d in w.get("contributionDays", []))
        weeks.append((w["firstDay"], total))
    return username, weeks


def render_svg(
    weeks: list[tuple[str, int]],
    title: str,
    y_label: str = "Commits",
    fg: str = "#ffffff",
    bg: str | None = None,
) -> str:
    width, height = 1200, 420
    pad_l, pad_r, pad_t, pad_b = 80, 35, 60, 65
    plot_w = width - pad_l - pad_r
    plot_h = height - pad_t - pad_b

    max_val = max((c for _, c in weeks), default=1) or 1
    n = len(weeks)

    points = []
    for i, (_, count) in enumerate(weeks):
        x = pad_l + (i / max(n - 1, 1)) * plot_w
        y = pad_t + plot_h - (count / max_val) * plot_h
        points.append((x, y))

    polyline = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    area = f"{pad_l:.1f},{pad_t + plot_h:.1f} {polyline} {pad_l + plot_w:.1f},{pad_t + plot_h:.1f}"

    grid_lines = []
    for frac in (0.0, 0.25, 0.5, 0.75, 1.0):
        y = pad_t + plot_h - frac * plot_h
        val = int(round(frac * max_val))
        grid_lines.append(
            f'<line x1="{pad_l}" y1="{y:.1f}" x2="{width - pad_r}" y2="{y:.1f}" stroke="#6e7681" stroke-opacity="0.4" stroke-width="1"/>'
            f'<text x="{pad_l - 12}" y="{y + 5:.1f}" text-anchor="end" font-size="14" fill="{fg}">{val}</text>'
        )

    x_labels = []
    step = max(1, n // 6)
    for i in range(0, n, step):
        x = pad_l + (i / max(n - 1, 1)) * plot_w
        label = weeks[i][0][:7]
        x_labels.append(
            f'<text x="{x:.1f}" y="{pad_t + plot_h + 24}" text-anchor="middle" font-size="14" fill="{fg}">{label}</text>'
        )

    y_axis_title_x = 24
    y_axis_title_y = pad_t + plot_h / 2
    x_axis_title_x = pad_l + plot_w / 2
    x_axis_title_y = height - 14

    bg_rect = f'  <rect width="100%" height="100%" fill="{bg}"/>\n' if bg and bg.lower() not in ("none", "transparent") else ""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif;">
{bg_rect}  <text x="{pad_l}" y="34" font-size="20" font-weight="600" fill="{fg}">{title}</text>
  <text x="{y_axis_title_x}" y="{y_axis_title_y:.1f}" text-anchor="middle" font-size="14" font-weight="600" fill="{fg}" transform="rotate(-90 {y_axis_title_x} {y_axis_title_y:.1f})">{y_label}</text>
  <text x="{x_axis_title_x:.1f}" y="{x_axis_title_y}" text-anchor="middle" font-size="14" font-weight="600" fill="{fg}">Week</text>
  {"".join(grid_lines)}
  <polygon points="{area}" fill="#2da44e" fill-opacity="0.15"/>
  <polyline points="{polyline}" fill="none" stroke="#2da44e" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>
  {"".join(x_labels)}
</svg>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate a 52-week GitHub commit activity SVG chart.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--repo", help="GitHub repository in owner/name format")
    group.add_argument("--local", help="Path to a local git repository")
    group.add_argument("--user", nargs="?", const="", help="GitHub username for all activity (defaults to authenticated gh user)")
    parser.add_argument("--output", default="activity.svg", help="Output SVG file path")
    parser.add_argument("--fg", default="#ffffff", help="Foreground (text/label) hex color")
    parser.add_argument("--bg", default=None, help="Background hex color (omit for transparent)")
    args = parser.parse_args()

    if args.repo:
        weeks = fetch_github_weekly_commits(args.repo)
        title = f"Commit Activity: {args.repo} (Last 52 Weeks)"
        y_label = "Commits"
    elif args.local:
        weeks = fetch_local_weekly_commits(args.local)
        title = f"Commit Activity: {Path(args.local).resolve().name} (Last 52 Weeks)"
        y_label = "Commits"
    else:
        username, weeks = fetch_user_github_activity(args.user or None)
        title = f"GitHub Activity: {username} (Last 52 Weeks)"
        y_label = "Contributions"

    svg = render_svg(weeks, title, y_label=y_label, fg=args.fg, bg=args.bg)
    out_path = Path(args.output)
    out_path.write_text(svg, encoding="utf-8")
    print(f"Wrote {out_path.resolve()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

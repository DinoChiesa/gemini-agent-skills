---
name: apigeelint-release
description: Automates the multi-step release process for apigeelint, including version bumping, testing, PR creation, and tagging. Use when you need to start a new release, create a release PR, or finalize a release after merging.
---

# apigeelint-release Workflow

This skill automates the release process for apigeelint across three distinct phases.

## Phase 1: Preparation (The Start)
Trigger: "I want to start a new release."

1. **Update Local State**:
   - Checkout `main`.
   - Fetch `upstream/main`.
   - Merge `upstream/main` into local `main`.
2. **Determine Version**:
   - Ask the user if this is a `patch`, `minor`, or `major` release.
   - Execute `npm version <type> --no-git-tag-version` to update `package.json` and `package-lock.json`.
   - Read the newly updated version string (e.g., `2.84.5`) from `package.json`.
3. **Branching**:
   - Create a new branch named `release-vX.Y.Z` (e.g., `release-v2.84.5`), using the version read in the previous step.

## Phase 2: Testing & PR (The Push)
Trigger: "Ready to test and create the release PR."

1. **Build & Verify**:
   - Run `npm run clean && npm run release`.
   - Verify that `package.json` and `package-lock.json` have been updated, and optionally `badge.svg` (if the test count changed).
2. **Commit & Push**:
   - Stage `package.json`, `package-lock.json`, and `badge.svg` (only if `badge.svg` was modified).
   - Commit with the message `chore(release): vX.Y.Z`, again replacing `vX.Y.Z` with the actual version string (e.g., `chore(release): v2.84.5`).
   - Push the branch to `origin` (the user's fork).
3. **GitHub Pull Request & CI**:
   - Use `gh pr create` to create a PR using that recently pushed commit against `apigee/apigeelint:main`.
   - Provide the PR link to the user.
   - Run `gh pr checks --watch` to monitor the status of GitHub Actions in real-time.
   - If tests fail, notify the user.
   - If tests pass, instruct the user to manually merge the PR via the GitHub UI, then proceed to Phase 3 once merged.

## Phase 3: Finalization (The Tag)
Trigger: "The release PR has been merged, let's tag and finalize."

1. **Sync local branches**:
   - Checkout `main`.
   - Fetch `upstream/main`.
   - Merge `upstream/main` into local `main`.
   - Push `main` to `origin/main` .
2. **Tag the updated branch**:
   - Checkout `main`.
   - Create a signed/annotated tag: `git tag -a vX.Y.Z -m "Release vX.Y.Z"`. again replacing `vX.Y.Z` with the actual version string.
3. **Push the Tag
   - Push the tag to `upstream`: `git push upstream vX.Y.Z`. (again replacing `vX.Y.Z` with the actual version string)
4. **Create a Release**:
   - Create a GitHub Release: `gh release create vX.Y.Z --repo apigee/apigeelint --title "vX.Y.Z" --notes "Release vX.Y.Z"`. (again replacing `vX.Y.Z` with the actual version string)
5. **Completion**:
   - Remind the user that the GitHub Action will automatically publish to npm.

## Required Tools
- `npm`
- `git`
- `gh` (GitHub CLI) - If not on PATH, use `"C:\Program Files\GitHub CLI\gh.exe"`.

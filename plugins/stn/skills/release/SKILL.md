---
name: release
description: Cut a release from develop on release/X.Y.Z, which computes the version from the commits, bumps the version files, validates every component, writes the changelog section, pushes and opens the pull request into master. After a release or hotfix pull request is merged, `finish` tags the version on master, opens the back-merge into develop and publishes the release notes.
argument-hint: [X.Y.Z | finish [X.Y.Z]]
disable-model-invocation: true
---

# Release

Arguments: $ARGUMENTS

Follow `${CLAUDE_PLUGIN_ROOT}/references/principles.md`, `${CLAUDE_PLUGIN_ROOT}/references/git-flow.md` and `${CLAUDE_PLUGIN_ROOT}/references/releasing.md`. When the first argument is `finish`, go to Finish. Otherwise, cut a release.

## Cut a release

### 1. Prepare

1. Stop and ask if tracked files have uncommitted changes. Run `git fetch origin --tags`. `origin/develop` and `origin/master` must exist. Without a remote, use the local branches and say that the pull request cannot be opened.
2. Look for an open release: a `release/*` branch, local or on the remote, that `stn-release merged <branch> origin/master` does not find merged. For the same version, continue it from the first step it has not done. For another version, stop: git flow has one release at a time.
3. `features/wip/` must be empty on `develop`. A folder there is a feature that was merged before stn:close archived it: name it and ask.
4. Run `stn-release changes origin/master origin/develop`. When there is nothing to release, say so and stop.

### 2. Choose the version

The version given, or else `stn-release next origin/master origin/develop`, with `--initial <the version the version files hold>` when there is no tag yet. A given version must be greater than the last tag. Unless the user gave it, show the version, its reason and the changes, and ask the user to confirm it before going on.

### 3. Branch and bump

1. `git switch --no-track -c release/X.Y.Z origin/develop`.
2. The version files: the `Release` section of `PATTERNS.md`, or else find them, confirm them with the user and write the section, as `releasing.md` says.
3. Bump the version and commit it: `chore(release): bump the version to X.Y.Z`. Without version files, as in a Go service, there is nothing to bump: the tag is the version.

### 4. Validate

For each component of the `Stack` section of `PATTERNS.md`, invoke its adapters with the Skill tool (`${CLAUDE_PLUGIN_ROOT}/references/adapters.md`), passing the component path, the base `origin/master` and the changed files, `git diff --name-only --diff-filter=d origin/master...HEAD`:

1. `test`: every test passes, with the race check, and both coverage thresholds of `${CLAUDE_PLUGIN_ROOT}/references/layers-and-gates.md` pass for the release's changed files and for the whole component.
2. `build`: the build, lint and static analysis pass, and the application starts locally and answers the smoke checks of the features and fixes the release carries, which are the `GATE:` checks of their tasks.

Keep each check with its command and result for the pull request. When a check fails, stop and report it: a release does not fix code. Offer the fix: stn:fix on `develop`, then, once its pull request is merged, `git cherry-pick -x` of its commits onto the release branch, the validation again, and stn:changelog again.

### 5. Changelog and pull request

1. Invoke stn:changelog for `release/X.Y.Z` with the Skill tool. It writes and commits the section of the version.
2. Push the branch: `git push -u origin release/X.Y.Z`.
3. Open the pull request into `master`, titled `chore(release): X.Y.Z`, with the body of `${CLAUDE_SKILL_DIR}/templates/pull-request.md` written in a temporary file outside the repository:
   - GitHub: `gh pr create --base master --head release/X.Y.Z --title <title> --body-file <file>`.
   - GitLab: `glab mr create --source-branch release/X.Y.Z --target-branch master --title <title> --description-file <file> --yes`.
   - Without the host's CLI, or when it is not authenticated, print the title, the address to open it (`https://github.com/<owner>/<repo>/compare/master...release/X.Y.Z?expand=1` on GitHub) and the body itself, in a fenced code block that can be copied as it is, not only the path of its file.
4. Report the version and its reason, the changelog entries, the validation results and the pull request. Next step: the user reviews the pull request and merges it with a merge commit, then runs `/stn:release finish X.Y.Z`.

## Finish

Run it after the pull request of a release or hotfix branch was merged into `master`. Merging is the user's decision: never merge it yourself.

1. **The branch**: `release/X.Y.Z` for the version given, or else the current branch when it is a `release/*` or `hotfix/*` branch. Otherwise, ask which one.
2. **The version**: run `git fetch origin --tags`. It is the newest section of `CHANGELOG.md` on the branch: `git show origin/<branch>:CHANGELOG.md`.
3. **The commit to tag**: `stn-release merged origin/<branch> origin/master`.
   - When it is not merged and its pull request is still open, stop: ask the user to merge it first.
   - When the pull request was squashed or rebased into `master`, which `gh pr list --head <branch> --base master --state merged --json number,mergeCommit` shows, tag its merge commit, and warn that the back-merge must come from `master`, since the branch's own commits are not on it.
4. **The tag**: when `vX.Y.Z` already exists, locally or in `git ls-remote --tags origin`, on that commit, this step is done; on another commit, stop and tell the user. Otherwise run `git tag -a vX.Y.Z -m "vX.Y.Z" <commit>`, with `-s` when the repository signs (`releasing.md`), and push it with `git push origin vX.Y.Z`.
5. **The back-merge**: into `develop`, or, for a hotfix, into the open `release/*` branch when there is one. When `git rev-list --count origin/<target>..origin/<branch>` is 0, it is done. When a pull request from the branch into the target is open, report it. Otherwise open one, titled `chore(release): merge X.Y.Z into <target>`, whose body says what comes back: the version bump, the changelog and the fixes. It too is merged with a merge commit. When the host reports conflicts, name the files and leave their resolution to the user, on the pull request.
6. **The release notes**: when the project already publishes releases on its host (`gh release list --limit 1` shows one), or the user asks, publish this one with the version's section of `CHANGELOG.md`, written to a temporary file: `gh release create vX.Y.Z --verify-tag --title vX.Y.Z --notes-file <file>`. Otherwise, mention that it can be done.
7. **Report** the tag and its commit, the back-merge pull request and the published release. Delete the release or hotfix branch only if the user asks, once the back-merge is merged.

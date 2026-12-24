# Git flow

## Branches

| Branch | Created from | Merged into | Created by |
|---|---|---|---|
| `master` | | | production: every commit on it is a released version |
| `develop` | `master` | | integration: finished features and fixes |
| `feature/<id>` | `develop` | `develop` | stn:open |
| `fix/<slug>` | `develop` | `develop` | stn:fix |
| `chore/<slug>` | `develop` | `develop` | stn:document, stn:init, stn:new-rule |
| `release/X.Y.Z` | `develop` | `master`, then back into `develop` | stn:release |
| `hotfix/<slug>` | `master` | `master`, then back into `develop`, or into the open `release/*` branch if there is one | stn:hotfix |

- Nothing is committed directly to `master` or `develop`: every change reaches them through a pull request.
- A change that is neither a feature nor a fix goes on a `chore/<slug>` branch, such as the documents of existing code, the setup of the project for `stn`, or a project rule.
- What is merged into `develop` reaches `master` only through a release branch. Only hotfixes go to `master` without one.
- The **base** of a branch is the branch its pull request goes into: `develop` for `feature/*`, `fix/*` and `chore/*`, `master` for `release/*` and `hotfix/*`: `stn-feature base` prints it for the current branch. Compare a branch with `origin/<base>` (`git diff origin/<base>...HEAD`), or with the local base when there is no remote.

## Branch names

- English, lowercase ASCII, kebab-case after the prefix.
- At most 40 characters, prefix included. Shorten by dropping filler words, never by cutting a word in half.
- Before creating a branch, run `git fetch origin`, start from `origin/<base>`, and check that the name is free locally and on the remote.
- Create it with `git switch --no-track -c <branch> origin/<base>`, so it does not track its base, and set its upstream on the first push (`git push -u origin <branch>`).
- A reopened feature gets a new branch named after its id, `feature/<id>`. If that name is taken, add a short suffix that describes the change: `feature/007-session-refresh-ttl`.

## Commits

Commit the way a senior engineer does:

- **Cohesive, working units.** A commit is one small, self-contained change that makes sense on its own and leaves the code working: it builds and its tests pass. Unrelated changes go in separate commits.
- **Driven by the code, not by the workflow.** Commits do not follow the SDD steps or the tasks: there is no commit per task and no commit per step. A task may take several commits; one commit may serve two tasks when the change is a single unit.
- **Frequent, with judgment.** Commit as soon as a coherent unit works. No big-bang commit with the whole feature, and no noise commits such as "wip" or "fix typo": fold a small correction into the unpushed commit it belongs to (`git commit --amend` for the last one).
- **Pushed regularly.** Push the branch after meaningful progress, so the work is backed up and CI can run.
- **Useful in git.** Each commit can be reverted, cherry-picked or bisected on its own.

Messages follow [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/), in English and in the imperative mood:

```text
<type>(<scope>): <summary, at most 72 characters>

<body: why the change was made, when that is not obvious>

<footers: BREAKING CHANGE: ..., Refs: ...>
```

- `type`: `feat`, `fix`, `perf`, `refactor`, `test`, `docs`, `build`, `ci`, `chore`, `style` or `revert`.
- A breaking change has `!` after the type or scope and a `BREAKING CHANGE:` footer.
- Feature documentation (`features/wip/<id>/`) goes in the commit of the code it describes, or in a `docs(<id>): ...` commit at a natural checkpoint.
- Stage files by name and read the staged diff before committing. Never commit secrets, credentials, `docs/raw/` or `.stn/`.
- Sign commits whenever the repository signs them (`commit.gpgsign`) or requires signed commits, and never bypass signing (`--no-gpg-sign`). If signing fails, or a repository that requires signatures has no signing key configured, stop and tell the user instead of committing unsigned.
- Never rewrite history that was already pushed.

## Pull requests

| Branch | Pull requests into | After the merge |
|---|---|---|
| `feature/*`, `fix/*`, `chore/*` | `develop` | |
| `release/X.Y.Z` | `master` | stn:release finish tags `vX.Y.Z` on `master` and opens the back-merge into `develop` |
| `hotfix/*` | `master` | stn:release finish tags the new patch version on `master` and opens the back-merge into `develop`, or into the open `release/*` branch |

- Title in Conventional Commits style. Body: summary, link to the feature README, test and coverage results, review results and risks.
- Use the host's CLI when it is available (`gh` for GitHub, `glab` for GitLab). Otherwise print the title, the body and the compare URL so the user can open the pull request.
- Merge `release/*` and `hotfix/*` pull requests with a merge commit, never by squashing or rebasing: the tag, the back-merge and the changelog of the next release rely on `master` holding the branch's own commits. Feature and fix pull requests can be merged as the project prefers.
- `stn` never merges a pull request: merging is a human decision.

## Versions and tags

Versions, the files that hold them, the changelog and the tags are in `releasing.md`.

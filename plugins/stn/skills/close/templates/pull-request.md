## Summary

<For a feature: what it delivers, from its README. For a fix or a hotfix: the bug, its cause and the fix, from its entry under "Fixes".>

Documents: `features/<id>/`, starting with its [README](<address of features/<id>/README.md on the branch>).

## Before and after

| | Before | After |
|---|---|---|
| <aspect> | <before> | <after> |

## Implementation

<What was built, component by component: the main changes and the files they are in, from the affected files of the README, using the tasks in tasks.json to tell what each change does. For a fix or a hotfix: what the fix changed in the code, and the tests that cover it.>

<For a feature, from its technical spec:>

Key design decisions:

- DD-<n>: <decision>, because <reason>.

<The metrics added, changed or removed, or none.>

## Tests

| Component | Tests run | New tests | Failed | Skipped | Changed files | Whole component | Race check |
|---|---|---|---|---|---|---|---|
| <component> | <n> | <n> | <n> | <n> | <%> | <%> | <passed> |

Measured on commit `<short sha>`.

## Build and smoke tests

<Each check of the latest build gate and its result. For layer 2, the pipeline run and the infrastructure checks.>

## Review

<For each perspective, code, performance and security: zero findings, the findings fixed, and the warnings left, each with `path:line`.>

## Risks

<What could go wrong after the merge, and how to undo it.>

<For a hotfix only:>

## Release

Version X.Y.Z, described in `CHANGELOG.md`. Merge with a merge commit, not by squashing or rebasing: the tag and the back-merge into `develop` rely on `master` holding the commits of this branch.

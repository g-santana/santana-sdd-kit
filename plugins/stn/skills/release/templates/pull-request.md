## Release X.Y.Z

<The section of the version in CHANGELOG.md, without its heading.>

## Validation

| Component | Tests | Coverage of the changed files | Coverage of the component | Build, lint, static analysis | Smoke tests |
|---|---|---|---|---|---|
| <component> | <passed> of <run> | <%> | <%> | <passed> | <passed> of <run> |

Run on commit `<short sha>`.

## Merging

Merge with a merge commit, not by squashing or rebasing: the tag `vX.Y.Z` and the back-merge into `develop` rely on `master` holding the commits of this branch.

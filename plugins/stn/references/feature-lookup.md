# Feature lookup

How to find the feature the user means from an id, a number, a slug, a title or a loose description, written in English or Portuguese.

## Where features live

| Stage | Path |
|---|---|
| discussed | `docs/raw/<slug>.md` |
| refined | `docs/refined/<slug>/` |
| in progress | `features/wip/<id>/`, with its workflow state in `.stn/state/<id>.md` |
| finished | `features/NNN-<slug>/` |
| documented after the fact | `features/<slug>/` |

The same feature can be at several stages at once, for example discussed, refined and in progress. Its slug links them: `docs/raw/session-refresh.md`, `docs/refined/session-refresh/` and `features/wip/007-session-refresh/` are one feature.

## Steps

When the user gives no reference, use the feature of the current branch: `feature/<name>` belongs to the folder in `features/wip/` whose name `<name>` starts with, such as `features/wip/007-session-refresh/` for `feature/007-session-refresh-ttl`. On a `fix/*` or `hotfix/*` branch, it is the feature the fix reopened, the folder in `features/wip/` (`fixes.md`). On any other branch, ask.

Otherwise, start with `stn-feature list`: it prints every feature document of the project with its stage, name, title and path.

1. **Exact match.** The reference is a path, a feature id (`007-session-refresh`), a number (`7` or `007`) or a slug (`session-refresh`) that exists at one of the paths above.
2. **Name match.** The words of the reference appear in a slug or in a document title (its first `#` heading). Documents are in English: translate Portuguese words before comparing, and try synonyms.
3. **Content match.** Search the key terms, in English and in the user's own words, in the feature documents: `README.md`, `functional-spec.md`, `technical-spec.md`, the refined items and the raw documents. Read the summaries of the strongest candidates.
4. **Decide.**
   - One candidate clearly fits: use it, and name it in one line (id or slug, title, stage) so the user can correct you.
   - Several fit: ask the user to choose. List at most five, each with its id or slug, title, stage and a one-line summary.
   - None fits: say so, and offer to look for the behavior in the code (stn:scan) or to start a discussion (stn:discuss).

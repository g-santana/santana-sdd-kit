# Code search

How to find where the project does something: a feature, a behavior, a business rule or a technical mechanism. stn:classify, stn:scan, stn:explain and stn:document search this way.

## Terms

Write down what you are looking for in one sentence, and its key terms: domain nouns, actions, entities, endpoints, events, screens and commands. Translate Portuguese terms into English, since the code and the documents are in English, and add synonyms. For a technical mechanism, add the names it has in the libraries and APIs of the project's stack (the `Stack` section of `PATTERNS.md`): for a two-phase commit, `prepare`, `XA` and `PREPARE TRANSACTION`.

## Where to search

- **Feature documents**: run `stn-feature list` (`feature-lookup.md`), then search the key terms in `features/` and `docs/refined/`. Their business rules (`BR-n`), edge cases (`EC-n`) and design decisions (`DD-n`) say what a feature is meant to do, and the `files` of its `tasks.json` and the affected files of its `README.md` say where the code is.
- **Directory tree**: packages, modules, folders and files whose names match the key terms.
- **Code**: the key terms and their variants (camelCase, snake_case, kebab-case, plurals) in identifiers, routes and handlers, SQL and migrations, events and topics, configuration keys, CLI commands, UI routes and test names.

Search the files git tracks: the Grep and Glob tools skip what `.gitignore` ignores, such as dependencies and build output. Leave out generated and vendored code unless the question is about it.

## Confirming

Read the code of each serious candidate until you can say what it does. A name match is not a match: a function named after the behavior may do something else, and the behavior may live in code named otherwise.

- Follow the code from an entry point, such as a route, a handler, a consumer, a scheduled job, a command or `main`, to know that it runs and under which conditions. Code reached only from tests, behind a flag that is off, or never called does not run.
- Note `path:line` for each piece of evidence.

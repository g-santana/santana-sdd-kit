# Svelte

For front ends and full-stack applications built on Svelte 5, with SvelteKit 3 when they use it: the `svelte` and `@sveltejs/kit` dependencies. The stn-ts skills read the section they need.

## Implement

- Use runes:
  - `$state` for state;
  - `$derived` for what follows from it;
  - `$effect` only to synchronize with something outside Svelte;
  - `$props()` for props.
- SvelteKit routes live in `src/routes`:
  - `+page.svelte` for pages;
  - `+page.server.ts` for the data they load and their form actions;
  - `+server.ts` for endpoints.

  Server-only code goes in `src/lib/server`, which client code cannot import.
- SvelteKit 3 needs Node.js 22.17 or newer, Vite 8, and TypeScript 6 or 7.1. It changes three things:
  - its configuration is in `vite.config.ts`, as the options of `sveltekit({ ... })`, and `svelte.config.js` is no longer supported;
  - `$app/stores` is removed, and page state comes from `$app/state`;
  - `src/lib` is imported as `#lib`, through the `imports` field of `package.json`.
- Settings come from `$env/static/private` and `$env/dynamic/private` on the server. Only the `PUBLIC_` variables reach the browser, and they are public: never put secrets in them.

## Test

- Use Vitest with Testing Library for Svelte (`render(TodoList, { props })`), in a DOM environment. Test `load` functions and actions by calling them with a fake event.

## Build

- `svelte-check` type-checks the `.svelte` files. The templates run it in their `check` script.
- `vite build` builds the application.
  - With `@sveltejs/adapter-node`, the output is in `build/`, and `node build` starts it.
  - It listens on `HOST` (`0.0.0.0` by default) and `PORT` (3000), and accepts bodies up to `BODY_SIZE_LIMIT` (512K).
  - On `SIGTERM`, it waits up to `SHUTDOWN_TIMEOUT` seconds (30) for open requests.
  - Without that adapter, `vite preview` serves the output (`react.md`).

## Review

- `{@html ...}` with data that does not come from the code: cross-site scripting (finding).
- A secret in a `PUBLIC_` variable, in client code, or in a `+page.ts` instead of a `+page.server.ts` (finding).
- An origin in `csrf.trustedOrigins` that is not one of the application's own: that site can post forms with the user's cookies (finding).
- An `$effect` that only derives state, which is the job of `$derived`.

# React

For front ends built on React, with the `react` dependency, usually with Vite. These notes are for React 19. The stn-ts skills read the section they need.

## Implement

- Write function components and hooks. Hooks run at the top level of components and other hooks, never in conditions or loops; eslint-plugin-react-hooks checks it when the project has it.
- State:
  - It lives in the lowest component that needs it.
  - Derived values are computed during render, not copied into state.
  - An effect only synchronizes with something outside React, such as a subscription, a timer or the DOM. It cleans up after itself, and lists every value it reads in its dependencies.
- Lists render with stable keys from the data, never the index of an item that can move.
- React 19:
  - `ref` is a prop, without `forwardRef`;
  - forms submit through actions, with `useActionState` for their state and `useOptimistic` for pending updates;
  - `use` reads a promise or a context.
- With the React Compiler (`babel-plugin-react-compiler`), add no `useMemo`, `useCallback` or `memo` by hand.
- Data from the server goes through the project's data library, such as TanStack Query or the router's loaders, rather than through fetches in effects.
- Settings come from `import.meta.env`. Only the variables prefixed `VITE_` reach the browser, and they are public: never put secrets in them.

## Test

- Use Vitest with a DOM environment (`environment: "jsdom"` or `"happy-dom"`) and Testing Library.
  - `render(<TodoList />)`, then query by role and label: `screen.getByRole("button", { name: "Add" })`.
  - `@testing-library/user-event` drives the input.
  - Assert what the user sees, not the component's state.
- Fake the network at its edge, with the project's tool, such as MSW or a fake client. Wait for results with `findBy` queries, never with timers.

## Build

- The Vite templates build with `tsc -b && vite build`, into `dist/`.
- `vite preview --host 127.0.0.1 --port <port> --strictPort` serves that output. `--strictPort` fails when the port is taken, instead of moving to another one.
- The smoke test asks `/` for the page, then asks for each script and stylesheet the page links, expecting 200.

## Review

- `dangerouslySetInnerHTML` with data that does not come from the code: cross-site scripting (finding), unless a sanitizer such as DOMPurify cleans it.
- A secret in a `VITE_` variable or in the code, which ships it to every browser (finding).
- An effect with missing dependencies, a state update during render, or an effect that only derives state.
- Keys that are indexes, or no keys, in lists that change.
- A large library imported whole for one function. Or a large bundle with no route split out with `lazy`.

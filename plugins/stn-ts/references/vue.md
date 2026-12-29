# Vue

For front ends built on Vue, with the `vue` dependency, usually with Vite. These notes are for Vue 3.5. The stn-ts skills read the section they need.

## Implement

- Components are single-file components with `<script setup lang="ts">`.
  - Props are typed with `defineProps<{ title: string }>()`. Since Vue 3.5, their destructuring with defaults stays reactive.
  - Events are declared with `defineEmits`.
- Reactive state comes from `ref` and `reactive`, and derived state from `computed`, never copied by hand. `watch` is for side effects only, and stops with its component.
- Logic shared between components goes in composables (`useTodos()`), and shared state in the store the project uses, such as Pinia.
- Vue 3.5 adds `useTemplateRef("input")` for template refs, and `useId()` for ids that match between the server and the client.
- Every `v-for` has a `:key` from the data. Never put `v-if` and `v-for` on one element.
- Settings come from `import.meta.env`. Only the variables prefixed `VITE_` reach the browser, and they are public: never put secrets in them.

## Test

- Use Vitest with a DOM environment (`environment: "jsdom"` or `"happy-dom"`), and Vue Test Utils (`mount(TodoList, { props })`) or Testing Library for Vue. Assert what the user sees and the events the component emits.

## Build

- `tsc` cannot read `.vue` files: `vue-tsc` type-checks them. The Vite template builds with `vue-tsc -b && vite build`, into `dist/`. vue-tsc does not run on TypeScript 7 (`typescript.md`).
- `vite preview --host 127.0.0.1 --port <port> --strictPort` serves the output, and the smoke test is the one of `react.md`.

## Review

- `v-html` with data that does not come from the code: cross-site scripting (finding), unless a sanitizer cleans it.
- A secret in a `VITE_` variable or in the code, which ships it to every browser (finding).
- A `watch` or `watchEffect` that only derives state, which is the job of `computed`. A prop changed inside its component.
- A `v-for` without `:key`, or with the index as key in a list that changes.

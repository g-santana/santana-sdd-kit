# Package managers

How the stn-ts skills find the package manager and the Node.js version of a component, and run its tools. The lockfile decides: use the first row that matches the files of the component, or of the directories above it up to the repository root.

| The project has | Manager | Run a script | Run a tool | Install from the lockfile | Add a package |
|---|---|---|---|---|---|
| `package-lock.json` | npm | `npm run <script>` | `npx --no -- <tool>` | `npm ci` | `npm install <package>`, with `--save-dev` for tests and tools |
| `pnpm-lock.yaml` | pnpm | `pnpm run <script>` | `pnpm exec <tool>` | `pnpm install --frozen-lockfile` | `pnpm add <package>`, with `--save-dev` |
| `yarn.lock` and `.yarnrc.yml` | Yarn 2 and newer | `yarn run <script>` | `yarn <tool>` | `yarn install --immutable` | `yarn add <package>`, with `--dev` |
| `yarn.lock` alone | Yarn 1 | `yarn run <script>` | `yarn <tool>` | `yarn install --frozen-lockfile` | `yarn add <package>`, with `--dev` |
| `bun.lock` or `bun.lockb` | Bun | `bun run <script>` | `node_modules/.bin/<tool>` | `bun install --frozen-lockfile` | `bun add <package>`, with `--dev` |

- Run every script and tool from the component's directory, through the manager. Each tool is then the version the lockfile pins, from the project's `node_modules`. `npx` without `--no`, `pnpm dlx`, `yarn dlx` and `bunx` download and run a package the project does not declare. `npx --no -- <tool>` fails instead, with `npx canceled due to missing packages and no YES option`.
- With npm, put `--` before the tool's options. Without it, npx reads them as its own: `-p` is its `--package`, which it looks up in the registry, `--version` prints npm's version, and an option it does not know gets `Unknown cli config`. Likewise, `npm run <script> -- <options>` passes options to a script.
- A tool the project does not declare is used only when it is already installed on the machine (`command -v <tool>`). Never install a package without the user's approval: report the check as not run, with the command that would add it.
- When `node_modules` is missing or out of date, install from the lockfile; `npm ls --depth=0` exits 1 when it is out of date. That installs only what the project declares, at the versions it pins. `npm ci` removes `node_modules` first, and fails when `package.json` and the lockfile disagree. Change the lockfile only when the task changes a dependency, and commit it with the code.
- npm runs a package's install scripts only when `allowScripts` approves it. `npm install-scripts ls` lists the packages it held back, with their commands. Approving one runs its code on the machine, so that is the user's decision. A native module whose build script did not run fails when it loads: report it with the package.
- The `packageManager` field of `package.json`, such as `"pnpm@12.30.1"`, names the manager and its version. Corepack, which ran that version, no longer ships with Node.js 25 and newer. Use the manager on the machine, and say so when its version differs. When the manager is missing, stop and report it. Never run npm on a project with another manager's lockfile: npm ignores that lockfile and resolves other versions.
- Workspaces share one lockfile and one install, at the root. They are declared by `workspaces` in the root `package.json`, or by `pnpm-workspace.yaml`. Run a workspace's scripts from the root: `npm run <script> -w <workspace>`, `pnpm --filter <name> run <script>`, or `yarn workspace <name> run <script>`.
- Yarn Plug'n'Play has `.pnp.cjs` and no `node_modules`. Run every tool through Yarn there: `yarn <tool>`, `yarn node <file>`.
- The Node.js version is the first one the project gives: the `engines.node` of `package.json`, `.nvmrc`, `.node-version`, `.tool-versions`, the `volta` field, or the base image of the `Dockerfile`. `node --version` must satisfy it (`node.md`). When it does not, use a version manager the machine has, such as nvm, fnm, mise or Volta, with that version installed. Otherwise stop and report the version needed: never install one without the user's approval.

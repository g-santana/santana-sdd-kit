# NestJS

For components built on NestJS, with the `@nestjs/core` dependency. These notes are for NestJS 12. Its packages are ES modules and need Node.js 20 or newer. A CommonJS project loads them through `require(esm)`, which needs Node.js 20.19 or 22.12 and newer. The stn-ts skills read the section they need.

A project that `nest new` created has an `AGENTS.md`, which its `CLAUDE.md` imports, with Nest's own guidance for its version. Read it with these notes. It lists Nest's first-party packages, which come before another library.

## Implement

- Modules group the controllers and providers of a feature. Providers are `@Injectable()` classes injected through the constructor. Controllers stay thin and call them.
- Nest needs `experimentalDecorators` and `emitDecoratorMetadata` in `tsconfig.json`, which its templates set. Its code cannot run on Node.js type stripping (`node.md`): it builds with `nest build` or `tsc`.
- Validation uses the pipe the project uses:
  - `StandardSchemaValidationPipe` with a Zod, Valibot or ArkType schema (`@Body({ schema })`);
  - or `ValidationPipe` with class-validator DTOs and `whitelist: true`.
- Errors are `HttpException` subclasses (`NotFoundException`), or domain errors that one exception filter maps to responses.
- Authentication is a guard: `@UseGuards(ApiKeyGuard)` on a controller, or a global guard through the `APP_GUARD` provider. The routes it skips carry a decorator of the project, such as `@Public()`.
- Settings come from `@nestjs/config`, with `ConfigModule.forRoot({ validate })`, and are read through `ConfigService`. Providers never read `process.env`.
- Call `app.enableShutdownHooks()` in `main.ts`, so that `SIGTERM` runs `onModuleDestroy` and `onApplicationShutdown`. The templates listen on `PORT`, 3000 by default.

## Test

- Unit tests build a testing module: `Test.createTestingModule({ providers: [TodoService, { provide: TodoStore, useValue: fake }] }).compile()`.
- End-to-end tests start the application:
  1. `Test.createTestingModule({ imports: [AppModule] })`, with `.overrideProvider(X).useValue(fake)`;
  2. `app = moduleRef.createNestApplication()` and `await app.init()`;
  3. Supertest on `app.getHttpServer()`, then `await app.close()` at the end of the file.
- The templates run the unit and the end-to-end tests with separate configurations, and the test gate runs both:
  - the CommonJS template uses Jest 30 with ts-jest, and `test/jest-e2e.json`;
  - the ES module template uses Vitest 5 and `vitest.config.e2e.ts`.

## Build

- `nest build` compiles to `dist/`, and empties it first (`deleteOutDir` in `nest-cli.json`). Start the output with `node dist/main.js`, as the `start:prod` script does, never with `nest start`, which runs it as a child of the CLI.
- A monorepo has `projects` in `nest-cli.json`. It builds each application with `nest build <app>`, into `dist/apps/<app>/`.
- The templates lint with Oxlint (`oxlint --type-aware`), not ESLint.

## Review

- A route left outside the guard that protects its controller, or a `@Public()` without a reason (finding).
- `ValidationPipe` without `whitelist`, which lets clients set properties the DTO does not declare (finding when they reach the store).
- An exception filter that answers with internal messages or stack traces (finding).
- `app.enableCors()` without options, which allows every origin.
- A provider with `Scope.REQUEST`. It makes every provider that injects it request-scoped too, with new instances on each request.
- `forwardRef` between modules: a circular dependency to break.

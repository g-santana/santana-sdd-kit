# Express

For components built on Express, with the `express` dependency. These notes are for Express 5. The stn-ts skills read the section they need.

## Implement

- A factory builds the application from its dependencies: `createApp(deps): Express`. The entry point (`server.ts`) reads the settings, calls the factory and listens. Tests call the same factory with fakes.
- Express 5 passes the rejection of an `async` handler or middleware to the error handler. No wrapper is needed, and no `try` just to call `next(error)`.
- Paths:
  - A wildcard has a name, as in `/files/*splat`, and its parameter is the array of the segments it matched. `/files/*` throws `PathError: Missing parameter name` when the route is declared.
  - Optional parts go in braces (`/todos{/:id}`).
  - Path strings take no regular expression characters.
- `req.body` is `undefined` until a parser runs. `app.use(express.json())` accepts 100 kB by default; raise it with `express.json({ limit: "1mb" })`. A malformed body reaches the error handler with `status` 400, and one over the limit with 413.
- `res.status()` accepts integers from 100 to 999 only, and throws otherwise.
- Authentication is a middleware mounted before the routes it protects: `app.use(requireApiKey(keys))`, or on a router.
- One error handler takes four parameters, `(err, req, res, next)`, and is registered after every route and after a 404 handler. It maps errors to statuses, and answers without stack traces or internal messages.
- Call `app.disable("x-powered-by")`. Behind a proxy, `app.set("trust proxy", <its hops or addresses>)` makes `req.ip` and `req.protocol` come from the proxy.
- `app.listen(port, host, callback)` passes a failure to listen, such as `EADDRINUSE`, to the callback: log it and exit non-zero. On `SIGTERM`, call `server.close()` and exit once it has closed.

## Test

- Supertest calls the application without a network: `await request(createApp(fakes)).post("/todos").send({ title: "a" })`. Build a fresh application in each test.
- Besides the routes, cover the 404 handler, the error handler with a fake that throws, and a malformed body.

## Build

- The `build` script compiles to `dist/`, such as `tsc -p tsconfig.build.json`. Start the output with `node dist/<entry>.js`, as the `Dockerfile` or the `start` script does, with the address in the variables the entry reads.

## Review

- An error handler that sends `err.message` or `err.stack` (finding). So is having no error handler: Express's default one answers with the stack trace unless `NODE_ENV` is `production`.
- A protected route mounted before the authentication middleware, or on a router without it (finding).
- `cors()` with its default `origin: "*"` on an API that uses cookies, or `origin: true` with `credentials: true` (finding).
- `express.json()` or `express.urlencoded()` with a limit raised without a reason, or `express.static` serving dotfiles.
- A rate limit keyed on `req.ip` behind a proxy without `trust proxy`: every client shares one key.

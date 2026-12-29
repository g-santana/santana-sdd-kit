# Fiber

For components that import `github.com/gofiber/fiber/v3` or `github.com/gofiber/fiber/v2`. The major version is in the import path: follow the one the component uses. Fiber v3 needs Go 1.26 or later. The stn-go skills read the section they need.

## Implement

- Handlers are `func(c fiber.Ctx) error` in v3 and `func(c *fiber.Ctx) error` in v2. They return errors, and one `ErrorHandler` in `fiber.Config` turns them into responses in the project's format.
- Fiber runs on fasthttp and reuses memory between requests. The strings and byte slices that context methods return, such as params, query values, headers and the body, are valid only until the handler returns. Copy what you keep (`strings.Clone`, `bytes.Clone`), or set `Immutable: true` in `fiber.Config` when the project prefers safety to fewer allocations.
- Parse input with `c.Bind().Body(&req)` (and `URI`, `Query`, `Header`) in v3, or `c.BodyParser(&req)` in v2, then validate it.
- Give services `c.Context()` in v3 or `c.UserContext()` in v2, never the `Ctx` itself. These contexts are not cancelled when the client goes away, so add deadlines with `context.WithTimeout`.
- Set `ReadTimeout`, `WriteTimeout` and `IdleTimeout` in `fiber.Config`: they are unlimited by default. `BodyLimit` is 4 MB by default: lower it to what the endpoints accept.
- Read the client address from a proxy header only behind trusted proxies. In v3, set `ProxyHeader` together with `TrustProxy: true` and `TrustProxyConfig{Proxies: ...}`. In v2, use `EnableTrustedProxyCheck` and `TrustedProxies`.
- Add the `recover` middleware and the project's structured logger.
- Run `app.Listen(addr, ...)` in a goroutine, and on `SIGINT` or `SIGTERM` call `app.ShutdownWithTimeout(timeout)` or `app.ShutdownWithContext(ctx)`.

## Test

- Call the app in memory: `resp, err := app.Test(httptest.NewRequest(method, path, body))`, then read and close `resp.Body`.
- The second argument is a `fiber.TestConfig{Timeout: ...}` in v3, where zero disables the timeout, and a timeout in milliseconds in v2 (`-1` disables it). Slow handlers fail with the default of one second.

## Review

- A value from the context kept after the handler returns, in a struct, a cache, a channel or a goroutine, without a copy: its bytes change under the next request (finding).
- A `Ctx` used in a goroutine (finding).
- A public server with the default unlimited timeouts, or a `BodyLimit` far above what the endpoints accept (finding).
- `ProxyHeader` set without trusted proxies: clients choose their own address (finding).
- Errors written as responses in handlers instead of returned to the error handler.

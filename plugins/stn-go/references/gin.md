# Gin

For components that import `github.com/gin-gonic/gin`. The stn-go skills read the section they need.

## Implement

- Build the engine with `gin.New()` and add the middleware explicitly: `gin.Recovery()`, the project's structured request logger and a request id. `gin.Default()` also adds `gin.Logger()`, which writes plain text.
- Call `engine.SetTrustedProxies(...)` with the proxies in front of the service, or `nil` when there are none. Gin trusts every proxy by default, so `c.ClientIP()` returns whatever `X-Forwarded-For` claims.
- Group routes (`api := r.Group("/v1")`) and attach authentication to the group (`api.Use(...)`), so that every route added to it is covered.
- Bind with the `ShouldBind*` methods (`c.ShouldBindJSON(&req)`) and handle the error in the project's format. The `Bind*` methods write a 400 response themselves. Validate with `binding:"required"` tags or explicit checks.
- In middleware, stop the chain with `c.AbortWithStatusJSON(status, body)` and return.
- Pass `c.Request.Context()` to services, not `c`: unless `engine.ContextWithFallback` is on, `c.Done()` never closes. A `*gin.Context` is reused after the handler returns: give a goroutine `c.Copy()`.
- Cap the body before binding: `c.Request.Body = http.MaxBytesReader(c.Writer, c.Request.Body, limit)`.
- Serve the engine from an `http.Server` with timeouts (`Handler: engine`) and graceful shutdown. `engine.Run()` sets no timeouts.
- Run in release mode (`GIN_MODE=release`, or `gin.SetMode(gin.ReleaseMode)`) outside development.

## Test

- `gin.SetMode(gin.TestMode)` in the tests, then build the router as `main` does and call it: `w := httptest.NewRecorder(); router.ServeHTTP(w, req)`.
- For a single handler or middleware, `c, engine := gin.CreateTestContext(w)` gives a context and its engine.

## Review

- `engine.Run()`, or an `http.Server` without timeouts: slow clients hold connections open (finding).
- No `SetTrustedProxies` while `c.ClientIP()` feeds rate limits, audit logs or access decisions: clients choose their own address (finding).
- `c.Bind*` instead of `c.ShouldBind*`, or a binding error ignored.
- A `*gin.Context` used in a goroutine or after the handler returns, without `c.Copy()`: a data race (finding).
- A route registered outside the group that carries the authentication middleware (finding).
- `c` passed as the context of database or HTTP calls: they are not cancelled when the request ends.
- Business logic in handlers instead of in a service.

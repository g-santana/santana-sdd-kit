# FastAPI

For components that import `fastapi`. The stn-python skills read the section they need.

## Implement

- Build the application in a factory (`def create_app(settings: Settings) -> FastAPI`), so that tests build it the way production does. The module the server loads, such as `app.main:app`, calls it once.
- Group routes in an `APIRouter` per domain, included with `app.include_router(...)`. Attach what every route of a group needs to its router: `APIRouter(prefix="/todos", dependencies=[Depends(require_api_key)])` also covers the routes added to it later.
- Inject with `Annotated` dependencies: `Store = Annotated[TodoStore, Depends(get_store)]`. Resources that live as long as the application, such as clients and pools, are created in the `lifespan` context manager and kept on `app.state`. `@app.on_event` is deprecated.
- Declare bodies, parameters and responses with Pydantic models and return annotations, or `response_model`: FastAPI validates the input and filters the output to the declared fields, so internal fields do not leak. Constrain fields (`Field(min_length=1, max_length=200)`), and forbid unknown ones where the API is strict (`model_config = ConfigDict(extra="forbid")`).
- Errors: raise `HTTPException` in the routes, or register handlers (`@app.exception_handler(TodoNotFound)`) that translate domain errors in one place. Validation errors answer 422 with `{"detail": [...]}`.
- `def` routes and dependencies run in a thread pool, `async def` ones on the event loop: an `async def` must never block. A route that calls blocking libraries is a `def` route.
- Authentication: the `fastapi.security` classes (`APIKeyHeader`, `HTTPBearer`, `OAuth2PasswordBearer`) read the credential and document it in OpenAPI, and a dependency that uses them makes the check. Current releases answer a missing credential with 401 and a `WWW-Authenticate` header, where older ones answered 403.
- FastAPI reads the whole request body, and parses it as JSON, before it runs the dependencies, those of the router included: an authentication dependency rejects a request only after its body is in memory. Where clients without credentials can send bodies, authenticate in a middleware that answers before the body is read, or cap the body size in front of the application.
- Neither FastAPI nor Uvicorn limits the size of a request body: cap it at the proxy, or in a middleware that checks `Content-Length` and counts the bytes it reads.
- `CORSMiddleware` takes an explicit list of origins. With `allow_origins=["*"]` and `allow_credentials=True`, Starlette echoes the caller's origin, so any site can send credentialed requests.
- Serve with Gunicorn and `uvicorn_worker.UvicornWorker` (`gunicorn.md`), or with `uvicorn` alone when the platform runs one process per container. The `uvicorn.workers` module is deprecated.

## Test

- `fastapi.testclient.TestClient` on the application from the factory, as a context manager (`with TestClient(app) as client:`) so that the lifespan runs. Recent Starlette releases run it on `httpx2`, and warn when only `httpx` is installed.
- Replace dependencies with `app.dependency_overrides[get_store] = lambda: fake`, and clear the overrides after the test.
- Async tests call the application in process with `AsyncClient(transport=ASGITransport(app=app), base_url="http://test")`, from `httpx2` or `httpx`, under pytest-asyncio or the anyio plugin.

## Build

- Start: the production command (`gunicorn.md`), or else `uvicorn <module>:<app> --host 127.0.0.1 --port <port>`, with `--factory` when the target is the factory function.
- Ready: the health route, or `GET /openapi.json` when the docs are enabled.

## Review

- An `async def` route or dependency that calls blocking code (`requests`, `time.sleep`, a synchronous driver, a large file read): it stalls every request of the worker (finding).
- A route that returns an ORM object or a dict with neither a response model nor a return annotation: fields such as password hashes leak (finding).
- A route registered outside the router or the dependency that carries the authentication (finding).
- `allow_origins=["*"]` together with `allow_credentials=True` (finding).
- Authentication done only by dependencies on routes that take a body, with no body size limit in front: clients without credentials make the server read and parse bodies of any size (finding).
- A request body accepted without a size limit, where no proxy enforces one.
- Clients or pools created per request instead of in the lifespan.
- A broad `except` in a route that builds 500 responses by hand, instead of exception handlers.

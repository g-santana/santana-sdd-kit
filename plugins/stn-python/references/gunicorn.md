# Gunicorn

For components that Gunicorn serves: a `gunicorn.conf.py`, a `gunicorn` command in the `Procfile`, the `Dockerfile` or a script, or `gunicorn` among the dependencies. The stn-python skills read the section they need.

## Implement

- Settings live in `gunicorn.conf.py`, which Gunicorn loads from the working directory, and read the environment for what changes per deployment: `bind`, `workers` (Gunicorn reads `WEB_CONCURRENCY` by default) and `timeout`.
- ASGI applications (FastAPI, Starlette, Django's `asgi.py`) run with `worker_class = "uvicorn_worker.UvicornWorker"`, from the `uvicorn-worker` package. WSGI applications (Flask, Django's `wsgi.py`) run with the default sync worker, or with `gthread` and `threads` when requests wait on I/O.
- Every worker is a process with its own copy of the application: state kept in memory, such as caches, stores and rate limits, is not shared between workers.
- `timeout` (30 s by default) restarts a worker that stays silent longer, and `graceful_timeout` (30 s) is how long workers get to finish on `SIGTERM`. `max_requests` with `max_requests_jitter` recycles workers that leak memory.
- Behind a proxy, `forwarded_allow_ips` lists its addresses: by default Gunicorn trusts `X-Forwarded-*` headers only from `127.0.0.1` and `::1`.
- `preload_app = True` loads the application once, before the workers fork: connections opened at import time are then shared by every worker. Open them after the fork, in the lifespan or a `post_fork` hook.

## Build

- `<run> gunicorn --check-config <module>:<app>` loads the configuration and the application, and exits 0, or 1 with the traceback.
- Start on loopback: `<run> gunicorn <module>:<app> --bind 127.0.0.1:<port>`. Command-line options override `gunicorn.conf.py`. Without `--bind`, Gunicorn listens on `127.0.0.1:8000`, or on `0.0.0.0:$PORT` when `PORT` is set.
- When the application fails to load, Gunicorn exits 3 (`Worker failed to boot`), or 1 with `--preload`.

## Review

- `bind`, `workers` or `timeout` fixed in the code where the deployment needs to set them.
- A WSGI application on sync workers that makes slow outbound calls: each call holds a whole worker.
- `forwarded_allow_ips = "*"` without a proxy that strips the `X-Forwarded-*` headers clients send: clients choose their own address and scheme (finding when they decide access or rate limits).
- State the feature expects to share across requests, such as sessions, rate limits or caches, kept in process memory: each worker has its own (finding).
- `uvicorn.workers.UvicornWorker`: deprecated, replaced by `uvicorn_worker.UvicornWorker`.

# Flask

For components that import `flask`. The stn-python skills read the section they need.

## Implement

- An application factory (`def create_app(config: Mapping[str, object] | None = None) -> Flask`) loads the settings, registers the blueprints and the error handlers, and initializes the extensions with `init_app(app)`. The server loads `<module>:create_app()`.
- Routes live in a blueprint per domain, registered by the factory. Authentication goes in a `before_request` hook of the blueprint, so that a route added to it cannot miss the check.
- Settings: `app.config.from_prefixed_env()` reads the `FLASK_*` variables. `SECRET_KEY` comes from the environment, never from the code.
- Set `MAX_CONTENT_LENGTH`: Flask accepts bodies of any size by default. It caps form fields at 500 KB (`MAX_FORM_MEMORY_SIZE`) and forms at 1,000 parts (`MAX_FORM_PARTS`).
- Validate input explicitly, with the project's library (Pydantic, marshmallow) or with checks: `request.get_json()` returns whatever the client sent.
- Errors: `@bp.errorhandler(TodoNotFound)` or `@app.errorhandler(...)` translate domain errors into one JSON format.
- Behind a proxy, wrap the WSGI app in `werkzeug.middleware.proxy_fix.ProxyFix` with the number of proxies: without it, `request.remote_addr` is the proxy's address.
- Serve with Gunicorn (`gunicorn.md`). `app.run()` and `flask run` are the development server.

## Test

- `app = create_app({"TESTING": True, ...})` in a fixture, then `app.test_client()` for requests and `app.test_cli_runner()` for CLI commands.
- `with app.app_context():` around code that needs `current_app` or `g`.

## Build

- Start: the production command (`gunicorn.md`), or else `flask --app <module> run --host 127.0.0.1 --port <port>`, never with `--debug`.

## Review

- `app.run(debug=True)`, `FLASK_DEBUG=1` or `DEBUG = True` reachable in production: the debugger runs code sent from the browser (finding).
- A `SECRET_KEY` in the code, or a short or shared one: anyone who knows it can forge sessions (finding).
- `render_template_string` with input in the template (server-side template injection), or `Markup(...)` and `|safe` on input (cross-site scripting) (finding).
- `send_file` with a path from input: `send_from_directory` confines it to a folder (finding).
- No `MAX_CONTENT_LENGTH`, where no proxy limits the body.
- `SESSION_COOKIE_SECURE` off in production (Flask's default), or `SESSION_COOKIE_SAMESITE` unset.
- Extensions bound to a global app at import, instead of `init_app` in the factory.

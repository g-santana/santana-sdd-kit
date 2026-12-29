# Django

For components with a `manage.py`, or that import `django`. The stn-python skills read the section they need.

## Implement

- One app per domain (`todos/`, `accounts/`), each with its models, views, URLs, admin and tests. Business rules live in model methods or a services module, not in views, serializers or templates.
- Settings read the environment (django-environ, or `os.environ` in `settings.py`): `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS` and the database have no production values in the code.
- Every model change comes with its migration (`manage.py makemigrations`), committed with it. Data migrations use `RunPython` with the historical models (`apps.get_model`).
- Query through the ORM: `select_related` for foreign keys and `prefetch_related` for many-to-many and reverse relations; `.only()`, `.values()` and pagination for large lists; `F()` expressions and `update()` for atomic changes; `transaction.atomic()` around writes that go together. Raw SQL takes parameters: `Todo.objects.raw("... where id = %s", [todo_id])`.
- Views declare who can call them: `permission_classes` in Django REST Framework, `LoginRequiredMixin` or `@login_required`, or `LoginRequiredMiddleware` for whole sites. Querysets of user data are filtered by the user who owns it.
- Django REST Framework serializers validate the input and shape the output, with explicit `fields`, never `"__all__"` on models with private fields.
- Background work: the tasks framework (`django.tasks`, `@task`) ships only the immediate and dummy backends, so production needs a third-party backend, or the project's queue (Celery).
- Since Django 6.0, `DEFAULT_AUTO_FIELD` is `BigAutoField` by default, and `ContentSecurityPolicyMiddleware` with `SECURE_CSP` sets a Content Security Policy.
- Async views (`async def`) only when the whole path is async: the ORM's async methods (`aget`, `acreate`, `async for`) avoid `sync_to_async` wrappers.

## Test

- `django.test.TestCase`, which runs each test in a transaction, or pytest with pytest-django: `@pytest.mark.django_db`, the `client` and `admin_client` fixtures, and `DJANGO_SETTINGS_MODULE` in the pytest configuration or `--ds`.
- Build only the data a test needs, with factories (factory_boy) or helpers. `assertNumQueries`, or the `django_assert_num_queries` fixture, pins the queries of a view.
- On Django's own runner, which writes no JUnit report: `<run> python -m coverage run manage.py test --shuffle`, then `<run> python -m coverage xml -o <tmp>/coverage.xml`. Take the totals from its last lines, `Ran <n> tests` and `OK (skipped=<n>)` or `FAILED (failures=<n>, errors=<n>)`.

## Build

- `<run> python manage.py check`, and with the production settings `<run> python manage.py check --deploy --fail-level WARNING`.
- `<run> python manage.py makemigrations --check --dry-run`: it fails when a model change has no migration.
- Start: `manage.py migrate` on a throwaway database (SQLite in the temporary directory, or a local container), then the production command (`gunicorn.md`) on `<project>.wsgi` or `<project>.asgi:application`, or else `manage.py runserver 127.0.0.1:<port> --noreload`. Set `DEBUG=False`, `ALLOWED_HOSTS=127.0.0.1,localhost` and a generated `SECRET_KEY`.

## Review

- `DEBUG = True`, a `SECRET_KEY` in the code, or `ALLOWED_HOSTS = ["*"]` in the settings production uses (finding).
- Raw SQL, `extra()` or `RawSQL` with values formatted into the string: SQL injection (finding).
- `mark_safe`, `|safe` or `format_html` misused with input: cross-site scripting (finding).
- `@csrf_exempt` on a view that changes state for cookie-authenticated users (finding).
- A view without a permission check where the URL needs one, or a queryset not filtered by its owner: broken access control (finding).
- A loop over a queryset that reads a relation without `select_related` or `prefetch_related`: N+1 queries.
- `len(queryset)` or `list(queryset)` to count or to test, instead of `.count()` or `.exists()`, or a whole table loaded without pagination.
- A model change without its migration, or a migration that rewrites a large table in one step, such as a new non-null column with a default.
- `CONN_MAX_AGE` left at 0 under load: a new database connection per request.
- Uploads accepted without checking their type and size. `DATA_UPLOAD_MAX_MEMORY_SIZE` (2.5 MB) limits the request body without the files, and `FILE_UPLOAD_MAX_MEMORY_SIZE` only decides when a file goes to disk.

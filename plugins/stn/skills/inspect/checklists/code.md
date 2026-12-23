# Code review checklist

## Conformance

- The change does what the functional spec says: every acceptance criterion, business rule and edge case of the feature is implemented and tested, and nothing outside its scope was added.
- The design follows the technical spec, or the spec was updated with the reason.
- The feature documents (`README.md`, the specs, `tasks.json`) are true to the code.

## Design and project patterns

- The architecture and the rules the project adopted, such as DDD or Clean Architecture: dependencies point the right way, domain logic stays in the domain, handlers and controllers stay thin.
- Existing code is reused rather than duplicated.
- Functions and types are small and cohesive, each with one responsibility. No dead code, commented-out code or leftover debugging.
- Public contracts (APIs, events, schemas, configuration) are consistent with the rest of the project and backward compatible, or the break is intended and documented.

## Naming and readability

- Names are clear, come from the domain language, and are consistent across the change.
- Comments explain why, not what, and none is misleading.
- No magic numbers or strings: named constants or configuration.

## Errors and exceptions

- Every error is handled, or propagated with context. None is swallowed.
- Failures reach the caller as the right status, error type or message, without leaking internals.
- Resources are released on every path: files, connections, response bodies, locks.
- Configuration is validated at startup, and invalid input is rejected early.

## Logs and observability

- Logs are structured, at the right level, and carry the context needed to debug: ids, not whole payloads.
- No noisy logs on hot paths, and each error is logged once, where it is handled.
- The metrics and traces the technical spec planned are in place.

## Memory

- No needless copies of large data. Large payloads are streamed.
- Collections, buffers and caches are bounded and sized for their use.

## Tests

- Tests assert behavior, and cover the error paths and the edge cases.
- They are readable, independent and deterministic: no sleeping to synchronize, no dependence on order or on shared state.
- Their names say what is expected.

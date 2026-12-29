# Security review checklist

## Passwords and secrets

- Passwords are hashed with a slow, salted algorithm such as argon2id, bcrypt or scrypt, and never stored or compared in plain text.
- Secrets come from configuration or a secret manager: never from code, the repository, logs, error messages or responses.
- Secrets and tokens are compared in constant time.
- Cryptography uses standard algorithms and libraries, and secure randomness for tokens and ids. TLS verification is never disabled.

## User input

- Every input from users and other systems is validated on the server: type, size, format and range.
- No injection: SQL, NoSQL, OS commands, templates, LDAP, headers. Queries are parameterized and APIs are safe.
- No path traversal in file names and paths, and no unsafe deserialization of untrusted data.
- No SSRF: outbound requests to URLs or hosts that come from input are restricted to an allow list.
- Web: output encoding against XSS, CSRF protection, a strict CORS policy, no open redirects, security headers.
- Requests and uploads have size limits, and regular expressions on input are safe from catastrophic backtracking (ReDoS).
- Unauthenticated requests do bounded work: each input is capped at a size that fits it (a key, a token, a body) before it is hashed, parsed or decompressed. A server's default limits, such as a 1 MB header cap, are not such a cap.

## Authentication and authorization

- Every change to authentication or authorization is read line by line: who can do what now, and who could before.
- Every new endpoint or operation checks authentication and authorization, per object as well: changing an id never gives access to someone else's data.
- Sessions and tokens expire, can be revoked, and are stored and sent securely.
- Authentication and other sensitive endpoints are rate limited.

## Sensitive data

- No sensitive data in logs, metrics, traces, error messages or URLs: passwords, tokens, keys, personal data, payment data.
- Requests bind only the fields a client may set (no mass assignment), and responses return only the fields the client needs.
- Personal data is handled as the project's rules require: minimization, retention, masking.

## Shared state and metrics

- No globally mutable state that requests, users or tenants can see or change.
- Metric tags and labels have bounded cardinality: no user ids, emails, raw paths or other unbounded values.

## Dependencies and infrastructure

- The dependency audit, with the adapter's commands, finds no known vulnerability. New dependencies are maintained, trusted and needed.
- Changes to infrastructure and pipelines follow least privilege for roles and policies, create no public resources by accident, encrypt data at rest and in transit, and handle pipeline secrets as secrets.

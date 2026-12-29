# Performance review checklist

## Data access

- N+1 queries: queries run inside loops, or lazy loading inside loops. Batch them or join instead.
- New queries and filters have the indexes they need. No full scans on tables that grow.
- Result sets are bounded: lists have pagination or limits.
- Transactions are not held open across slow calls, and there are no chatty round trips.

## Computation

- No algorithm grows worse than linear on data that grows, such as nested loops over collections or repeated searches in lists where a map would do.
- No string concatenation in loops. No repeated formatting or serialization on hot paths.
- Regular expressions are compiled once, not on every call, and have no catastrophic backtracking.
- Work that can be done once, at startup or through a cache, is not repeated per request.

## Memory

- No leaks: caches and maps that grow without eviction, listeners, goroutines or threads never released, references held after use.
- Whole files or payloads are not loaded in memory where streaming would do.
- Hot paths avoid large allocations, and reuse buffers where the stack expects it.

## Concurrency and parallelism

- Concurrency is bounded: no goroutine, thread or task per item or per request without a limit. Use worker pools or semaphores.
- Types that are not thread-safe are not shared between threads, and shared state is synchronized.
- Locks are fine-grained and never held during I/O or slow work.
- No blocking calls on event loops or async runtimes.
- Every goroutine, thread or task started can be stopped: it is cancelled or ends with the work.

## I/O and network

- Network calls have timeouts. Retries have a limit, backoff and jitter.
- Clients and connections are reused, not created per request, and pools are sized for the load.
- Data that can be cached is cached, and every cache has an invalidation rule.
- Payloads carry only what is needed, and large responses are compressed.

# <Feature title>: technical spec

> Feature `<id>`.

## Executive summary

<The change in a few sentences: what is built, where, and the main decisions.>

## Architecture overview

<The components involved and how they interact, before and after the feature. Add a diagram when it helps.>

## Infrastructure

<The new and the existing infrastructure the feature affects: services, queues, buckets, tables, pipelines, configuration, secrets.>

## Design decisions

### DD-1: <decision>

<Context, the decision, the alternatives and why they lost, and the consequences.>

## Data model

<Changes to the domain entities: fields, types, constraints, indexes, migrations and their backward compatibility.>

## Component changes

| Component | Path | Change |
|---|---|---|
| <component> | <path> | <what changes, and why> |

## Tests

<The unit, integration, end-to-end and concurrency tests to write, and the coverage exclusions, if any, with their reasons.>

## Security

<Authentication and authorization, input validation, secrets, sensitive data in logs and responses, dependencies.>

## Performance

<Expected load, queries, memory, concurrency, limits and timeouts.>

## Metrics

| Metric | Type | Change | Labels |
|---|---|---|---|
| <name> | counter | added | <labels, with bounded cardinality> |

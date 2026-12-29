---
id: "01"
title: <Item title>
type: story                     # story | task | spike
priority: must                  # must | should | could
complexity: medium              # low | medium | high
depends_on: []                  # ids of the items that must be done first
needs_infrastructure: false     # true when it depends on infrastructure services (layer 2)
---

# <Item title>

## Description

<For a story: As a <user>, I want <capability>, so that <benefit>.>
<For a task or a spike: what to do and why. For a spike, also the question to answer and its time box.>

## Acceptance criteria

- Given <context>, when <action>, then <outcome>.

## Business rules

<The business rules of the epic that this item applies.>

## Notes

<Technical notes: constraints, edge cases, data, integrations, the parts of the code involved.>

## Tests

<What proves the item works: unit, integration, end-to-end and concurrency tests.>

## Out of scope

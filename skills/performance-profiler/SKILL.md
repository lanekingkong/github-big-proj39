---
name: performance-profiler
version: 1.0.0
description: Static performance analysis to detect common performance anti-patterns
trigger: on_review
category: performance
languages: [python, typescript, javascript, java, go]
tags: [performance, optimization, n-plus-one, profiling]
---

# Performance Profiler

Static analysis for common performance anti-patterns.

## What It Detects

### N+1 Queries
Database or API calls inside loops that can cause exponential request scaling.

### Repeated Allocations
Object creation inside tight loops causing GC pressure.

### Blocking in Async
Synchronous blocking calls inside async functions.

### Inefficient Collections
Linear search on lists where sets or maps would be more efficient.

## Usage

```
cg skills run performance-profiler --path ./src
```

## Verification

Check that:
1. N+1 patterns are identified with batch fetching suggestions
2. Loop allocations are flagged with refactoring options
3. Blocking calls in async contexts are caught
4. Collection type recommendations are appropriate

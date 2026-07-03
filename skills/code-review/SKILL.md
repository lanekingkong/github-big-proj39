---
name: code-review
version: 1.0.0
description: AI-powered comprehensive code review combining deterministic and LLM analysis
trigger: manual
category: review
languages: [python, typescript, javascript, go, rust, java, ruby, php, c, cpp, csharp]
tags: [code-review, pr-review, quality-gate, ai-review]
---

# Code Review

Comprehensive code review combining deterministic rule checking with optional AI-powered analysis.

## Architecture

This skill orchestrates a two-phase review:

### Phase 1: Deterministic Scan
- Rule engine checks for anti-patterns
- Security scanner checks for vulnerabilities
- Performance profiler checks for common issues

### Phase 2: AI Review (optional)
- Contextual analysis of high-severity issues
- Cross-file correlation
- Architectural recommendations

## Usage

```
cg review ./src --model claude
cg review pr-42.diff --model gpt-4o
```

## Quality Gates

Configuration in `.cg/config.yaml`:
```yaml
gates:
  pre_commit: 80
  pr_merge: 85
  release: 90
```

## Verification

After review:
1. All critical/high issues have been addressed
2. Quality score meets the configured gate
3. AI insights have been reviewed by a human

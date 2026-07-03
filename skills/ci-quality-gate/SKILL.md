---
name: ci-quality-gate
version: 1.0.0
description: CI/CD integration for automated quality gating
trigger: ci_check
category: ci-cd
languages: [python, typescript, javascript, go, rust, java, ruby, php]
tags: [ci, cd, github-actions, gitlab-ci, quality-gate]
---

# CI Quality Gate

Automated quality gating for CI/CD pipelines.

## GitHub Actions

```yaml
- name: CodeGuardian Quality Gate
  uses: lanekingkong/codeguardian-action@v1
  with:
    gate: 80
    sarif: codeguardian-results.sarif
```

## GitLab CI

```yaml
codeguardian:
  stage: test
  script:
    - cg ci-check --gate 80 --sarif codeguardian.sarif
  artifacts:
    reports:
      codequality: codeguardian.sarif
```

## Jenkins

```groovy
stage('CodeGuardian') {
    steps {
        sh 'cg ci-check --gate 80'
    }
}
```

## Verification

Ensure that:
1. Quality gate is configured at an appropriate level
2. SARIF output is uploaded for code scanning integration
3. CI pipeline fails on quality gate violation

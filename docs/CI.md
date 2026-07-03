# CI/CD 集成指南

## GitHub Actions

### 基本集成

```yaml
name: Code Quality
on: [push, pull_request]

jobs:
  codeguardian:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Install CodeGuardian
        run: pip install codeguardian-core

      - name: Run Scan
        run: |
          cg scan . -f sarif -o codeguardian-results.sarif -s medium

      - name: Upload SARIF
        uses: github/codeql-action/upload-sarif@v3
        with:
          sarif_file: codeguardian-results.sarif

      - name: Quality Gate
        run: cg ci-check --gate 85
```

### PR质量门禁

```yaml
name: PR Quality Gate
on: pull_request

jobs:
  quality:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: CodeGuardian PR Check
        run: |
          pip install codeguardian-core
          cg ci-check --gate 85 --sarif pr-results.sarif
```

## GitLab CI

```yaml
codeguardian:
  stage: test
  image: python:3.12
  before_script:
    - pip install codeguardian-core
  script:
    - cg ci-check --gate 80 --sarif codeguardian.sarif
  artifacts:
    reports:
      codequality: codeguardian.sarif
    paths:
      - codeguardian.sarif
```

## Jenkins

```groovy
pipeline {
    agent any
    stages {
        stage('CodeGuardian') {
            steps {
                sh '''
                    pip install codeguardian-core
                    cg scan . -f json -o report.json -s medium
                    cg ci-check --gate 80
                '''
            }
        }
    }
    post {
        always {
            archiveArtifacts artifacts: 'report.json'
        }
    }
}
```

## pre-commit 钩子

在 `.pre-commit-config.yaml`：

```yaml
repos:
  - repo: https://github.com/lanekingkong/codeguardian
    rev: v1.0.0
    hooks:
      - id: codeguardian
        args: [--gate, "80"]
```

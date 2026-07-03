---
name: security-audit
version: 1.0.0
description: Comprehensive security vulnerability scanning
trigger: pre_commit
category: security
languages: [python, typescript, javascript, go, rust, java, ruby, php]
tags: [security, secrets, injection, cwe]
---

# Security Audit

Comprehensive security scanning for your codebase.

## What It Detects

### Hardcoded Secrets
- API keys (GitHub, OpenAI, AWS, Slack, etc.)
- Access tokens and passwords
- Private keys (RSA, DSA, EC, SSH)
- High-entropy strings that may be unrecognized secrets

### Injection Vulnerabilities
- SQL Injection (string concatenation in queries)
- Cross-Site Scripting (innerHTML, dangerouslySetInnerHTML)
- Command Injection (os.system, subprocess with shell=True)
- Dynamic Code Execution (eval/exec with user input)

## Usage

```
cg skills run security-audit --path ./src
```

## CWE Mapping

| Vulnerability | CWE |
|--------------|-----|
| Hardcoded Secrets | CWE-798 |
| SQL Injection | CWE-89 |
| XSS | CWE-79 |
| Command Injection | CWE-78 |
| Code Execution | CWE-95 |

## Verification

Verify that:
1. No secrets are present in the codebase
2. All injection vectors are parameterized
3. Entropy-based detection doesn't falsely flag hashes

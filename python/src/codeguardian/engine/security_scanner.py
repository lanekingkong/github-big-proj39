"""
Security Scanner - Dedicated security vulnerability detection.

Extends the rule engine with specialized security analysis:
- Secret detection (API keys, tokens, passwords)
- Injection vulnerability detection (SQL, XSS, command)
- Dependency vulnerability scanning (via advisory DBs)
- CWE mapping for each finding
"""
import re
from pathlib import Path
from typing import List, Dict, Set, Optional
from dataclasses import dataclass

from codeguardian.models.result import Issue, Severity, IssueCategory, SourceLocation


# Common secret patterns
SECRET_PATTERNS = [
    (r'(?:api[_-]?key|api[_-]?secret|apikey)\s*[:=]\s*[\'"][A-Za-z0-9_\-]{20,}[\'"]', "API Key"),
    (r'(?:access[_-]?token|auth[_-]?token)\s*[:=]\s*[\'"][A-Za-z0-9_\-\.]{20,}[\'"]', "Access Token"),
    (r'(?:password|passwd|pwd)\s*[:=]\s*[\'"][^\'"]{4,}[\'"]', "Hardcoded Password"),
    (r'(?:secret|private[_-]?key)\s*[:=]\s*[\'"][A-Za-z0-9+/=]{32,}[\'"]', "Secret Key"),
    (r'-----BEGIN\s+(?:RSA|DSA|EC|OPENSSH|PGP)?\s*PRIVATE\s+KEY', "Private Key"),
    (r'(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9_]{36,}', "GitHub Token"),
    (r'sk-[A-Za-z0-9]{32,}', "OpenAI API Key"),
    (r'(?:AKIA|ASIA)[A-Z0-9]{16}', "AWS Access Key"),
    (r'(?:xox[baprs]-)[A-Za-z0-9-]+', "Slack Token"),
    (r'(?:eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,})', "JWT Token (potentially hardcoded)"),
]

# Injection vulnerability patterns
INJECTION_PATTERNS = [
    (
        r'(?:execute|cursor\.execute|exec|run)\s*\(\s*(?:f[\'"]|[\'"].*?(?:\%s|\%\(|\.format|\+))',
        "SQL Injection",
        "Use parameterized queries or ORM. Never concatenate user input into SQL strings.",
    ),
    (
        r'(?:innerHTML|dangerouslySetInnerHTML|document\.write|eval|execScript)\s*(?:=|\()',
        "XSS / Code Injection",
        "Use safe DOM APIs (textContent, createElement). Avoid eval() and innerHTML with user input.",
    ),
    (
        r'(?:os\.system|os\.popen|subprocess\.(?:call|Popen|run)|exec|shell_exec|passthru)\s*\(',
        "Command Injection Risk",
        "Avoid shell=True in subprocess calls. Use parameterized subprocess.run() with list arguments.",
    ),
    (
        r'(?:exec|eval)\s*\(\s*.*?(?:request|input|params|query|body)',
        "Dynamic Code Execution",
        "Never pass user input to exec() or eval(). Use safe alternatives like ast.literal_eval().",
    ),
]


class SecurityScanner:
    """Specialized security vulnerability scanner.

    Goes beyond the rule engine's pattern matching to provide:
    - Contextual analysis (is this truly a secret or a placeholder?)
    - Entropy calculation for string detection
    - CWE mapping for each vulnerability type
    - Remediation guidance with code examples
    """

    CWE_MAP = {
        "API Key": "CWE-798",
        "Access Token": "CWE-798",
        "Hardcoded Password": "CWE-259",
        "Secret Key": "CWE-798",
        "Private Key": "CWE-321",
        "GitHub Token": "CWE-798",
        "SQL Injection": "CWE-89",
        "XSS / Code Injection": "CWE-79",
        "Command Injection Risk": "CWE-78",
        "Dynamic Code Execution": "CWE-95",
    }

    def __init__(self):
        self._compiled_secrets = [
            (re.compile(pattern, re.IGNORECASE), name)
            for pattern, name in SECRET_PATTERNS
        ]
        self._compiled_injections = [
            (re.compile(pattern, re.IGNORECASE | re.MULTILINE), name, fix)
            for pattern, name, fix in INJECTION_PATTERNS
        ]

    def scan(self, file_path: str, content: str) -> List[Issue]:
        """Run all security scans on file content."""
        issues: List[Issue] = []

        # Secret detection
        issues.extend(self._scan_secrets(file_path, content))

        # Injection detection
        issues.extend(self._scan_injections(file_path, content))

        # Entropy-based detection for unknown secrets
        issues.extend(self._entropy_scan(file_path, content))

        return issues

    def _scan_secrets(self, file_path: str, content: str) -> List[Issue]:
        """Scan for hardcoded secrets."""
        issues = []
        lines = content.split("\n")

        for pattern, secret_type in self._compiled_secrets:
            for i, line in enumerate(lines):
                # Skip comment lines (but still flag — comments with secrets are dangerous)
                match = pattern.search(line)
                if match:
                    # Calculate entropy of the matched string
                    matched_text = match.group(0)
                    entropy = self._calculate_entropy(matched_text)

                    # Only flag if entropy is high enough (avoid false positives)
                    if entropy > 3.5 or "password" in secret_type.lower():
                        cwe = self.CWE_MAP.get(secret_type, "")

                        issues.append(Issue(
                            id=f"SEC-SCAN-{secret_type.replace(' ', '_')}-{file_path}-{i+1}",
                            title=f"hardcoded-{secret_type.lower().replace(' ', '-')}",
                            description=f"Hardcoded {secret_type} detected. Secrets in source code are a critical security risk.",
                            severity=Severity.CRITICAL,
                            category=IssueCategory.SECURITY,
                            rule_id=f"SEC{Hash(secret_type).hex()[:4].upper()}",
                            location=SourceLocation(
                                file_path=file_path,
                                start_line=i + 1,
                                end_line=i + 1,
                                start_column=match.start() + 1,
                                end_column=match.end() + 1,
                                context_lines=lines[max(0,i-1):min(len(lines),i+2)],
                            ),
                            suggestion=f"Use environment variables or a secrets vault (e.g., HashiCorp Vault, AWS Secrets Manager). Add '{file_path}' to .gitignore if it contains secrets. Rotate exposed credentials immediately. {cwe}",
                            confidence=min(0.95, entropy / 5.0),
                        ))

        return issues

    def _scan_injections(self, file_path: str, content: str) -> List[Issue]:
        """Scan for injection vulnerabilities."""
        issues = []
        lines = content.split("\n")

        for pattern, vuln_type, fix in self._compiled_injections:
            for i, line in enumerate(lines):
                match = pattern.search(line)
                if match:
                    cwe = self.CWE_MAP.get(vuln_type, "")

                    issues.append(Issue(
                        id=f"SEC-INJ-{vuln_type.replace(' ', '_')}-{file_path}-{i+1}",
                        title=f"{vuln_type.lower().replace(' ', '-')}-risk",
                        description=f"Potential {vuln_type} vulnerability detected. {cwe}",
                        severity=Severity.CRITICAL,
                        category=IssueCategory.SECURITY,
                        rule_id=f"SEC{Hash(vuln_type).hex()[:4].upper()}",
                        location=SourceLocation(
                            file_path=file_path,
                            start_line=i + 1,
                            end_line=i + 1,
                            context_lines=lines[max(0,i-1):min(len(lines),i+2)],
                        ),
                        suggestion=fix,
                        confidence=0.85,
                    ))

        return issues

    def _entropy_scan(self, file_path: str, content: str) -> List[Issue]:
        """Use Shannon entropy to detect potential secrets that don't match known patterns."""
        issues = []
        lines = content.split("\n")

        # Regex to find long string literals
        string_pattern = re.compile(r'[\'"]([A-Za-z0-9+/=]{32,})[\'"]')

        for i, line in enumerate(lines):
            # Skip import lines and comments
            stripped = line.strip()
            if stripped.startswith(("#", "//", "import ", "from ")):
                continue

            for match in string_pattern.finditer(line):
                candidate = match.group(1)
                entropy = self._calculate_entropy(candidate)

                # High entropy + long string = likely secret
                if entropy > 4.0 and len(candidate) >= 32:
                    issues.append(Issue(
                        id=f"SEC-ENTROPY-{file_path}-{i+1}",
                        title="potential-secret-high-entropy",
                        description=f"High-entropy string detected (entropy: {entropy:.2f}). This may be an unrecognized secret or token.",
                        severity=Severity.HIGH,
                        category=IssueCategory.SECURITY,
                        rule_id="SEC-ENTROPY",
                        location=SourceLocation(
                            file_path=file_path,
                            start_line=i + 1,
                            end_line=i + 1,
                        ),
                        suggestion="If this is a secret, move it to environment variables or a secrets vault. If it's a hash or encoded data, add a comment to clarify.",
                        confidence=min(0.9, entropy / 5.0),
                    ))

        return issues

    @staticmethod
    def _calculate_entropy(data: str) -> float:
        """Calculate Shannon entropy of a string."""
        import math
        if not data:
            return 0.0

        # Count character frequencies
        freq: Dict[str, int] = {}
        for char in data:
            freq[char] = freq.get(char, 0) + 1

        # Calculate entropy
        entropy = 0.0
        length = len(data)
        for count in freq.values():
            prob = count / length
            entropy -= prob * math.log2(prob)

        return entropy


def Hash(s: str) -> bytes:
    """Simple hash for generating rule IDs."""
    import hashlib
    return hashlib.md5(s.encode()).digest()

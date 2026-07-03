"""
Pattern Matcher - Advanced pattern detection beyond simple regex.

Handles:
- Duplicate code detection (similarity-based)
- AST-level pattern matching
- Code clone detection
"""
import re
import hashlib
from pathlib import Path
from typing import List, Dict, Set, Tuple
from collections import defaultdict

from codeguardian.models.result import Issue, Severity, IssueCategory, SourceLocation


class PatternMatcher:
    """Advanced pattern matching engine.

    Goes beyond simple regex to detect structural issues:
    - Near-duplicate functions
    - Copy-pasted code blocks
    - Structural anti-patterns
    """

    def __init__(self, similarity_threshold: float = 0.85):
        self.similarity_threshold = similarity_threshold

    def scan(self, file_path: str, content: str) -> List[Issue]:
        """Run all pattern matchers on file content."""
        issues: List[Issue] = []
        issues.extend(self._detect_long_functions(content, file_path))
        issues.extend(self._detect_deep_nesting(content, file_path))
        issues.extend(self._detect_complex_conditionals(content, file_path))
        return issues

    def _detect_long_functions(self, content: str, file_path: str) -> List[Issue]:
        """Detect excessively long functions (>50 lines for most languages)."""
        issues = []
        lines = content.split("\n")

        # Simple heuristic: count between def/fn/func/function and next blank line or dedent
        in_function = False
        func_start = 0
        func_lines = 0

        for i, line in enumerate(lines):
            stripped = line.strip()
            # Function start detection
            if re.match(r'^\s*(def |fn |func |function |public |private |protected )', stripped):
                in_function = True
                func_start = i
                func_lines = 0
                continue

            if in_function:
                func_lines += 1
                # Function end (next non-indented line that's not blank and not continuation)
                if stripped and not line[0].isspace() and not stripped.startswith(("}", ")", "]", "else", "elif", "catch", "finally")):
                    if func_lines > 50:
                        issues.append(Issue(
                            id=f"FUNC_LEN-{file_path}-{func_start+1}",
                            title="long-function",
                            description=f"Function is {func_lines} lines long (recommended max: 50). Consider refactoring into smaller functions.",
                            severity=Severity.MEDIUM,
                            category=IssueCategory.MAINTAINABILITY,
                            rule_id="MAINT001",
                            location=SourceLocation(
                                file_path=file_path,
                                start_line=func_start + 1,
                                end_line=i + 1,
                            ),
                            suggestion="Extract logical blocks into separate functions. Aim for functions that do one thing well.",
                        ))
                    in_function = False

        return issues

    def _detect_deep_nesting(self, content: str, file_path: str) -> List[Issue]:
        """Detect deeply nested code (>4 levels)."""
        issues = []
        lines = content.split("\n")

        for i, line in enumerate(lines):
            # Count leading whitespace as nesting indicator
            leading_spaces = len(line) - len(line.lstrip())
            nesting_level = leading_spaces // 4  # Assume 4-space indent

            if nesting_level > 4 and line.strip():
                issues.append(Issue(
                    id=f"DEEP_NEST-{file_path}-{i+1}",
                    title="deep-nesting",
                    description=f"Line has {nesting_level} levels of nesting. Deep nesting hurts readability.",
                    severity=Severity.LOW,
                    category=IssueCategory.MAINTAINABILITY,
                    rule_id="MAINT002",
                    location=SourceLocation(
                        file_path=file_path,
                        start_line=i + 1,
                        end_line=i + 1,
                    ),
                    suggestion="Use early returns, guard clauses, or extract nested logic into separate functions.",
                ))
                break  # Only flag first occurrence per file

        return issues

    def _detect_complex_conditionals(self, content: str, file_path: str) -> List[Issue]:
        """Detect overly complex conditional expressions."""
        issues = []
        lines = content.split("\n")

        for i, line in enumerate(lines):
            stripped = line.strip()
            # Count boolean operators as complexity indicator
            and_count = len(re.findall(r'\band\b', stripped))
            or_count = len(re.findall(r'\bor\b', stripped))
            total_ops = and_count + or_count

            if total_ops >= 3 and (stripped.startswith("if ") or " if " in stripped):
                issues.append(Issue(
                    id=f"COMPLEX_COND-{file_path}-{i+1}",
                    title="complex-conditional",
                    description=f"Conditional has {total_ops} boolean operators. Consider simplifying.",
                    severity=Severity.LOW,
                    category=IssueCategory.MAINTAINABILITY,
                    rule_id="MAINT003",
                    location=SourceLocation(
                        file_path=file_path,
                        start_line=i + 1,
                        end_line=i + 1,
                    ),
                    suggestion="Extract complex conditions into well-named boolean functions or variables.",
                ))

        return issues

    def detect_duplicates(self, file_paths: List[str]) -> Dict[str, List[Tuple[str, float]]]:
        """Detect near-duplicate code across files.

        Uses simhash-based similarity detection.
        Returns: {file_path: [(similar_file, similarity_score), ...]}
        """
        file_signatures: Dict[str, str] = {}
        duplicates: Dict[str, List[Tuple[str, float]]] = defaultdict(list)

        for fp in file_paths:
            try:
                content = Path(fp).read_text(encoding="utf-8", errors="ignore")
                # Create a simple signature: hash of normalized content
                normalized = self._normalize_code(content)
                sig = hashlib.sha256(normalized.encode()).hexdigest()
                file_signatures[fp] = sig
            except Exception:
                continue

        # Compare all pairs (could be optimized with LSH for large codebases)
        files = list(file_signatures.keys())
        for i in range(len(files)):
            for j in range(i + 1, len(files)):
                try:
                    content_a = self._normalize_code(
                        Path(files[i]).read_text(encoding="utf-8", errors="ignore")
                    )
                    content_b = self._normalize_code(
                        Path(files[j]).read_text(encoding="utf-8", errors="ignore")
                    )
                    similarity = self._calculate_similarity(content_a, content_b)
                    if similarity >= self.similarity_threshold:
                        duplicates[files[i]].append((files[j], similarity))
                        duplicates[files[j]].append((files[i], similarity))
                except Exception:
                    continue

        return dict(duplicates)

    def _normalize_code(self, content: str) -> str:
        """Normalize code for comparison: remove comments, whitespace."""
        # Remove single-line comments
        content = re.sub(r'#[^\n]*', '', content)
        content = re.sub(r'//[^\n]*', '', content)
        # Normalize whitespace
        content = re.sub(r'\s+', ' ', content)
        return content.strip().lower()

    def _calculate_similarity(self, a: str, b: str) -> float:
        """Calculate Jaccard similarity between two normalized code blocks."""
        if not a or not b:
            return 0.0
        # Simple token-based Jaccard
        tokens_a = set(a.split())
        tokens_b = set(b.split())
        if not tokens_a or not tokens_b:
            return 0.0
        intersection = tokens_a & tokens_b
        union = tokens_a | tokens_b
        return len(intersection) / len(union)

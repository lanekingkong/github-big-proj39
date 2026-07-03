"""
Performance Profiler - Static performance analysis.

Detects performance anti-patterns through static code analysis:
- N+1 query patterns
- Memory allocation in tight loops
- Blocking I/O in async contexts
- Inefficient data structures
"""
from typing import List
import re

from codeguardian.models.result import Issue, Severity, IssueCategory, SourceLocation


class PerformanceProfiler:
    """Static performance analysis engine.

    Identifies performance anti-patterns without runtime profiling.
    Complements runtime profilers by catching patterns early.
    """

    def scan(self, file_path: str, content: str) -> List[Issue]:
        """Run all performance scans."""
        issues: List[Issue] = []
        issues.extend(self._detect_n_plus_one(file_path, content))
        issues.extend(self._detect_repeated_allocations(file_path, content))
        issues.extend(self._detect_blocking_in_async(file_path, content))
        issues.extend(self._detect_inefficient_collections(file_path, content))
        return issues

    def _detect_n_plus_one(self, file_path: str, content: str) -> List[Issue]:
        """Detect N+1 query patterns."""
        issues = []
        lines = content.split("\n")

        # Pattern: for loop containing a query/db call
        in_for_loop = False
        for_loop_start = 0
        indentation_level = 0

        for i, line in enumerate(lines):
            stripped = line.strip()

            # Detect for/while loop start
            if re.match(r'^\s*(for|while)\s+', stripped):
                in_for_loop = True
                for_loop_start = i
                indentation_level = len(line) - len(line.lstrip())
                continue

            # Check for query-like calls inside loop
            if in_for_loop and (len(line) - len(line.lstrip())) > indentation_level:
                if re.search(
                    r'(\.filter\(|\.get\(|\.all\(|\.find\(|\.query\(|execute\(|\.fetch)',
                    stripped,
                    re.IGNORECASE
                ):
                    issues.append(Issue(
                        id=f"PERF-N1-{file_path}-{i+1}",
                        title="potential-n-plus-one-query",
                        description="Database or API query detected inside a loop. This may result in N+1 queries.",
                        severity=Severity.HIGH,
                        category=IssueCategory.PERFORMANCE,
                        rule_id="PERF-001",
                        location=SourceLocation(
                            file_path=file_path,
                            start_line=i + 1,
                            end_line=i + 1,
                            context_lines=lines[max(0,i-2):min(len(lines),i+3)],
                        ),
                        suggestion="Use batch fetching, eager loading, or joins to retrieve related data in a single query.",
                    ))
                    break  # One flag per loop is sufficient

            # Detect loop end (unindent back to or past loop level)
            if in_for_loop and stripped and (len(line) - len(line.lstrip())) <= indentation_level:
                in_for_loop = False

        return issues

    def _detect_repeated_allocations(self, file_path: str, content: str) -> List[Issue]:
        """Detect object allocations inside loops."""
        issues = []
        lines = content.split("\n")
        allocation_patterns = [
            r'\bnew\s+\w+\s*[\(<]',  # Java/C++/TypeScript new
            r'\w+\s*=\s*\{\s*\}',      # dict/object literal
            r'\w+\s*=\s*\[\s*\]',      # list/array literal
        ]

        in_loop = False
        for i, line in enumerate(lines):
            stripped = line.strip()

            if re.match(r'^\s*(for|while)\s+', stripped):
                in_loop = True
                continue

            if in_loop and stripped:
                indent_current = len(line) - len(line.lstrip())
                indent_loop = 0  # Simplified; in production, track properly

                for pattern in allocation_patterns:
                    if re.search(pattern, stripped):
                        issues.append(Issue(
                            id=f"PERF-ALLOC-{file_path}-{i+1}",
                            title="allocation-inside-loop",
                            description="Object allocation detected inside a loop. Repeated allocations can cause GC pressure.",
                            severity=Severity.MEDIUM,
                            category=IssueCategory.PERFORMANCE,
                            rule_id="PERF-002",
                            location=SourceLocation(
                                file_path=file_path,
                                start_line=i + 1,
                                end_line=i + 1,
                            ),
                            suggestion="Move object allocation outside the loop if possible. Consider object pooling for hot paths.",
                        ))
                        break

                # Exit loop detection (simplified)
                if not line[0].isspace():
                    in_loop = False

        return issues

    def _detect_blocking_in_async(self, file_path: str, content: str) -> List[Issue]:
        """Detect blocking calls in async functions."""
        issues = []
        lines = content.split("\n")

        blocking_patterns = [
            r'time\.sleep\(',           # Python
            r'Thread\.sleep\(',         # Java
            r'fs\.readFileSync\(',      # Node.js
            r'fs\.writeFileSync\(',     # Node.js
        ]
        async_patterns = [
            r'^\s*async\s+(def|function|fn)\s+',  # Python/JS/Rust
        ]

        in_async_func = False
        async_lineno = 0

        for i, line in enumerate(lines):
            for ap in async_patterns:
                if re.search(ap, line):
                    in_async_func = True
                    async_lineno = i
                    break

            if in_async_func:
                for bp in blocking_patterns:
                    if re.search(bp, line):
                        issues.append(Issue(
                            id=f"PERF-BLOCK-{file_path}-{i+1}",
                            title="blocking-call-in-async",
                            description="Blocking call detected inside an async function. This will block the event loop.",
                            severity=Severity.HIGH,
                            category=IssueCategory.PERFORMANCE,
                            rule_id="PERF-003",
                            location=SourceLocation(
                                file_path=file_path,
                                start_line=i + 1,
                                end_line=i + 1,
                            ),
                            suggestion="Use the async equivalent of this function (e.g., 'await asyncio.sleep()' instead of 'time.sleep()').",
                        ))

            # Detect end of function
            if in_async_func and line.strip() == "" and i > async_lineno + 1:
                break

        return issues

    def _detect_inefficient_collections(self, file_path: str, content: str) -> List[Issue]:
        """Detect inefficient data structure usage."""
        issues = []
        lines = content.split("\n")

        # Check for linear search in list where set/dict would be better
        # Pattern: 'if x in list' where list is large
        linear_search_pattern = re.compile(r'if\s+(\w+)\s+in\s+(\w+)\s*:')
        list_initialized: Dict[str, int] = {}

        for i, line in enumerate(lines):
            # Track list initializations
            list_init = re.match(r'^\s*(\w+)\s*=\s*\[', line)
            if list_init:
                list_initialized[list_init.group(1)] = i

            # Check for 'in' on known lists
            match = linear_search_pattern.search(line)
            if match:
                var_name = match.group(2)
                if var_name in list_initialized:
                    issues.append(Issue(
                        id=f"PERF-COLL-{file_path}-{i+1}",
                        title="linear-search-on-list",
                        description=f"Using 'in' on a list ('{var_name}') performs O(n) search. Consider using a set for O(1) lookup.",
                        severity=Severity.LOW,
                        category=IssueCategory.PERFORMANCE,
                        rule_id="PERF-004",
                        location=SourceLocation(
                            file_path=file_path,
                            start_line=i + 1,
                            end_line=i + 1,
                        ),
                        suggestion=f"Change '{var_name}' from a list to a set for membership tests: `{var_name} = set()`, or use a dict for key lookup.",
                    ))

        return issues

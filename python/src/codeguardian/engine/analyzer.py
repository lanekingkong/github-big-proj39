"""
Code Analyzer - The main orchestrator for code analysis.

Combines deterministic rule engine scanning with optional LLM-powered
review. Designed with the Open Code Review hybrid architecture:
- Deterministic Engineering: guarantees correctness for stable checks
- Agent: handles complex, context-dependent analysis
"""
import os
import time
import uuid
from pathlib import Path
from typing import List, Optional, Dict, Any
from concurrent.futures import ThreadPoolExecutor, as_completed

from codeguardian.engine.rule_engine import RuleEngine
from codeguardian.engine.pattern_matcher import PatternMatcher
from codeguardian.engine.security_scanner import SecurityScanner
from codeguardian.models.result import ScanResult, FileResult, Issue, Severity
from codeguardian.models.rule import Rule


# Language detection by file extension
EXTENSION_LANGUAGE_MAP = {
    ".py": "Python", ".pyx": "Python", ".pyi": "Python",
    ".ts": "TypeScript", ".tsx": "TypeScript",
    ".js": "JavaScript", ".jsx": "JavaScript", ".mjs": "JavaScript",
    ".go": "Go",
    ".rs": "Rust",
    ".java": "Java", ".kt": "Kotlin", ".scala": "Scala",
    ".rb": "Ruby",
    ".php": "PHP",
    ".cs": "C#",
    ".c": "C", ".cpp": "C++", ".h": "C/C++", ".hpp": "C/C++",
    ".swift": "Swift",
    ".sql": "SQL",
    ".sh": "Shell", ".bash": "Shell",
    ".yaml": "YAML", ".yml": "YAML",
    ".json": "JSON",
    ".toml": "TOML",
    ".md": "Markdown",
    ".dockerfile": "Dockerfile",
}

# Directories to exclude from scanning
DEFAULT_EXCLUDES = {
    "node_modules", "__pycache__", ".git", ".svn",
    "venv", ".venv", "env", ".env",
    "dist", "build", ".next", ".nuxt",
    "target",  # Rust
    ".idea", ".vscode",
    "coverage", ".nyc_output",
    ".cg-cache", ".cg-reports",
}


class CodeAnalyzer:
    """Main code analysis orchestrator.

    Architecture (inspired by Open Code Review):
    1. File Discovery — determines which files to scan
    2. Rule Matching — assigns precise rules to each file
    3. Deterministic Scan — runs rules with guaranteed correctness
    4. Quality Scoring — calculates 0-100 score
    5. Report Generation — produces structured output
    """

    def __init__(
        self,
        project_path: str,
        languages: Optional[List[str]] = None,
        exclude_dirs: Optional[set] = None,
        max_file_size_kb: int = 500,
        parallel: bool = True,
    ):
        self.project_path = Path(project_path).resolve()
        self.languages = set(languages) if languages else None
        self.exclude_dirs = (exclude_dirs or set()) | DEFAULT_EXCLUDES
        self.max_file_size = max_file_size_kb * 1024
        self.parallel = parallel
        self.rule_engine = RuleEngine()
        self.pattern_matcher = PatternMatcher()

    def scan(self) -> ScanResult:
        """Run full code analysis on the project."""
        start_time = time.time()
        scan_id = str(uuid.uuid4())[:8]

        # Step 1: Discover files
        files = self._discover_files()

        # Step 2: Scan files (parallel or sequential)
        file_results = self._scan_files(files)

        # Step 3: Aggregate results
        all_issues: List[Issue] = []
        for fr in file_results:
            all_issues.extend(fr.issues)

        total_lines = sum(fr.lines_total for fr in file_results)

        # Step 4: Build result
        result = ScanResult(
            id=scan_id,
            project_path=str(self.project_path),
            duration_ms=(time.time() - start_time) * 1000,
            files_scanned=len(file_results),
            total_lines=total_lines,
            issues=all_issues,
            file_results=file_results,
        )
        result.calculate_score()

        # Generate summary
        result.summary = self._generate_summary(result)

        return result

    def _discover_files(self) -> List[Path]:
        """Discover all scannable files in the project.

        Inspired by Open Code Review's precise file selection:
        only scan files we can actually analyze.
        """
        files = []
        for root, dirs, filenames in os.walk(self.project_path):
            # Filter excluded directories
            dirs[:] = [
                d for d in dirs
                if d not in self.exclude_dirs
                and not d.startswith(".")
            ]

            for filename in filenames:
                filepath = Path(root) / filename
                ext = filepath.suffix.lower()

                # Skip unknown extensions
                if ext not in EXTENSION_LANGUAGE_MAP:
                    continue

                # Filter by language if specified
                if self.languages:
                    lang = EXTENSION_LANGUAGE_MAP[ext].lower()
                    if lang not in {l.lower() for l in self.languages}:
                        continue

                # Skip files that are too large
                try:
                    if filepath.stat().st_size > self.max_file_size:
                        continue
                except OSError:
                    continue

                files.append(filepath)

        return files

    def _scan_files(self, files: List[Path]) -> List[FileResult]:
        """Scan files using rule engine."""
        results: List[FileResult] = []

        if self.parallel and len(files) > 1:
            with ThreadPoolExecutor(max_workers=min(os.cpu_count() or 4, len(files))) as executor:
                futures = {
                    executor.submit(self._scan_single_file, f): f
                    for f in files
                }
                for future in as_completed(futures):
                    result = future.result()
                    if result:
                        results.append(result)
        else:
            for file_path in files:
                result = self._scan_single_file(file_path)
                if result:
                    results.append(result)

        return results

    def _scan_single_file(self, file_path: Path) -> Optional[FileResult]:
        """Scan a single file with all applicable rules."""
        try:
            content = file_path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            return None

        lines = content.split("\n")
        start = time.time()

        # Run rule engine scan
        issues = self.rule_engine.scan_file(str(file_path), content)

        # Run pattern matcher (duplicate detection, etc.)
        pattern_issues = self.pattern_matcher.scan(str(file_path), content)
        issues.extend(pattern_issues)

        duration = (time.time() - start) * 1000

        lang = EXTENSION_LANGUAGE_MAP.get(file_path.suffix.lower(), "Unknown")

        return FileResult(
            file_path=str(file_path),
            language=lang,
            issues=issues,
            lines_total=len(lines),
            lines_scanned=len(lines),
            score=max(0, 100 - len(issues) * 2),
            scan_duration_ms=duration,
        )

    def _generate_summary(self, result: ScanResult) -> str:
        """Generate a human-readable summary."""
        if not result.quality_score:
            return "Scan completed."

        issues_by_sev = result.issues_by_severity()

        parts = [
            f"CodeGuardian Scan Summary",
            f"=========================",
            f"Project: {result.project_path}",
            f"Files scanned: {result.files_scanned}",
            f"Total lines: {result.total_lines}",
            f"Duration: {result.duration_ms:.0f}ms",
            f"",
            f"Quality Score: {result.quality_score.score:.1f}/100 ({result.quality_score.grade})",
            f"",
            f"Issues found: {len(result.issues)}",
        ]

        for severity in [Severity.CRITICAL, Severity.HIGH, Severity.MEDIUM, Severity.LOW, Severity.INFO]:
            count = len(issues_by_sev.get(severity, []))
            if count > 0:
                parts.append(f"  {severity.value}: {count}")

        return "\n".join(parts)

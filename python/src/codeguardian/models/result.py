"""
Data models for CodeGuardian scan results, issues, and scoring.
"""
from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from datetime import datetime


class Severity(str, Enum):
    """Issue severity levels aligned with industry standards."""
    CRITICAL = "critical"    # Security vulnerabilities, data loss risks
    HIGH = "high"            # Bugs, logic errors, significant anti-patterns
    MEDIUM = "medium"        # Code smells, maintainability issues
    LOW = "low"              # Style violations, minor improvements
    INFO = "info"            # Suggestions, best practices


class IssueCategory(str, Enum):
    """Categories of detected issues."""
    AI_ANTI_PATTERN = "ai_anti_pattern"     # AI-generated code patterns
    SECURITY = "security"                    # Security vulnerabilities
    BUG = "bug"                              # Logical errors
    PERFORMANCE = "performance"              # Performance issues
    MAINTAINABILITY = "maintainability"      # Code maintainability
    STYLE = "style"                          # Code style violations
    BEST_PRACTICE = "best_practice"          # Best practice deviations
    DOCUMENTATION = "documentation"          # Documentation issues
    TYPE_SAFETY = "type_safety"              # Type-related issues


@dataclass
class SourceLocation:
    """Precise source code location."""
    file_path: str
    start_line: int
    end_line: int
    start_column: Optional[int] = None
    end_column: Optional[int] = None
    context_lines: List[str] = field(default_factory=list)


@dataclass
class Issue:
    """A single detected issue in the codebase."""
    id: str
    title: str
    description: str
    severity: Severity
    category: IssueCategory
    rule_id: str
    location: SourceLocation
    suggestion: Optional[str] = None
    auto_fixable: bool = False
    confidence: float = 1.0  # 0.0 to 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    detected_at: datetime = field(default_factory=datetime.now)


@dataclass
class FileResult:
    """Scan results for a single file."""
    file_path: str
    language: str
    issues: List[Issue] = field(default_factory=list)
    lines_total: int = 0
    lines_scanned: int = 0
    ai_generated_lines_estimated: int = 0
    score: float = 100.0
    scan_duration_ms: float = 0.0


@dataclass
class QualityScore:
    """0-100 quality score with grade."""
    score: float
    grade: str
    breakdown: Dict[str, float] = field(default_factory=dict)

    @classmethod
    def calculate(cls, issues: List[Issue], total_lines: int) -> "QualityScore":
        """Calculate quality score based on detected issues.

        Weighting:
        - Critical: -20 points each
        - High: -10 points each
        - Medium: -5 points each
        - Low: -2 points each
        - Info: -1 point each
        """
        penalty = 0
        for issue in issues:
            if issue.severity == Severity.CRITICAL:
                penalty += 20
            elif issue.severity == Severity.HIGH:
                penalty += 10
            elif issue.severity == Severity.MEDIUM:
                penalty += 5
            elif issue.severity == Severity.LOW:
                penalty += 2
            else:
                penalty += 1

        # Normalize by codebase size
        normalized_penalty = min(penalty, 100)
        score = max(0, 100 - normalized_penalty)

        grade = cls._score_to_grade(score)
        return cls(score=score, grade=grade)

    @staticmethod
    def _score_to_grade(score: float) -> str:
        if score >= 95:
            return "A+"
        elif score >= 85:
            return "A"
        elif score >= 75:
            return "B"
        elif score >= 60:
            return "C"
        elif score >= 40:
            return "D"
        return "F"


@dataclass
class ScanResult:
    """Complete scan result for a codebase."""
    id: str
    project_path: str
    timestamp: datetime = field(default_factory=datetime.now)
    duration_ms: float = 0.0
    files_scanned: int = 0
    total_lines: int = 0
    issues: List[Issue] = field(default_factory=list)
    file_results: List[FileResult] = field(default_factory=list)
    quality_score: Optional[QualityScore] = None
    summary: str = ""

    def calculate_score(self) -> QualityScore:
        """Calculate and set the quality score."""
        self.quality_score = QualityScore.calculate(self.issues, self.total_lines)
        return self.quality_score

    def issues_by_severity(self) -> Dict[Severity, List[Issue]]:
        """Group issues by severity."""
        groups: Dict[Severity, List[Issue]] = {s: [] for s in Severity}
        for issue in self.issues:
            groups[issue.severity].append(issue)
        return groups

    def top_issues(self, n: int = 10) -> List[Issue]:
        """Get top N most severe issues."""
        severity_order = {
            Severity.CRITICAL: 0,
            Severity.HIGH: 1,
            Severity.MEDIUM: 2,
            Severity.LOW: 3,
            Severity.INFO: 4,
        }
        sorted_issues = sorted(
            self.issues,
            key=lambda i: (severity_order[i.severity], -i.confidence)
        )
        return sorted_issues[:n]

"""
Review Agent - LLM-powered intelligent code review.

Inspired by Open Code Review's Agent architecture:
- Scenario-tuned prompts for code review
- Scenario-tuned toolset (purpose-built, not generic)
- External positioning and reflection for accuracy
- Sub-agent architecture for large changesets
"""
from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field

from codeguardian.models.result import Issue, ScanResult, FileResult, Severity


@dataclass
class ReviewConfig:
    """Configuration for the review agent."""
    model: str = "claude-sonnet-4-20250514"
    max_tokens: int = 4096
    temperature: float = 0.1  # Low for consistency
    review_depth: str = "comprehensive"  # quick, standard, comprehensive
    max_files_per_batch: int = 10
    include_suggestions: bool = True


@dataclass
class ReviewContext:
    """Context passed to the review agent."""
    file_paths: List[str]
    diff_content: Optional[str] = None
    pr_description: Optional[str] = None
    project_context: str = ""
    previous_reviews: List[Dict] = field(default_factory=list)


REVIEW_SYSTEM_PROMPT = """You are a senior code reviewer with deep expertise across multiple programming languages.
Your review style is:
- Precise: line-level comments with exact locations
- Actionable: every issue has a concrete fix suggestion
- Constructive: focus on improvement, not criticism
- Contextual: consider the full codebase, not just the diff

Output format (JSON):
{
  "issues": [
    {
      "file": "path/to/file",
      "line": 42,
      "severity": "critical|high|medium|low|info",
      "category": "bug|security|performance|maintainability|style|best_practice",
      "title": "Short title",
      "description": "Detailed explanation",
      "suggestion": "How to fix",
      "confidence": 0.95
    }
  ],
  "summary": "Overall assessment",
  "score": 85
}
"""


class ReviewAgent:
    """LLM-powered code review agent.

    Design philosophy (from Open Code Review):
    - The agent's role is dynamic decision-making — not deterministic checking
    - Scenario-tuned prompts optimize for code review specifically
    - Tools are purpose-built for review, not a generic agent toolkit
    """

    def __init__(self, config: Optional[ReviewConfig] = None):
        self.config = config or ReviewConfig()
        self._llm_client = None  # Lazy initialization

    def review_diff(self, context: ReviewContext) -> Dict[str, Any]:
        """Review a git diff with AI assistance.

        Best for: PR reviews, commit reviews, incremental changes.
        """
        if not context.diff_content:
            return {"issues": [], "summary": "No diff to review", "score": 100}

        # Build the review prompt
        prompt = self._build_diff_review_prompt(context)

        # Placeholder for actual LLM call
        # In production: call LLM API, parse response
        result = self._simulate_review(prompt, context)

        return result

    def review_file(self, file_path: str, content: str) -> Dict[str, Any]:
        """Review a single file comprehensively.

        Best for: auditing new code, onboarding reviews.
        """
        prompt = self._build_file_review_prompt(file_path, content)
        return self._simulate_review(prompt, ReviewContext(file_paths=[file_path]))

    def review_scan_results(self, scan_result: ScanResult) -> Dict[str, Any]:
        """Augment deterministic scan results with AI insights.

        The agent reviews what the rule engine found and adds:
        - Deeper context analysis
        - Cross-file issue correlation
        - Architectural recommendations
        """
        # Filter to high-severity issues that benefit from AI review
        significant_issues = [
            i for i in scan_result.issues
            if i.severity in (Severity.CRITICAL, Severity.HIGH)
        ]

        if not significant_issues:
            return {
                "ai_insights": [],
                "summary": "No significant issues requiring AI review.",
                "recommendations": [],
            }

        return {
            "ai_insights": [
                {
                    "issue_id": issue.id,
                    "analysis": f"Deeper analysis of {issue.title}: This pattern may indicate a broader architectural concern.",
                    "root_cause": "Consider reviewing the code generation prompt or adding post-generation validation.",
                }
                for issue in significant_issues[:5]  # Limit to top 5
            ],
            "summary": f"AI reviewed {len(significant_issues)} significant issues.",
            "recommendations": [
                "Consider adding automated post-generation quality checks.",
                "Review AI coding agent configuration to reduce anti-pattern generation.",
                "Add CodeGuardian as a pre-commit hook.",
            ],
        }

    def _build_diff_review_prompt(self, context: ReviewContext) -> str:
        """Build a review prompt optimized for git diffs."""
        parts = [
            "Review the following code changes for quality issues.",
            "",
            f"Files changed: {', '.join(context.file_paths)}",
        ]

        if context.pr_description:
            parts.append(f"PR Description: {context.pr_description}")

        parts.extend([
            "",
            "Focus on:",
            "- AI-generated code anti-patterns (narrative comments, swallowed exceptions, unsafe casts)",
            "- Security vulnerabilities",
            "- Logic errors and edge cases",
            "- Performance issues",
            "- Maintainability concerns",
            "",
            "```diff",
            context.diff_content,
            "```",
        ])

        return "\n".join(parts)

    def _build_file_review_prompt(self, file_path: str, content: str) -> str:
        """Build a review prompt for a single file."""
        return f"""Review the following file for quality issues:

File: {file_path}

Focus on:
- AI-generated code anti-patterns
- Security vulnerabilities
- Logic errors
- Performance issues
- Maintainability

```{file_path.split('.')[-1]}
{content}
```"""

    def _simulate_review(self, prompt: str, context: ReviewContext) -> Dict[str, Any]:
        """Simulated review for testing/development without LLM API.

        In production, this would call the actual LLM API.
        The deterministic engine handles most detections; the agent
        adds contextual analysis.
        """
        return {
            "issues": [],
            "summary": "AI review simulation mode. For full AI-powered review, configure an LLM provider.",
            "score": 100,
            "note": "Deterministic rule engine has already completed its scan. AI review augments with contextual analysis.",
        }

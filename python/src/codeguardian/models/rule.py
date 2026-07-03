"""
Rule models for CodeGuardian's detection engine.

Rules are organized into RuleSets grouped by Category.
Each rule defines what to detect, how severe it is, and how to fix it.
"""
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from enum import Enum


class RuleCategory(str, Enum):
    """Categories for organizing rules."""
    AI_ANTI_PATTERN = "ai_anti_pattern"
    SECURITY = "security"
    BUG = "bug"
    PERFORMANCE = "performance"
    MAINTAINABILITY = "maintainability"
    STYLE = "style"
    BEST_PRACTICE = "best_practice"
    DOCUMENTATION = "documentation"
    TYPE_SAFETY = "type_safety"


class RuleSeverity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


@dataclass
class Rule:
    """A single detection rule.

    Each rule is deterministic, stable, and focuses on a specific pattern.
    Inspired by AISlop's approach: rules that catch what traditional linters miss.
    """
    id: str
    name: str
    description: str
    category: RuleCategory
    severity: RuleSeverity
    languages: List[str] = field(default_factory=list)
    pattern: Optional[str] = None        # Regex or AST pattern
    ast_node_types: List[str] = field(default_factory=list)
    anti_pattern_code: Optional[str] = None  # Example of bad code
    fix_suggestion: Optional[str] = None     # How to fix
    auto_fixable: bool = False
    enabled: bool = True
    tags: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def matches_language(self, lang: str) -> bool:
        """Check if this rule applies to a given language."""
        if not self.languages:
            return True  # Universal rule
        return lang.lower() in [l.lower() for l in self.languages]


@dataclass
class RuleSet:
    """A collection of related rules."""
    name: str
    description: str
    category: RuleCategory
    rules: List[Rule] = field(default_factory=list)
    version: str = "1.0.0"

    def enabled_rules(self) -> List[Rule]:
        return [r for r in self.rules if r.enabled]

    def rules_for_language(self, lang: str) -> List[Rule]:
        return [r for r in self.enabled_rules() if r.matches_language(lang)]

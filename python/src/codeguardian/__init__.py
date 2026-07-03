"""
CodeGuardian Core Engine - Python Implementation
================================================
The heart of CodeGuardian: deterministic rule engine, AST analysis,
AI anti-pattern detection, and LLM-powered review orchestration.

Inspired by:
- Alibaba Open Code Review: deterministic + agent hybrid architecture
- AISlop: AI-generated code anti-pattern detection
- Superpowers: skills-based agent orchestration
- agent-skills: production-grade engineering skills
"""

__version__ = "1.0.0"
__author__ = "lanekingkong"
__license__ = "MIT"

from codeguardian.engine.analyzer import CodeAnalyzer
from codeguardian.engine.rule_engine import RuleEngine
from codeguardian.engine.pattern_matcher import PatternMatcher
from codeguardian.engine.security_scanner import SecurityScanner
from codeguardian.engine.performance_profiler import PerformanceProfiler
from codeguardian.engine.skills_orchestrator import SkillsOrchestrator
from codeguardian.engine.review_agent import ReviewAgent
from codeguardian.models.result import ScanResult, Issue, Severity, QualityScore
from codeguardian.models.rule import Rule, RuleSet, RuleCategory

__all__ = [
    "CodeAnalyzer",
    "RuleEngine",
    "PatternMatcher",
    "SecurityScanner",
    "PerformanceProfiler",
    "SkillsOrchestrator",
    "ReviewAgent",
    "ScanResult",
    "Issue",
    "Severity",
    "QualityScore",
    "Rule",
    "RuleSet",
    "RuleCategory",
]

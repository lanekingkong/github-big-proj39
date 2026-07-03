"""
CodeGuardian CLI - Python command-line interface.

Entry point for the codeguardian-core Python package.
"""
import sys
import json
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import print as rprint

from codeguardian.engine.analyzer import CodeAnalyzer
from codeguardian.engine.skills_orchestrator import SkillsOrchestrator
from codeguardian.models.result import Severity

app = typer.Typer(
    name="cg-core",
    help="CodeGuardian Core - AI-powered code quality analysis",
    add_completion=False,
)
console = Console()


@app.command()
def scan(
    path: str = typer.Argument(".", help="Project path to scan"),
    output: Optional[str] = typer.Option(None, "--output", "-o", help="Output file for JSON results"),
    format: str = typer.Option("text", "--format", "-f", help="Output format: text, json, sarif"),
    severity: str = typer.Option("low", "--severity", "-s", help="Minimum severity: critical, high, medium, low, info"),
    lang: Optional[str] = typer.Option(None, "--lang", "-l", help="Comma-separated languages to scan"),
) -> None:
    """Scan a codebase for quality issues."""
    project_path = Path(path).resolve()
    if not project_path.exists():
        console.print(f"[red]Error:[/red] Path '{path}' does not exist.")
        raise typer.Exit(1)

    languages = lang.split(",") if lang else None

    with console.status("[bold green]Scanning codebase..."):
        analyzer = CodeAnalyzer(str(project_path), languages=languages)
        result = analyzer.scan()

    severity_filter = severity.lower() if severity != "all" else None
    if severity_filter:
        sev_levels = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}
        min_level = sev_levels.get(severity_filter, 3)
        result.issues = [
            i for i in result.issues
            if sev_levels.get(i.severity.value, 99) <= min_level
        ]

    if format == "json":
        _output_json(result, output)
    elif format == "sarif":
        _output_sarif(result, output)
    else:
        _output_text(result)

    if result.quality_score and result.quality_score.score < 70:
        raise typer.Exit(1)


@app.command()
def skills(
    action: str = typer.Argument("list", help="Action: list, install, create"),
    name: Optional[str] = typer.Option(None, "--name", "-n", help="Skill name"),
    category: Optional[str] = typer.Option(None, "--category", "-c", help="Filter by category"),
) -> None:
    """Manage CodeGuardian skills."""
    orchestrator = SkillsOrchestrator()

    if action == "list":
        skills_list = orchestrator.list_skills(category)

        table = Table(title="Available Skills")
        table.add_column("Name", style="cyan")
        table.add_column("Version")
        table.add_column("Category")
        table.add_column("Trigger")
        table.add_column("Description")

        for skill in skills_list:
            table.add_row(
                skill.name,
                skill.version,
                skill.category,
                skill.trigger.value,
                skill.description[:60] + "..." if len(skill.description) > 60 else skill.description,
            )

        console.print(table)
    elif action == "install":
        console.print(f"[yellow]Installing skill: {name}...")
        # Placeholder for skill installation
    elif action == "create":
        console.print(f"[yellow]Creating skill: {name}...")
        # Placeholder for skill creation


@app.command()
def review(
    path: str = typer.Argument(..., help="File or directory to review"),
    model: str = typer.Option("claude", "--model", "-m", help="LLM model for AI review"),
) -> None:
    """AI-powered code review (requires LLM configuration)."""
    from codeguardian.engine.review_agent import ReviewAgent, ReviewConfig

    file_path = Path(path)
    if not file_path.exists():
        console.print(f"[red]Error:[/red] '{path}' not found.")
        raise typer.Exit(1)

    console.print(f"[yellow]AI review requires LLM configuration. See docs for setup.[/yellow]")
    console.print(f"[yellow]Use `cg scan` for deterministic rule-based scanning.[/yellow]")


def _output_text(result) -> None:
    """Render scan results as rich text."""
    score = result.quality_score

    # Header
    color = "green" if score and score.score >= 75 else "yellow" if score and score.score >= 50 else "red"
    console.print(Panel.fit(
        f"[bold {color}]Quality Score: {score.score:.1f}/100 ({score.grade})[/bold {color}]",
        title="CodeGuardian Scan Results",
        border_style=color,
    ))

    # Summary
    console.print(f"Files: {result.files_scanned} | Lines: {result.total_lines} | Issues: {len(result.issues)} | Duration: {result.duration_ms:.0f}ms")

    # Issues table
    if result.issues:
        console.print()
        table = Table(title="Detected Issues", show_lines=True)
        table.add_column("Severity", style="bold")
        table.add_column("Category")
        table.add_column("Title")
        table.add_column("Location")
        table.add_column("Suggestion")

        sev_colors = {
            Severity.CRITICAL: "red",
            Severity.HIGH: "orange1",
            Severity.MEDIUM: "yellow",
            Severity.LOW: "blue",
            Severity.INFO: "dim",
        }

        for issue in result.top_issues(20):
            color = sev_colors.get(issue.severity, "white")
            table.add_row(
                f"[{color}]{issue.severity.value.upper()}[/{color}]",
                issue.category.value,
                issue.title,
                f"{issue.location.file_path}:{issue.location.start_line}",
                issue.suggestion or "-",
            )

        console.print(table)


def _output_json(result, output_path: Optional[str]) -> None:
    """Output results as JSON."""
    import orjson

    data = {
        "id": result.id,
        "project_path": result.project_path,
        "duration_ms": result.duration_ms,
        "files_scanned": result.files_scanned,
        "total_lines": result.total_lines,
        "quality_score": {
            "score": result.quality_score.score if result.quality_score else 0,
            "grade": result.quality_score.grade if result.quality_score else "N/A",
        },
        "issues": [
            {
                "id": i.id,
                "title": i.title,
                "description": i.description,
                "severity": i.severity.value,
                "category": i.category.value,
                "rule_id": i.rule_id,
                "file": i.location.file_path,
                "line": i.location.start_line,
                "suggestion": i.suggestion,
                "auto_fixable": i.auto_fixable,
            }
            for i in result.issues
        ],
    }

    json_str = orjson.dumps(data, option=orjson.OPT_INDENT_2).decode()

    if output_path:
        Path(output_path).write_text(json_str)
        console.print(f"Results written to [cyan]{output_path}[/cyan]")
    else:
        print(json_str)


def _output_sarif(result, output_path: Optional[str]) -> None:
    """Output results in SARIF format (for GitHub Code Scanning)."""
    sarif = {
        "$schema": "https://raw.githubusercontent.com/oasis-tcs/sarif-spec/master/Schemata/sarif-schema-2.1.0.json",
        "version": "2.1.0",
        "runs": [{
            "tool": {
                "driver": {
                    "name": "CodeGuardian",
                    "version": "1.0.0",
                    "informationUri": "https://github.com/lanekingkong/codeguardian",
                }
            },
            "results": [
                {
                    "ruleId": issue.rule_id,
                    "level": _severity_to_sarif(issue.severity),
                    "message": {"text": f"{issue.title}: {issue.description}"},
                    "locations": [{
                        "physicalLocation": {
                            "artifactLocation": {"uri": issue.location.file_path},
                            "region": {"startLine": issue.location.start_line},
                        }
                    }],
                }
                for issue in result.issues
            ],
        }],
    }

    import orjson
    sarif_str = orjson.dumps(sarif, option=orjson.OPT_INDENT_2).decode()

    if output_path:
        Path(output_path).write_text(sarif_str)
    else:
        print(sarif_str)


def _severity_to_sarif(severity: Severity) -> str:
    """Map CodeGuardian severity to SARIF level."""
    return {
        Severity.CRITICAL: "error",
        Severity.HIGH: "error",
        Severity.MEDIUM: "warning",
        Severity.LOW: "note",
        Severity.INFO: "none",
    }.get(severity, "warning")


if __name__ == "__main__":
    app()

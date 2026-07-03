"""
Skills Orchestrator - The brain of CodeGuardian's skills system.

Inspired by Superpowers (obra/superpowers) and agent-skills (addyosmani):
- Composable skills that trigger based on context
- Skill lifecycle: discover → match → execute → verify
- Supports multiple agent harnesses (Claude Code, Cursor, Codex, etc.)

Skills are plain Markdown files following the SKILL.md format,
making them portable across any AI coding agent.
"""
import os
import yaml
from pathlib import Path
from typing import List, Dict, Optional, Any
from dataclasses import dataclass, field
from enum import Enum


class SkillTrigger(str, Enum):
    """When a skill should be activated."""
    MANUAL = "manual"           # User explicitly invokes
    AUTO = "auto"               # Automatically on matching context
    PRE_COMMIT = "pre_commit"   # Before git commit
    POST_GENERATION = "post_generation"  # After AI code generation
    ON_REVIEW = "on_review"     # During code review
    CI_CHECK = "ci_check"       # In CI pipeline


@dataclass
class SkillMetadata:
    """Metadata for a skill parsed from its SKILL.md frontmatter."""
    name: str
    version: str = "1.0.0"
    description: str = ""
    trigger: SkillTrigger = SkillTrigger.MANUAL
    category: str = "general"
    languages: List[str] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    author: str = ""
    tags: List[str] = field(default_factory=list)


@dataclass
class Skill:
    """A loaded skill ready for execution."""
    metadata: SkillMetadata
    path: Path
    content: str
    hooks: Dict[str, str] = field(default_factory=dict)  # hook_name → script/content


class SkillsOrchestrator:
    """Manages skill discovery, loading, matching, and execution.

    Key design decisions (from Superpowers):
    - Skills are self-contained directories with SKILL.md
    - Auto-activation based on context matching
    - Skills can chain: one skill can invoke another
    - Verification gates after each skill execution
    """

    DEFAULT_SKILLS_DIRS = [
        ".cg/skills",           # Project-local skills
        "~/.codeguardian/skills",  # User-global skills
        "skills/",              # Bundled skills
    ]

    def __init__(self, skills_dirs: Optional[List[str]] = None):
        self.skills_dirs = skills_dirs or self.DEFAULT_SKILLS_DIRS
        self.skills: Dict[str, Skill] = {}
        self._discover_skills()

    def _discover_skills(self):
        """Discover all available skills from skills directories."""
        for dir_path in self.skills_dirs:
            expanded = Path(os.path.expanduser(dir_path))
            if not expanded.exists():
                continue

            for skill_dir in expanded.iterdir():
                if not skill_dir.is_dir():
                    continue

                skill_md = skill_dir / "SKILL.md"
                if not skill_md.exists():
                    continue

                try:
                    skill = self._load_skill(skill_dir, skill_md)
                    if skill:
                        self.skills[skill.metadata.name] = skill
                except Exception:
                    continue

    def _load_skill(self, skill_dir: Path, skill_md: Path) -> Optional[Skill]:
        """Load a skill from its directory."""
        content = skill_md.read_text(encoding="utf-8")
        metadata = self._parse_frontmatter(content)

        if not metadata:
            return None

        return Skill(
            metadata=metadata,
            path=skill_dir,
            content=content,
        )

    def _parse_frontmatter(self, content: str) -> Optional[SkillMetadata]:
        """Parse YAML frontmatter from SKILL.md.

        Expected format:
        ---
        name: my-skill
        version: 1.0.0
        description: What this skill does
        trigger: auto
        category: code-quality
        languages: [python, typescript]
        ---
        # Skill content...
        """
        if not content.startswith("---"):
            return None

        parts = content.split("---", 2)
        if len(parts) < 3:
            return None

        try:
            frontmatter = yaml.safe_load(parts[1])
            if not isinstance(frontmatter, dict):
                return None

            return SkillMetadata(
                name=frontmatter.get("name", ""),
                version=frontmatter.get("version", "1.0.0"),
                description=frontmatter.get("description", ""),
                trigger=SkillTrigger(frontmatter.get("trigger", "manual")),
                category=frontmatter.get("category", "general"),
                languages=frontmatter.get("languages", []),
                dependencies=frontmatter.get("dependencies", []),
                author=frontmatter.get("author", ""),
                tags=frontmatter.get("tags", []),
            )
        except Exception:
            return None

    def list_skills(self, category: Optional[str] = None) -> List[SkillMetadata]:
        """List all available skills, optionally filtered by category."""
        skills = list(self.skills.values())
        if category:
            skills = [s for s in skills if s.metadata.category == category]
        return [s.metadata for s in skills]

    def get_skill(self, name: str) -> Optional[Skill]:
        """Get a skill by name."""
        return self.skills.get(name)

    def match_skills(self, context: Dict[str, Any]) -> List[Skill]:
        """Find skills that match the given context.

        Context can include:
        - language: programming language
        - file_paths: files being worked on
        - operation: what the user/agent is doing
        - trigger: the event that caused this matching
        """
        matched = []
        trigger = context.get("trigger", "")
        language = context.get("language", "")

        for skill in self.skills.values():
            meta = skill.metadata

            # Filter by trigger
            if trigger and meta.trigger != SkillTrigger(trigger) and meta.trigger != SkillTrigger.AUTO:
                continue

            # Filter by language
            if language and meta.languages:
                if language.lower() not in [l.lower() for l in meta.languages]:
                    continue

            matched.append(skill)

        return matched

    def install_skill(self, skill_path: str) -> bool:
        """Install a skill from a directory or git repository."""
        # Placeholder for skill installation logic
        # Would handle: git clone, local copy, marketplace fetch
        pass

    def create_skill(
        self,
        name: str,
        description: str,
        category: str = "general",
        languages: Optional[List[str]] = None,
        trigger: SkillTrigger = SkillTrigger.MANUAL,
    ) -> Optional[Path]:
        """Create a new skill scaffold."""
        skill_dir = Path(self.skills_dirs[0]) / name
        skill_dir.mkdir(parents=True, exist_ok=True)

        frontmatter = {
            "name": name,
            "version": "1.0.0",
            "description": description,
            "trigger": trigger.value,
            "category": category,
            "languages": languages or [],
            "tags": [],
        }

        content = "---\n"
        content += yaml.dump(frontmatter, default_flow_style=False)
        content += "---\n\n"
        content += f"# {name}\n\n"
        content += f"{description}\n\n"
        content += "## Usage\n\n"
        content += "Describe how to use this skill.\n\n"
        content += "## Verification\n\n"
        content += "How to verify the skill executed correctly.\n"

        skill_md = skill_dir / "SKILL.md"
        skill_md.write_text(content, encoding="utf-8")

        return skill_dir

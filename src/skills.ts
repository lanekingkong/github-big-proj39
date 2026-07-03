/**
 * CodeGuardian Skills Registry — TypeScript
 *
 * Programmatic interface for managing skills.
 */
import { readFileSync, readdirSync, existsSync } from 'fs';
import { join, resolve } from 'path';
import { parse as parseYaml } from 'yaml';

export interface SkillDefinition {
  name: string;
  version: string;
  description: string;
  trigger: 'manual' | 'auto' | 'pre_commit' | 'post_generation' | 'on_review';
  category: string;
  languages: string[];
  dependencies: string[];
  tags: string[];
  path: string;
}

export class SkillsRegistry {
  private skillsDirs: string[];
  private skills: Map<string, SkillDefinition> = new Map();

  constructor(skillsDirs?: string[]) {
    this.skillsDirs = skillsDirs || [
      '.cg/skills',
      join(process.env.HOME || '~', '.codeguardian/skills'),
      'skills/',
    ];
    this.discover();
  }

  /**
   * Discover all available skills from configured directories.
   */
  discover(): void {
    this.skills.clear();

    for (const dir of this.skillsDirs) {
      const expandedDir = resolve(dir);
      if (!existsSync(expandedDir)) continue;

      try {
        const entries = readdirSync(expandedDir, { withFileTypes: true });
        for (const entry of entries) {
          if (!entry.isDirectory()) continue;

          const skillFile = join(expandedDir, entry.name, 'SKILL.md');
          if (!existsSync(skillFile)) continue;

          try {
            const skill = this.parseSkill(skillFile, join(expandedDir, entry.name));
            if (skill) {
              this.skills.set(skill.name, skill);
            }
          } catch {
            // Skip invalid skills
          }
        }
      } catch {
        // Skip inaccessible directories
      }
    }
  }

  /**
   * Parse a SKILL.md file into a SkillDefinition.
   */
  private parseSkill(filePath: string, dirPath: string): SkillDefinition | null {
    const content = readFileSync(filePath, 'utf-8');

    // Parse YAML frontmatter
    if (!content.startsWith('---')) return null;

    const parts = content.split('---', 3);
    if (parts.length < 3) return null;

    try {
      const frontmatter = parseYaml(parts[1]);
      if (!frontmatter || typeof frontmatter !== 'object') return null;

      return {
        name: frontmatter.name || '',
        version: frontmatter.version || '1.0.0',
        description: frontmatter.description || '',
        trigger: frontmatter.trigger || 'manual',
        category: frontmatter.category || 'general',
        languages: frontmatter.languages || [],
        dependencies: frontmatter.dependencies || [],
        tags: frontmatter.tags || [],
        path: dirPath,
      };
    } catch {
      return null;
    }
  }

  /**
   * List all skills, optionally filtered by category.
   */
  list(category?: string): SkillDefinition[] {
    const all = Array.from(this.skills.values());
    if (category) {
      return all.filter(s => s.category === category);
    }
    return all;
  }

  /**
   * Get a specific skill by name.
   */
  get(name: string): SkillDefinition | undefined {
    return this.skills.get(name);
  }

  /**
   * Match skills to a context (language, trigger type).
   */
  match(context: { language?: string; trigger?: string }): SkillDefinition[] {
    return Array.from(this.skills.values()).filter(skill => {
      if (context.language && skill.languages.length > 0) {
        if (!skill.languages.map(l => l.toLowerCase()).includes(context.language.toLowerCase())) {
          return false;
        }
      }
      if (context.trigger && skill.trigger !== context.trigger && skill.trigger !== 'auto') {
        return false;
      }
      return true;
    });
  }
}

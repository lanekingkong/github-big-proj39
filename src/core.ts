/**
 * CodeGuardian Core — TypeScript library API
 */
import { execSync } from 'child_process';
import { resolve } from 'path';

export interface CodeGuardianConfig {
  projectPath: string;
  languages?: string[];
  severityThreshold?: string;
  rulesDir?: string;
  parallel?: boolean;
}

export interface ScanOptions {
  format?: 'json' | 'sarif' | 'text';
  outputFile?: string;
  severity?: string;
}

export interface ScanIssue {
  id: string;
  title: string;
  description: string;
  severity: string;
  category: string;
  file: string;
  line: number;
  suggestion?: string;
  autoFixable: boolean;
}

export interface ScanResult {
  id: string;
  projectPath: string;
  score: number;
  grade: string;
  filesScanned: number;
  totalLines: number;
  issues: ScanIssue[];
  durationMs: number;
}

export class CodeGuardian {
  private config: CodeGuardianConfig;

  constructor(config: CodeGuardianConfig) {
    this.config = {
      parallel: true,
      severityThreshold: 'low',
      ...config,
    };
  }

  async scan(options: ScanOptions = {}): Promise<ScanResult> {
    const args = this.buildScanArgs(options);
    const cmd = `python -m codeguardian.cli ${args.join(' ')}`;

    try {
      const output = execSync(cmd, {
        encoding: 'utf-8',
        maxBuffer: 50 * 1024 * 1024,
        cwd: this.config.projectPath,
      });

      if (options.format === 'json') {
        return JSON.parse(output) as ScanResult;
      }

      // Parse text output
      return this.parseTextOutput(output);
    } catch (error: any) {
      if (error.stdout) {
        try {
          return JSON.parse(error.stdout) as ScanResult;
        } catch {
          throw new Error(`Scan failed: ${error.stderr || error.message}`);
        }
      }
      throw error;
    }
  }

  private buildScanArgs(options: ScanOptions): string[] {
    const args = ['scan', resolve(this.config.projectPath)];

    if (options.format) args.push('-f', options.format);
    if (options.outputFile) args.push('-o', options.outputFile);
    if (options.severity || this.config.severityThreshold) {
      args.push('-s', options.severity || this.config.severityThreshold!);
    }
    if (this.config.languages?.length) {
      args.push('-l', this.config.languages.join(','));
    }

    return args;
  }

  private parseTextOutput(output: string): ScanResult {
    const scoreMatch = output.match(/Quality Score: ([\d.]+)\/100 \(([A-F][+-]?)\)/);
    const filesMatch = output.match(/Files: (\d+)/);
    const linesMatch = output.match(/Lines: (\d+)/);
    const issuesMatch = output.match(/Issues: (\d+)/);
    const durationMatch = output.match(/Duration: ([\d.]+)ms/);

    return {
      id: `scan-${Date.now()}`,
      projectPath: this.config.projectPath,
      score: scoreMatch ? parseFloat(scoreMatch[1]) : 0,
      grade: scoreMatch ? scoreMatch[2] : 'N/A',
      filesScanned: filesMatch ? parseInt(filesMatch[1]) : 0,
      totalLines: linesMatch ? parseInt(linesMatch[1]) : 0,
      issues: [],
      durationMs: durationMatch ? parseFloat(durationMatch[1]) : 0,
    };
  }
}

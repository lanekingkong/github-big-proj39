#!/usr/bin/env node
/**
 * CodeGuardian CLI - TypeScript Entry Point
 *
 * The main CLI for CodeGuardian. Provides:
 * - `cg scan` — deterministic rule-based code scanning
 * - `cg audit` — comprehensive quality audit
 * - `cg skills` — skills management
 * - `cg review` — AI-powered code review
 * - `cg ci-check` — CI/CD quality gate
 */
import { Command } from 'commander';
import chalk from 'chalk';
import ora from 'ora';
import { version } from '../package.json';

const program = new Command();

program
  .name('cg')
  .description('CodeGuardian — AI-powered code quality guardian')
  .version(version, '-v, --version', 'Output the current version')
  .addHelpText('beforeAll', `
  ${chalk.bold.cyan('🛡️  CodeGuardian')} v${version}
  ${chalk.dim('The all-in-one code quality guardian for the AI era')}
  `);

// ─── scan ───────────────────────────────────────────────
program
  .command('scan [path]')
  .description('Scan a codebase for quality issues (deterministic)')
  .option('-o, --output <file>', 'Output JSON/SARIF to file')
  .option('-f, --format <format>', 'Output format: text, json, sarif', 'text')
  .option('-s, --severity <level>', 'Min severity: critical, high, medium, low', 'low')
  .option('-l, --lang <langs>', 'Comma-separated languages', '')
  .option('--no-parallel', 'Disable parallel scanning')
  .action(async (path: string = '.', options: any) => {
    const spinner = ora('Scanning codebase...').start();

    try {
      // Call Python core engine via subprocess
      const { execSync } = await import('child_process');
      const cmd = buildPythonCommand('scan', path, options);
      const output = execSync(cmd, { encoding: 'utf-8', maxBuffer: 50 * 1024 * 1024 });
      spinner.stop();
      process.stdout.write(output);
      process.exit(0);
    } catch (error: any) {
      spinner.fail('Scan failed');
      if (error.stdout) process.stdout.write(error.stdout);
      if (error.stderr) process.stderr.write(error.stderr);
      process.exit(1);
    }
  });

// ─── audit ──────────────────────────────────────────────
program
  .command('audit [path]')
  .description('Run full quality audit (rules + security + performance)')
  .option('-l, --lang <langs>', 'Comma-separated languages')
  .option('--gate <score>', 'Quality gate threshold (0-100)')
  .action(async (path: string = '.', options: any) => {
    const spinner = ora('Running full audit...').start();
    try {
      const { execSync } = await import('child_process');
      const args = ['scan', path];
      if (options.lang) args.push('-l', options.lang);
      args.push('-s', 'medium');
      const cmd = `python -m codeguardian.cli ${args.join(' ')}`;
      const output = execSync(cmd, { encoding: 'utf-8', maxBuffer: 50 * 1024 * 1024 });
      spinner.stop();
      process.stdout.write(output);

      if (options.gate) {
        // Check quality gate
        const score = parseFloat(output.match(/Score: ([\d.]+)/)?.[1] || '0');
        if (score < parseInt(options.gate)) {
          console.error(chalk.red(`\nQuality gate failed: ${score} < ${options.gate}`));
          process.exit(1);
        }
        console.log(chalk.green(`\nQuality gate passed: ${score} >= ${options.gate}`));
      }
      process.exit(0);
    } catch (error: any) {
      spinner.fail('Audit failed');
      if (error.stdout) process.stdout.write(error.stdout);
      process.exit(1);
    }
  });

// ─── skills ─────────────────────────────────────────────
program
  .command('skills [action]')
  .description('Manage CodeGuardian skills')
  .option('-n, --name <name>', 'Skill name')
  .option('-c, --category <cat>', 'Filter by category')
  .action(async (action: string = 'list', options: any) => {
    try {
      const { execSync } = await import('child_process');
      const args = ['skills', action];
      if (options.name) args.push('-n', options.name);
      if (options.category) args.push('-c', options.category);
      const cmd = `python -m codeguardian.cli ${args.join(' ')}`;
      const output = execSync(cmd, { encoding: 'utf-8' });
      process.stdout.write(output);
      process.exit(0);
    } catch (error: any) {
      console.error(chalk.red('Skills operation failed'));
      process.exit(1);
    }
  });

// ─── review ─────────────────────────────────────────────
program
  .command('review <path>')
  .description('AI-powered code review (requires LLM config)')
  .option('-m, --model <model>', 'LLM model to use', 'claude')
  .action(async (path: string, options: any) => {
    const spinner = ora('Running AI review...').start();
    try {
      const { execSync } = await import('child_process');
      const cmd = `python -m codeguardian.cli review ${path} -m ${options.model}`;
      const output = execSync(cmd, { encoding: 'utf-8' });
      spinner.stop();
      process.stdout.write(output);
      process.exit(0);
    } catch (error: any) {
      spinner.fail('Review failed');
      process.exit(1);
    }
  });

// ─── ci-check ───────────────────────────────────────────
program
  .command('ci-check')
  .description('CI/CD quality gate check')
  .option('--gate <score>', 'Minimum quality score', '80')
  .option('--sarif <file>', 'Output SARIF file for GitHub Code Scanning')
  .action(async (options: any) => {
    const spinner = ora('Running CI quality check...').start();
    try {
      const { execSync } = await import('child_process');
      const args = ['scan', '.', '-f', 'json', '-s', 'high'];
      if (options.sarif) args.push('--output', options.sarif);

      const cmd = `python -m codeguardian.cli ${args.join(' ')}`;
      const output = execSync(cmd, { encoding: 'utf-8', maxBuffer: 50 * 1024 * 1024 });
      spinner.stop();

      const result = JSON.parse(output);
      const score = result.quality_score?.score || 0;
      const gate = parseInt(options.gate);

      console.log(chalk.bold(`CodeGuardian CI Check`));
      console.log(`Score: ${score}/100 | Gate: ${gate}`);
      console.log(`Issues: ${result.issues?.length || 0}`);

      if (score >= gate) {
        console.log(chalk.green('✓ Quality gate passed'));
        process.exit(0);
      } else {
        console.log(chalk.red(`✗ Quality gate failed (${score} < ${gate})`));
        process.exit(1);
      }
    } catch (error: any) {
      spinner.fail('CI check failed');
      process.exit(1);
    }
  });

// ─── helpers ────────────────────────────────────────────
function buildPythonCommand(command: string, path: string, options: any): string {
  const args = [command, path];

  if (options.format && options.format !== 'text') args.push('-f', options.format);
  if (options.severity) args.push('-s', options.severity);
  if (options.lang) args.push('-l', options.lang);
  if (options.output) args.push('-o', options.output);

  return `python -m codeguardian.cli ${args.join(' ')}`;
}

// Parse
program.parse(process.argv);

// Show help if no command given
if (!process.argv.slice(2).length) {
  program.outputHelp();
}

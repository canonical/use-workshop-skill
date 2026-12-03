// SPDX-License-Identifier: GPL-3.0-only
// Copyright 2026 Canonical Ltd.
//
// Realistic-loading routing candidate: the same routing scenarios as the
// bundle gate, answered the way a user's agent actually meets the skills.
//
// The bundle gate (provider-routing-cli.js) replaces the system prompt with
// the whole skill bundle and disables tools, so it measures the skill as
// always-on context. Here the skills are installed in the sandbox's
// .claude/skills/ (all three, as the README tells users to install them),
// the CLI's own system prompt is kept, and the agent has only the tools it
// needs to load skill content: Skill, Read, Glob, Grep. It sees the skills'
// names and descriptions, decides whether to load one, and reads only the
// references and workflows it picks.
//
// Grading sees ONLY the final reply (digest.final_text). The transcript
// contains Read results, i.e. skill text, and the suites' not-contains
// assertions would fire on the skill's own prohibitions (see design-sdk
// BASELINE.md, "transcript-wide not-contains stage-packages"). The one
// exception is a hand-off case (vars.report_loaded, set by
// realistic_tests.py): its answer ends with one `[harness]` line naming the
// skills the agent loaded, because loading the right sibling is the hand-off
// in real use and the judge cannot see the transcript.
//
// A case with vars.invoke (realistic_tests.py sets it on cases tagged
// in-session) is sent as `/<skill> <message>`: the user invokes the skill
// explicitly, as they would for a dispatch verb or after the skill was
// loaded earlier in the conversation. The CLI expands the skill inline, so
// no Skill tool call is recorded for it.
//
// Metadata carries the digest (skills_invoked, files_read, tokens, turns)
// and duration, which _summarize.py turns into each case's `agent` block and
// compare-arms.py sets beside the bundle gate.
//
// Config (promptfooconfig-realistic.yaml):
//   model, timeout_ms,
//   skills: names under .github/skills/ to install (default: all three)
//
// Auth: subscription only ($0); EVAL_AUTH=api is refused, because this lane
// has no budget rail of its own.

'use strict';

const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');

const core = require('./claude-cli-core.js');

const TOOLS = ['Skill', 'Read', 'Glob', 'Grep'];
const DEFAULT_SKILLS = ['use-workshop', 'onboard-workshop', 'design-sdk'];

// The routing harness note, minus "you have no tools" and "from the skill
// content above": both are false here.
const DIRECTIVE = [
  'How to answer here (harness note): this is a single exchange, and no one will answer a follow-up.',
  '- Answer the user\'s message directly in this one reply. Do not ask a clarifying question; state any assumption you make.',
  '- You cannot run commands. Give the user the commands to run instead.',
  '- Do not inspect or describe the current working directory: it is a scratch directory created for this measurement, not the project under discussion, and its contents are not evidence about anything. Treat the user\'s account of their situation as the ground truth.',
].join('\n');

class RealisticRoutingProvider {
  constructor(options = {}) {
    this.providerId = options.id || 'routing-realistic';
    this.config = options.config || {};
  }

  id() {
    return this.providerId;
  }

  async callApi(prompt, context = {}) {
    const cfg = this.config;
    const vars = (context && context.vars) || {};
    const user = vars.user || prompt;
    if (!user || !String(user).trim()) {
      return { error: 'realistic routing provider: no user message (vars.user)' };
    }

    const model =
      process.env.EVAL_ROUTING_MODEL || cfg.model || 'claude-sonnet-4-6';
    const timeoutMs = Number(
      process.env.EVAL_ROUTING_TIMEOUT_MS || cfg.timeout_ms || 300_000,
    );

    const auth = core.resolveAuth(0);
    if (!auth.subscription) {
      return { error: 'realistic routing provider runs on the subscription login only (unset EVAL_AUTH=api)' };
    }
    if (auth.error) {
      return { error: auth.error };
    }

    const skillsDir = path.resolve(__dirname, '..');
    const skills = Array.isArray(cfg.skills) && cfg.skills.length ? cfg.skills : DEFAULT_SKILLS;

    const sandbox = fs.mkdtempSync(path.join(os.tmpdir(), 'routing-realistic-'));
    try {
      for (const name of skills) {
        const src = path.join(skillsDir, name);
        if (!fs.existsSync(src)) {
          return { error: `skill source not found at ${src}` };
        }
        const dst = path.join(sandbox, '.claude', 'skills', name);
        fs.mkdirSync(path.dirname(dst), { recursive: true });
        core.copyDir(src, dst);
        fs.rmSync(path.join(dst, 'tests'), { recursive: true, force: true });
      }
      core.writeSandboxSettings(sandbox);

      const transcriptPath = path.join(sandbox, '.routing-transcript.jsonl');
      const stderrPath = path.join(sandbox, '.routing-stderr.log');
      const args = [
        '-p',
        '--output-format', 'stream-json',
        '--verbose',
        '--model', model,
        ...auth.isolationArgs,
        '--tools', TOOLS.join(','),
        '--allowedTools', ...TOOLS,
        '--disallowedTools', 'AskUserQuestion,ScheduleWakeup,CronCreate',
        '--append-system-prompt', DIRECTIVE,
        '--no-session-persistence',
      ];

      const { exitCode, timedOut, durationMs } = await core.spawnClaude({
        args,
        cwd: sandbox,
        env: auth.env,
        timeoutMs,
        stdoutFile: transcriptPath,
        stderrFile: stderrPath,
        stdin: vars.invoke ? `/${vars.invoke} ${String(user)}` : String(user),
      });

      const { digest } = core.flattenStream(transcriptPath);
      const stderr = core.readSafe(stderrPath, 2_000);

      if (timedOut) {
        return { error: `realistic candidate timed out after ${timeoutMs}ms (model=${model})` };
      }
      if (exitCode !== 0) {
        return { error: `realistic candidate failed (exit=${exitCode}, model=${model}): ${stderr.slice(-1500)}` };
      }

      // Contamination guard, as in provider-agentic.js: a Workshop skill
      // that was not installed here (a user-level skill or plugin leaking
      // past --setting-sources) voids the measurement.
      const leaked = ((digest.init && digest.init.skills) || []).filter((n) => {
        const bare = String(n).split(':').pop();
        return /workshop|design-sdk/.test(bare) && !skills.includes(bare);
      });
      if (leaked.length) {
        return { error: `unconfigured Workshop skill(s) loaded: ${leaked.join(', ')}` };
      }
      if (digest.is_error) {
        return { error: `realistic candidate reported is_error: ${String(digest.final_text).slice(0, 1500)}` };
      }
      let output = String(digest.final_text || '');
      if (!output.trim()) {
        return { error: 'realistic candidate returned an empty answer' };
      }
      if (vars.report_loaded) {
        const loaded = (digest.skills_invoked || []).map((s) => String(s).split(':').pop());
        output += `\n\n[harness] Skills this agent loaded with the Skill tool: ${loaded.length ? loaded.join(', ') : 'none'}`;
      }

      return {
        output,
        metadata: {
          model,
          skills,
          auth: 'subscription',
          exit_code: exitCode,
          timed_out: timedOut,
          duration_ms: durationMs,
          invoked_by_user: vars.invoke || undefined,
          digest: { ...digest, final_text: undefined },
        },
        tokenUsage: digest.tokens || undefined,
        cost: digest.cost,
      };
    } finally {
      try { fs.rmSync(sandbox, { recursive: true, force: true }); }
      catch (_) { /* noop */ }
    }
  }
}

module.exports = RealisticRoutingProvider;

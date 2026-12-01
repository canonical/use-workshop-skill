// SPDX-License-Identifier: GPL-3.0-only
// Copyright 2026 Canonical Ltd.
//
// Shared plumbing for every promptfoo provider that shells out to the
// `claude` CLI (agentic tasks, reconstruction candidate, tool-less routing
// candidate, local judge). Extracted 2026-08-20 from three near-identical
// provider files; the flattenStream here is the richer reconstruction
// variant, which records apiKeySource/mcp/plugins on the [SYSTEM init] line —
// the evidence that a subscription-mode run really used the CLI login
// (apiKeySource=none) and loaded nothing from user-level config.
//
// Auth modes (resolveAuth):
//   subscription (default) — run on the local CLI login. `--bare` cannot do
//     that (its Anthropic auth is strictly ANTHROPIC_API_KEY; OAuth/keychain
//     are never read), so this mode DROPS --bare, UNSETS the API key vars
//     (guaranteeing $0 API spend — a misconfigured call fails loudly instead
//     of billing), and replaces --bare's isolation with explicit flags:
//     `--setting-sources project --strict-mcp-config --mcp-config
//     '{"mcpServers":{}}'`. Note --safe-mode is NOT an option: it disables
//     skills, the very thing under test. There is no --max-budget-usd rail in
//     this mode either — budget is an API-call concept and reports 0 on a
//     subscription — so the timeout is the only rail.
//   api — legacy: `--bare` + ANTHROPIC_API_KEY (ANTHROPIC_API_TOKEN bridged),
//     with --max-budget-usd as the spend rail.
//
// Mode selection: EVAL_AUTH env var; the reconstruction harness's legacy
// RECON_AUTH is accepted as an alias. Default: subscription.

'use strict';

const { spawn, spawnSync } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');

// --------------------------------------------------------------------------
// Auth / isolation
// --------------------------------------------------------------------------

function authMode() {
  return String(process.env.EVAL_AUTH || process.env.RECON_AUTH || 'subscription');
}

// Returns { subscription, env, isolationArgs, error }.
// maxBudgetUsd only applies in api mode (see header).
function resolveAuth(maxBudgetUsd) {
  const subscription = authMode() === 'subscription';
  const env = { ...process.env };
  if (subscription) {
    delete env.ANTHROPIC_API_KEY;
    delete env.ANTHROPIC_API_TOKEN;
    return {
      subscription,
      env,
      isolationArgs: [
        '--setting-sources', 'project',
        '--strict-mcp-config',
        '--mcp-config', '{"mcpServers":{}}',
      ],
      error: null,
    };
  }
  if (!env.ANTHROPIC_API_KEY && env.ANTHROPIC_API_TOKEN) {
    env.ANTHROPIC_API_KEY = env.ANTHROPIC_API_TOKEN;
  }
  if (!env.ANTHROPIC_API_KEY) {
    return {
      subscription,
      env,
      isolationArgs: [],
      error: 'EVAL_AUTH=api but ANTHROPIC_API_KEY (or ANTHROPIC_API_TOKEN) not set',
    };
  }
  return {
    subscription,
    env,
    isolationArgs: ['--bare', '--max-budget-usd', String(maxBudgetUsd)],
    error: null,
  };
}

// --------------------------------------------------------------------------
// Non-interactive mode (agentic + reconstruction candidates; never the judge
// or the tool-less routing candidate)
// --------------------------------------------------------------------------
//
// An unattended run has no one to answer a question, so "assume I accept
// every recommendation" in the task prompt is not enough on its own: the
// tools that wait for a human (or for a later turn) are denied at the CLI,
// and a directive appended to the system prompt says how to decide instead
// and makes every decision auditable in a `## Decisions` section the
// rubric can read. Pattern borrowed from rascheel/snap-packager-skill-test
// (its NONINTERACTIVE_DIRECTIVE + --disallowedTools).

const NONINTERACTIVE_DISALLOWED = ['AskUserQuestion', 'ScheduleWakeup', 'CronCreate'];

const NONINTERACTIVE_DIRECTIVE = [
  'You are running unattended: no human will read or answer anything until the run ends.',
  '- Never ask a question and never wait for a reply. At every step where a loaded skill says to ask, confirm, or wait for approval, decide yourself using that skill\'s own stated criteria and defaults, then continue.',
  '- The user\'s instruction to assume they accept every recommendation is their acknowledgment of any PARTIAL feasibility verdict or design proposal. A verdict or stop condition that ends the run (for example INFEASIBLE, or a blocked report) still ends it.',
  '- Do not end your turn while a build, launch, refresh, or other command you started is still running; wait for it and report its outcome.',
  '- End your final report with a section headed exactly `## Decisions`: one line per decision you took in place of asking, formatted `<decision> — <choice> — <why>`. Write `- none` if you took no such decision.',
].join('\n');

// Returns the argv fragment. --disallowedTools is variadic, so the list is
// passed as ONE comma-joined token and is immediately followed by another
// flag; callers spread this before --allowedTools / the positional prompt.
// `extraDirective` (optional) is appended to the same --append-system-prompt
// value, because the CLI keeps only one such flag: the agentic docs-only arm
// uses it for its docs pointer.
function nonInteractiveArgs(extraDirective = '') {
  const directive = extraDirective && String(extraDirective).trim()
    ? NONINTERACTIVE_DIRECTIVE + '\n\n' + String(extraDirective).trim()
    : NONINTERACTIVE_DIRECTIVE;
  return [
    '--disallowedTools', NONINTERACTIVE_DISALLOWED.join(','),
    '--append-system-prompt', directive,
  ];
}

// In subscription mode a sandbox carries an explicit project settings file so
// `--setting-sources project` resolves to a known-empty config (no hooks, no
// plugins) rather than to nothing at all.
function writeSandboxSettings(dir) {
  const claudeDir = path.join(dir, '.claude');
  fs.mkdirSync(claudeDir, { recursive: true });
  const p = path.join(claudeDir, 'settings.json');
  if (!fs.existsSync(p)) {
    fs.writeFileSync(p, JSON.stringify({ hooks: {}, enabledPlugins: {} }) + '\n');
  }
}

// --------------------------------------------------------------------------
// Process running
// --------------------------------------------------------------------------

// Spawn `claude` with stdout/stderr streamed to files; SIGKILL on timeout.
// Returns { exitCode, timedOut, durationMs }.
async function spawnClaude({ args, cwd, env, timeoutMs, stdoutFile, stderrFile, stdin }) {
  const streamOut = fs.openSync(stdoutFile, 'w');
  const streamErr = fs.openSync(stderrFile, 'w');
  const child = spawn('claude', args, {
    cwd,
    env,
    stdio: [stdin === undefined ? 'ignore' : 'pipe', streamOut, streamErr],
  });
  if (stdin !== undefined) {
    child.stdin.write(String(stdin));
    child.stdin.end();
  }

  const start = Date.now();
  let timedOut = false;
  const timer = setTimeout(() => {
    timedOut = true;
    try { child.kill('SIGKILL'); } catch (_) { /* noop */ }
  }, timeoutMs);

  const exitCode = await new Promise((resolve) => {
    child.on('close', (code) => resolve(code));
    child.on('error', () => resolve(-1));
  });
  clearTimeout(timer);
  try { fs.closeSync(streamOut); } catch (_) { /* noop */ }
  try { fs.closeSync(streamErr); } catch (_) { /* noop */ }

  return { exitCode, timedOut, durationMs: Date.now() - start };
}

function runCmd(cmd, args, cwd, timeoutMs = 60_000) {
  const r = spawnSync(cmd, args, {
    cwd,
    encoding: 'utf8',
    timeout: timeoutMs,
    env: process.env,
  });
  return {
    stdout: r.stdout || '',
    stderr: r.stderr || '',
    status: r.status,
    error: r.error ? String(r.error.message || r.error) : null,
  };
}

// --------------------------------------------------------------------------
// Files
// --------------------------------------------------------------------------

function readSafe(file, maxChars = Infinity) {
  try {
    const buf = fs.readFileSync(file, 'utf8');
    if (buf.length > maxChars) {
      return '...[truncated]...\n' + buf.slice(buf.length - maxChars);
    }
    return buf;
  } catch (_) {
    return '';
  }
}

function copyDir(src, dst) {
  fs.mkdirSync(dst, { recursive: true });
  fs.cpSync(src, dst, { recursive: true });
}

// Dump root files + the .workshop tree (definitions, sdk.yaml, hooks) so
// asserts can check generated artifacts independent of the transcript.
function dumpTree(root, rootFiles, wsRel = '.workshop') {
  const out = [];
  const push = (rel) => {
    const p = path.join(root, rel);
    if (fs.existsSync(p) && fs.statSync(p).isFile()) {
      const mode = fs.statSync(p).mode & 0o111 ? ' (executable)' : '';
      out.push('### ' + rel + mode + '\n```\n' + readSafe(p, 8_000) + '\n```');
    }
  };
  for (const f of rootFiles) push(f);
  const wsDir = path.join(root, wsRel);
  if (fs.existsSync(wsDir)) {
    for (const entry of fs.readdirSync(wsDir).sort()) {
      const rel = path.join(wsRel, entry);
      const p = path.join(root, rel);
      if (fs.statSync(p).isFile() && entry.endsWith('.yaml')) {
        push(rel);
      } else if (fs.statSync(p).isDirectory()) {
        push(path.join(rel, 'sdk.yaml'));
        const hooksDir = path.join(p, 'hooks');
        if (fs.existsSync(hooksDir)) {
          for (const hook of fs.readdirSync(hooksDir).sort()) {
            push(path.join(rel, 'hooks', hook));
          }
        }
      }
    }
  }
  return out.length ? out.join('\n\n') : '(none)';
}

// Dump an explicit list of files and/or directories (recursively, sorted)
// in the same fenced format as dumpTree. Used by suites whose generated
// artifacts are not workshop-shaped (the design-sdk suite captures
// sdkcraft.yaml, VERSION, renovate.json, hooks/, services/, tests/,
// .github/workflows/). Dot-directories other than .github are skipped so a
// sandbox's .claude/skills install never floods the capture.
function dumpPaths(root, relPaths) {
  const out = [];
  const pushFile = (rel) => {
    const p = path.join(root, rel);
    if (fs.existsSync(p) && fs.statSync(p).isFile()) {
      const mode = fs.statSync(p).mode & 0o111 ? ' (executable)' : '';
      out.push('### ' + rel + mode + '\n```\n' + readSafe(p, 8_000) + '\n```');
    }
  };
  const walk = (rel) => {
    const p = path.join(root, rel);
    if (!fs.existsSync(p)) return;
    const st = fs.statSync(p);
    if (st.isFile()) { pushFile(rel); return; }
    if (!st.isDirectory()) return;
    for (const entry of fs.readdirSync(p).sort()) {
      if (entry === '.git' || (entry.startsWith('.') && entry !== '.github')) continue;
      walk(path.join(rel, entry));
    }
  };
  for (const rel of relPaths) walk(rel);
  return out.length ? out.join('\n\n') : '(none)';
}

// --------------------------------------------------------------------------
// Transcript flattening
// --------------------------------------------------------------------------

// Convert a claude --output-format stream-json file (one JSON object per
// line) into a flat human/asserts-readable transcript and a digest of totals.
// The [SYSTEM init] line records apiKeySource/mcp/plugins — in subscription
// mode (no --bare) contamination from user-level config is possible, and this
// is the evidence for whether it happened.
function flattenStream(transcriptPath) {
  const lines = readSafe(transcriptPath).split('\n').filter(Boolean);
  const out = [];
  const digest = {
    // prompt = uncached input only; cached = cache reads; cache_write =
    // cache creation. total is their sum plus completion (the CLI's result
    // event carries no total_tokens, so reading one left total at 0).
    tokens: { total: 0, prompt: 0, completion: 0, cached: 0, cache_write: 0 },
    cost: 0,
    bash_commands: [],
    tools_used: [],
    is_error: null,
    final_text: '',
    num_turns: 0,
    // Which skills the agent loaded and which files it read: the evidence
    // for the realistic-loading routing lane (and free context for agentic
    // runs).
    skills_invoked: [],
    files_read: [],
  };
  for (const line of lines) {
    let evt;
    try { evt = JSON.parse(line); } catch (_) { continue; }
    if (evt.type === 'system' && evt.subtype === 'init') {
      out.push(
        '[SYSTEM init] cwd=' + (evt.cwd || '?') +
        ' model=' + (evt.model || '?') +
        ' apiKeySource=' + (evt.apiKeySource || '?') +
        ' mcp=' + JSON.stringify(evt.mcp_servers || []) +
        ' plugins=' + JSON.stringify(evt.plugins || evt.enabledPlugins || []) +
        ' agents=' + JSON.stringify(evt.agents || [])
      );
      digest.init = {
        apiKeySource: evt.apiKeySource || null,
        mcp_servers: evt.mcp_servers || [],
        plugins: evt.plugins || evt.enabledPlugins || [],
        slash_commands: Array.isArray(evt.slash_commands) ? evt.slash_commands.length : null,
        skills: Array.isArray(evt.skills) ? evt.skills : null,
      };
    } else if (evt.type === 'assistant') {
      digest.num_turns++;
      const content = (evt.message && evt.message.content) || [];
      for (const block of content) {
        if (block.type === 'text') {
          out.push('[ASSISTANT TEXT]\n' + block.text);
        } else if (block.type === 'tool_use') {
          digest.tools_used.push(block.name);
          const input = block.input || {};
          if (block.name === 'Skill') {
            const skill = input.skill || input.name || input.command;
            if (skill) digest.skills_invoked.push(String(skill));
          } else if (block.name === 'Read' && input.file_path) {
            digest.files_read.push(String(input.file_path));
          }
          if (block.name === 'Bash') {
            const cmd = (block.input && block.input.command) || '';
            digest.bash_commands.push(cmd);
            out.push('[BASH] ' + cmd);
          } else {
            out.push('[TOOL_USE ' + block.name + '] ' + JSON.stringify(block.input || {}));
          }
        } else if (block.type === 'thinking') {
          out.push('[THINKING] ' + (block.thinking || '').slice(0, 600));
        }
      }
    } else if (evt.type === 'user') {
      const content = (evt.message && evt.message.content) || [];
      for (const block of content) {
        if (block.type === 'tool_result') {
          const txt = typeof block.content === 'string'
            ? block.content
            : Array.isArray(block.content)
              ? block.content.map(b => (b && b.text) || '').join('\n')
              : JSON.stringify(block.content);
          out.push('[TOOL_RESULT] ' + (txt || '').slice(0, 4000));
        } else if (block.type === 'text') {
          out.push('[USER TEXT] ' + block.text);
        }
      }
    } else if (evt.type === 'result') {
      digest.is_error = !!evt.is_error;
      digest.final_text = evt.result || '';
      digest.cost = evt.total_cost_usd || 0;
      const usage = evt.usage || {};
      digest.tokens.prompt = usage.input_tokens || 0;
      digest.tokens.completion = usage.output_tokens || 0;
      digest.tokens.cached = usage.cache_read_input_tokens || 0;
      digest.tokens.cache_write = usage.cache_creation_input_tokens || 0;
      digest.tokens.total = usage.total_tokens ||
        (digest.tokens.prompt + digest.tokens.completion +
         digest.tokens.cached + digest.tokens.cache_write);
      out.push('[RESULT is_error=' + digest.is_error + ' cost=$' + digest.cost.toFixed(4) + ']');
      if (digest.final_text) out.push('[FINAL TEXT]\n' + digest.final_text);
    }
  }
  return { transcriptText: out.join('\n\n'), digest };
}

// --------------------------------------------------------------------------
// Promptfoo var parsing
// --------------------------------------------------------------------------

// Parse a promptfoo var that might be a real list, a JSON-encoded list
// string, or a comma-separated string. Strips empties. (promptfoo treats
// list-valued vars as a parameter sweep, so tasks pass lists as strings.)
function parseListVar(raw, fallback) {
  if (Array.isArray(raw)) {
    const list = raw.map(s => String(s).trim()).filter(Boolean);
    return list.length ? list : fallback;
  }
  if (typeof raw === 'string') {
    const trimmed = raw.trim();
    if (trimmed.startsWith('[')) {
      try {
        const parsed = JSON.parse(trimmed);
        if (Array.isArray(parsed)) {
          const list = parsed.map(s => String(s).trim()).filter(Boolean);
          if (list.length) return list;
        }
      } catch (_) { /* fall through to comma split */ }
    }
    if (trimmed.includes(',')) {
      const list = trimmed.split(',').map(s => s.trim()).filter(Boolean);
      if (list.length) return list;
    }
    if (trimmed) return [trimmed];
  }
  return fallback;
}

// --------------------------------------------------------------------------
// Workshop state capture / teardown
// --------------------------------------------------------------------------

function captureWorkshopState(cwd, names) {
  const state = {
    workshop_list_global: runCmd('workshop', ['list', '--global'], cwd, 30_000),
    workshop_changes: runCmd('workshop', ['changes'], cwd, 30_000),
    per_workshop: {},
    lxc_orphans: null,
  };
  for (const name of names) {
    state.per_workshop[name] = {
      info: runCmd('workshop', ['info', name], cwd, 30_000),
    };
  }
  state.lxc_orphans = runCmd(
    'lxc',
    ['list', '--all-projects', '--format', 'csv', '-c', 'np'],
    cwd,
    30_000,
  );
  return state;
}

// --------------------------------------------------------------------------
// Try-area guard
// --------------------------------------------------------------------------
//
// `sdkcraft try` writes ~/.local/share/workshop/try/<sdk>/, keyed by SDK
// NAME — so an eval that builds "uv" silently replaces the maintainer's own
// try build of uv. snapshotTryArea() hard-links the whole area into a
// sibling backup dir (cheap, and always the same filesystem; `sdkcraft try`
// replaces files rather than rewriting them, verified 2026-11-17, so the
// links keep the old bytes) and restoreTryArea() puts every entry the run
// created, changed or removed back the way it was.
//
// Only for serial runs (design-sdk full tier forces concurrency 1): a
// restore during a concurrent run would revert another case's live build.

const TRY_AREA = path.join(os.homedir(), '.local', 'share', 'workshop', 'try');

function entrySignature(dir) {
  try {
    return fs.readdirSync(dir).sort()
      .map(f => { const st = fs.statSync(path.join(dir, f)); return `${f}:${st.ino}:${st.size}`; })
      .join('|');
  } catch (_) { return null; }
}

function snapshotTryArea(backupDir = path.join(path.dirname(TRY_AREA), `.try-eval-backup-${process.pid}-${Date.now()}`)) {
  const snap = { backupDir, entries: {}, error: null };
  if (!fs.existsSync(TRY_AREA)) return snap;
  fs.mkdirSync(backupDir, { recursive: true });
  for (const name of fs.readdirSync(TRY_AREA)) {
    const src = path.join(TRY_AREA, name);
    const r = spawnSync('cp', ['-al', src, path.join(backupDir, name)], { encoding: 'utf8' });
    if (r.status !== 0) {
      snap.error = `cannot hard-link ${src} into ${backupDir}: ${(r.stderr || '').trim()}`;
      return snap;
    }
    snap.entries[name] = entrySignature(src);
  }
  return snap;
}

// Returns a short report string (null when nothing needed restoring).
function restoreTryArea(snap) {
  if (!snap || snap.error) return snap && snap.error ? `try-area NOT restored: ${snap.error}` : null;
  const actions = [];
  const now = fs.existsSync(TRY_AREA) ? fs.readdirSync(TRY_AREA) : [];
  for (const name of now) {
    if (!(name in snap.entries)) {
      fs.rmSync(path.join(TRY_AREA, name), { recursive: true, force: true });
      actions.push(`removed new ${name}`);
    } else if (entrySignature(path.join(TRY_AREA, name)) !== snap.entries[name]) {
      fs.rmSync(path.join(TRY_AREA, name), { recursive: true, force: true });
      fs.renameSync(path.join(snap.backupDir, name), path.join(TRY_AREA, name));
      actions.push(`restored ${name}`);
    }
  }
  for (const name of Object.keys(snap.entries)) {
    if (!now.includes(name)) {
      fs.renameSync(path.join(snap.backupDir, name), path.join(TRY_AREA, name));
      actions.push(`restored removed ${name}`);
    }
  }
  fs.rmSync(snap.backupDir, { recursive: true, force: true });
  return actions.length ? actions.join(', ') : null;
}

// 1. Ask workshop to remove; 2. LXD-level prefix cleanup as a safety net for
//    containers a half-failed launch leaves behind.
function teardownWorkshops(cwd, names) {
  const errors = [];
  for (const name of names) {
    const r = runCmd('workshop', ['remove', name], cwd, 120_000);
    if (r.status !== 0) {
      errors.push(`workshop remove ${name} (rc=${r.status}): ${r.stderr || r.error || ''}`.trim());
    }
  }
  try {
    const uid = os.userInfo().uid;
    const project = `workshop.${uid}`;
    const list = runCmd('lxc', ['list', '--project', project, '--format', 'csv', '-c', 'n'], cwd, 30_000);
    if (list.status === 0) {
      const containers = (list.stdout || '').split('\n').map(s => s.trim()).filter(Boolean);
      for (const container of containers) {
        if (!names.some(name => container === name || container.startsWith(name + '-'))) continue;
        const del = runCmd('lxc', ['delete', '--force', '--project', project, container], cwd, 60_000);
        if (del.status !== 0) {
          errors.push(`lxc delete --force ${container} in ${project} (rc=${del.status}): ${del.stderr || del.error || ''}`.trim());
        }
      }
    }
  } catch (e) {
    errors.push(`lxc cleanup probe failed: ${String(e && e.message || e)}`);
  }
  return errors.length ? errors.join(' | ') : null;
}

module.exports = {
  authMode,
  resolveAuth,
  nonInteractiveArgs,
  NONINTERACTIVE_DIRECTIVE,
  writeSandboxSettings,
  spawnClaude,
  runCmd,
  readSafe,
  copyDir,
  dumpTree,
  dumpPaths,
  flattenStream,
  parseListVar,
  captureWorkshopState,
  teardownWorkshops,
  snapshotTryArea,
  restoreTryArea,
  TRY_AREA,
};

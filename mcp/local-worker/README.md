# local-worker: an MCP server that hands work to a local model

A cloud model plans and checks the work, and a local model writes and runs the code. `local_worker_mcp.py` is a standard
MCP server (stdio, JSON-RPC 2.0, Python 3.9+ standard library only, no install step), so any MCP client can use it as the
orchestrator: Claude Code, Gemini CLI / Antigravity, OpenCode, Cursor, Pi. The worker is a coding agent ([Pi](https://pi.dev)
by default) that runs on an OpenAI-compatible local server (here Strata + MTP serving Qwen4-35B-A3B on an RTX 4070 Ti SUPER).

## Tools

| Tool | What it does |
|---|---|
| `local_agent(task, cwd, timeout_s?)` | Runs the local coding agent headless in folder `cwd` on `task` (plain words). The agent has its own read, write, edit and shell tools. Returns its final message, the files it added, changed or removed, its turns, tools and output tokens. Calls take seconds to many minutes. |
| `local_ask(prompt, system?, max_tokens?)` | One chat completion from the local model, without file or tool access: drafts, explanations, reviews of pasted text. |
| `local_status()` | Is the local server up, which models it serves, and which agent command `local_agent` uses. |

The worker sees only `cwd` and the task text, not the orchestrator's conversation, so the orchestrator has to write
complete, self-contained instructions (the tool description tells it so).

## Environment variables (all optional)

| Variable | Default | Meaning |
|---|---|---|
| `LOCAL_WORKER_BASE_URL` | `http://127.0.0.1:8080/v1` | OpenAI-compatible endpoint (for `local_ask` and `local_status`) |
| `LOCAL_WORKER_MODEL` | first model `/models` lists | model id for `local_ask` |
| `LOCAL_WORKER_API_KEY` | `local` | bearer token for that endpoint |
| `LOCAL_WORKER_AGENT_CMD` | Pi, see below | the agent command as a JSON list; `{task}` is replaced by the task |
| `LOCAL_WORKER_PI` | `pi` on PATH, else `%USERPROFILE%\.pi\agent\bin\pi.cmd` | path to Pi |
| `LOCAL_WORKER_PI_MODEL` | Pi's default | Pi model, e.g. `inferencelab-128k/qwen4-35b-a3b` |
| `LOCAL_WORKER_THINKING` | `medium` | Pi thinking level |
| `LOCAL_WORKER_TIMEOUT` | `1800` | seconds per `local_agent` call (the most a call's `timeout_s` can ask for) |
| `LOCAL_WORKER_ROOTS` | any existing folder | folders `local_agent` may work in, separated by `;` (Windows) or `:` |
| `LOCAL_WORKER_LOG_DIR` | off | write each call's agent output (`agent-NN.jsonl`) and a `calls.jsonl` line here |

The default agent is `pi --print --no-session --no-mcp --no-extensions --no-skills --no-prompt-templates
--no-context-files --mode json [--model M] --thinking T <task>`. On Windows, Pi's `pi.cmd` is a shim; the server starts
the `pi-launcher.js` it wraps with Pi's own Node directly, because passing the task through `cmd.exe` cuts it at the first
newline and treats `| & < >` as shell syntax (found in the benchmark trial, see below).

The local server has to be running already; the MCP server does not start it.

## Client configuration

Paths below are this machine's; use your own. Every client needs a tool-call timeout longer than the worker's
(`LOCAL_WORKER_TIMEOUT`, 30 min by default), since one `local_agent` call can run for many minutes.

**Claude Code** (`.mcp.json` in the project, or `claude mcp add`):

```json
{
  "mcpServers": {
    "local-worker": {
      "command": "python",
      "args": ["-I", "F:\\InferenceLab\\mcp\\local-worker\\local_worker_mcp.py"],
      "env": {
        "LOCAL_WORKER_PI_MODEL": "inferencelab-128k/qwen4-35b-a3b",
        "LOCAL_WORKER_ROOTS": "F:\\Projects"
      }
    }
  }
}
```

```powershell
claude mcp add local-worker -e LOCAL_WORKER_PI_MODEL=inferencelab-128k/qwen4-35b-a3b -- python -I F:\InferenceLab\mcp\local-worker\local_worker_mcp.py
```

Set `MCP_TOOL_TIMEOUT=1920000` (ms) in the environment Claude Code starts in. To make Claude delegate rather than
write itself, restrict its own tools, e.g. `--tools Read,Glob,Grep` plus the three `mcp__local-worker__*` tools in
`--allowedTools` (what the benchmark did), or say so in the prompt / CLAUDE.md.

**Gemini CLI** (`~/.gemini/settings.json` or `.gemini/settings.json`) and **Antigravity** (its `mcp_config.json`,
same `mcpServers` shape; `timeout` is in milliseconds):

```json
{
  "mcpServers": {
    "local-worker": {
      "command": "python",
      "args": ["-I", "F:\\InferenceLab\\mcp\\local-worker\\local_worker_mcp.py"],
      "env": { "LOCAL_WORKER_PI_MODEL": "inferencelab-128k/qwen4-35b-a3b" },
      "timeout": 1920000
    }
  }
}
```

**OpenCode** (`opencode.json`):

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "local-worker": {
      "type": "local",
      "command": ["python", "-I", "F:\\InferenceLab\\mcp\\local-worker\\local_worker_mcp.py"],
      "environment": { "LOCAL_WORKER_PI_MODEL": "inferencelab-128k/qwen4-35b-a3b" },
      "enabled": true
    }
  }
}
```

**Cursor** (`~/.cursor/mcp.json` or `.cursor/mcp.json`):

```json
{
  "mcpServers": {
    "local-worker": {
      "command": "python",
      "args": ["-I", "F:\\InferenceLab\\mcp\\local-worker\\local_worker_mcp.py"],
      "env": { "LOCAL_WORKER_PI_MODEL": "inferencelab-128k/qwen4-35b-a3b" }
    }
  }
}
```

**Pi** as the orchestrator, e.g. on a cloud model (`~/.pi/agent/mcp.json` or `.pi/mcp.json`; `timeout` in seconds,
default 60, so raise it):

```json
{
  "mcpServers": {
    "local-worker": {
      "command": "python",
      "args": ["-I", "F:\\InferenceLab\\mcp\\local-worker\\local_worker_mcp.py"],
      "env": { "LOCAL_WORKER_PI_MODEL": "inferencelab-128k/qwen4-35b-a3b" },
      "timeout": 1920
    }
  }
}
```

or `pi mcp add local-worker --env LOCAL_WORKER_PI_MODEL=inferencelab-128k/qwen4-35b-a3b -- python -I F:\InferenceLab\mcp\local-worker\local_worker_mcp.py`.
The worker Pi is started with `--no-mcp`, so it cannot call itself.

## Checking it

`python -I smoke_test.py <scratch folder>` talks to the server as an MCP client would (initialize, list tools, status,
one question, one small agent job). The local model server must be running.

## How it was benchmarked

With the 50-task Pi benchmark in `benchmarks\qwen4-pi-2026-12-05` (16 LiveCodeBench coding tasks, 22 embedded-C runs,
12 Python-repo runs; full write-up at the end of its `NOTES.md`). `run_pi.py` engines `orch-*` start Strata + MTP and run
Claude Code headless per task as the orchestrator, with Opus 5.5, `--tools Read,Glob,Grep` and this server as its only
way to write or run anything (`LOCAL_WORKER_ROOTS` = the task folder, `LOCAL_WORKER_LOG_DIR` = the run folder). Three
roles for the senior were compared with Pi on the same local model working alone:

| | Pi alone (5 / 7 Dec) | A: Opus dictates the solution | B: spec and review only | C: hints when stuck |
|---|---|---|---|---|
| Passed (grader false negatives counted) | 44 / 43 | 49 | 49 | 49 |
| Passed, as graded | 44 / 43 | 47 | 45 | 44 |
| Total time | 0.69 / 0.98 h | 0.86 h | 4.16 h | 2.32 h |
| Local output tokens | 420K / 466K | 262K | 1,253K | 762K |
| Opus output tokens / `cost_usd` | | 123K / $6.53 | 131K / $8.07 | 99K / $6.18 |

A planner/reviewer lifts the local model from 43–44 to about 49 of 50. The senior dictating the solution (A) is about as
fast as the local model alone; making the local model solve everything (B) costs 4.8x the time and more cloud usage,
because every review round re-reads the whole conversation. Hinting only when stuck (C) used the least cloud.

Against Opus alone (Claude Code with its own tools, no local worker) on the 11 hardest tasks, the pairs used 78–98% of
Opus-alone's usage at about the same quality (10 vs 9 of 11): handing the code over halves what Opus writes, but most
of the usage is Opus reading. The saving is large only when there is a lot of code to write (on one task Opus alone
wrote 24.6K tokens and C cut its usage to 41%), so expect much less than the "4x" reported for whole-app builds.


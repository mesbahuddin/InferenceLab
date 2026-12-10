# local-worker: an MCP server that hands work to a local model

A cloud model plans and checks the work, and a local model writes and runs the code. `local_worker_mcp.py` is a standard
MCP server (stdio, JSON-RPC 2.0, Python 3.9+ standard library only, no install step), so any MCP client can use it as the
orchestrator: Claude Code, Gemini CLI / Antigravity, OpenCode, Cursor, Pi. The worker is a coding agent ([Pi](https://pi.dev)
by default) that runs on an OpenAI-compatible local server (here Strata + MTP serving Qwen4-35B-A3B on an RTX 4070 Ti SUPER).

Version 0.2.0. Nothing in it is tied to one orchestrator, one model or one worker agent:

- **Any orchestrator**: plain MCP over stdio (protocol 2025-06-18, 2025-03-26 or 2024-11-05, whichever the client asks
  for), tools with strict JSON schemas, plus two MCP prompts and empty resource lists for clients that ask for them.
- **Any local model**: anything with an OpenAI-compatible API (llama.cpp `llama-server`, Ollama, LM Studio, vLLM,
  Strata, or a hosted API) via `LOCAL_WORKER_BASE_URL`.
- **Any worker agent**: Pi by default, or any command-line agent via `LOCAL_WORKER_AGENT_CMD`, which gets the task as
  an argument, as a file or on stdin.

## Tools and prompts

| Tool | What it does |
|---|---|
| `local_agent(task, cwd, timeout_s?)` | Runs the local coding agent headless in folder `cwd` on `task` (plain words). The agent has its own read, write, edit and shell tools. Returns its final message, the files it added, changed or removed, and (for Pi) its turns, tools and output tokens. `isError` is set when the agent failed, timed out or was cancelled. Calls take seconds to many minutes. |
| `local_ask(prompt, system?, max_tokens?)` | One chat completion from the local model, without file or tool access: drafts, explanations, reviews of pasted text. |
| `local_status()` | Is the local server up, which models it serves, the agent command, how many calls are running, which folders are allowed. |

| Prompt (arguments `task`, `cwd`) | Role it gives the orchestrator |
|---|---|
| `delegate-dictate` | Senior works out the solution and hands over the algorithm or fix; the local model implements and tests. Fastest and most reliable in the benchmark below. |
| `delegate-hint` | Senior specifies and reviews; gives the approach only once the local model gets it wrong. Least cloud usage, slower. |

Clients that show MCP prompts offer them as commands (in Claude Code: `/mcp__local-worker__delegate-dictate`). The
worker sees only `cwd` and the task text, not the orchestrator's conversation, so the orchestrator has to write
complete, self-contained instructions (the tool description says so, and says it works best when given the approach).

## Safety and robustness

- **Folders**: `local_agent` only works in an existing folder. With `LOCAL_WORKER_ROOTS` set, only inside those; without
  it, anywhere except a drive root, your home folder itself and the system folders. Set it.
- **One job per folder, one GPU**: a second call in the same folder (or a parent or child of it) is refused while one
  runs; calls in other folders wait for a free slot (`LOCAL_WORKER_MAX_PARALLEL`, default 1) instead of loading the GPU
  twice.
- **Time limits**: each call stops at `LOCAL_WORKER_TIMEOUT` (or a lower `timeout_s`); the agent's whole process tree is
  killed. A cancel from the client (`notifications/cancelled`) kills it too, and so does the client going away.
- **Progress**: while an agent runs (or waits for a slot) the server sends `notifications/progress` every 15 s to clients
  that asked for them, which keeps timeouts that reset on progress (Pi, Gemini CLI) from firing.
- **Task text is passed intact**: as one argument (no shell), as a UTF-8 file (`{task_file}`) or on stdin. Windows
  `.cmd`/`.bat` agents can only be started through `cmd.exe`, which would cut the task at the first newline and run
  `| & < >` as shell syntax; for Pi the server starts Pi's Node launcher directly, and for any other `.cmd` agent it uses
  `cmd /d /s /c "..."` with the task on one line and `"` and `%` replaced. Prefer `{task_file}` for such agents.
- **Output**: the agent's final message is clipped to `LOCAL_WORKER_MAX_OUTPUT` characters (start and end kept) so a
  chatty worker cannot flood the orchestrator's context.
- **The server itself**: a malformed message gets a JSON-RPC error and the server carries on; batches are accepted;
  nothing but JSON-RPC is written to stdout.

`python -I selftest.py` checks all of the above in about a minute with a fake agent (no model, no GPU): 34 checks.

## Environment variables (all optional)

| Variable | Default | Meaning |
|---|---|---|
| `LOCAL_WORKER_BASE_URL` | `http://127.0.0.1:8080/v1` | OpenAI-compatible endpoint (for `local_ask` and `local_status`) |
| `LOCAL_WORKER_MODEL` | first model `/models` lists | model id for `local_ask`, and `{model}` in the agent command |
| `LOCAL_WORKER_API_KEY` | `local` | bearer token for that endpoint |
| `LOCAL_WORKER_AGENT_CMD` | Pi, see below | the agent command as a JSON list of arguments, with placeholders `{task}`, `{task_file}`, `{cwd}`, `{model}` |
| `LOCAL_WORKER_AGENT_STDIN` | off | `1`: also send the task on the agent's stdin (UTF-8) |
| `LOCAL_WORKER_PI` | `pi` on PATH, else `%USERPROFILE%\.pi\agent\bin\pi.cmd` | path to Pi |
| `LOCAL_WORKER_PI_MODEL` | Pi's default | Pi model, e.g. `inferencelab-128k/qwen4-35b-a3b` |
| `LOCAL_WORKER_THINKING` | `medium` | Pi thinking level |
| `LOCAL_WORKER_TIMEOUT` | `1800` | seconds per `local_agent` call (a call's `timeout_s` can only lower it) |
| `LOCAL_WORKER_MAX_PARALLEL` | `1` | `local_agent` calls running at once; more wait their turn |
| `LOCAL_WORKER_MAX_OUTPUT` | `20000` | characters of the agent's final message returned |
| `LOCAL_WORKER_ROOTS` | see Safety | folders `local_agent` may work in, separated by `;` (Windows) or `:` |
| `LOCAL_WORKER_PROGRESS_S` | `15` | seconds between progress notifications |
| `LOCAL_WORKER_LOG_DIR` | off | write each call's agent output (`agent-NN.jsonl`) and a `calls.jsonl` line here |

## Models and agents

The model server has to be running already; the MCP server does not start it. Typical `LOCAL_WORKER_BASE_URL`s:
llama.cpp `http://127.0.0.1:8080/v1`, Ollama `http://127.0.0.1:11434/v1`, LM Studio `http://127.0.0.1:1234/v1`,
vLLM `http://127.0.0.1:8000/v1`. A hosted OpenAI-compatible API works too (set `LOCAL_WORKER_API_KEY`).

The default agent is Pi: `pi --print --no-session --no-mcp --no-extensions --no-skills --no-prompt-templates
--no-context-files --mode json [--model M] --thinking T -- <task>`. Pi finds the model through its own
`~/.pi/agent/models.json` (a provider entry with the same base URL), and `LOCAL_WORKER_PI_MODEL` picks it. Pi is the
only agent that was benchmarked.

Any other headless agent works through `LOCAL_WORKER_AGENT_CMD`. Check each agent's own flags; these are starting points,
not tested here:

```json
["opencode", "run", "--model", "local/{model}", "{task}"]
["aider", "--yes-always", "--model", "openai/{model}", "--message-file", "{task_file}"]
["python", "-I", "my_agent.py", "--cwd", "{cwd}", "--prompt-file", "{task_file}"]
```

The agent runs with `cwd` as its working folder and should exit when done; its stdout (and stderr) is returned, or Pi's
final message when the output is Pi's JSON event stream.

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

- `python -I selftest.py`: offline, no model needed; 34 checks of the protocol, task passing, limits, queueing,
  progress, cancelling, folder checks and clean-up, with a fake agent. Run it after changing the server.
- `python -I smoke_test.py <scratch folder>`: live, with the real agent and model (the model server must be running):
  initialize, list tools, status, one question, one small agent job.

The benchmark below used version 0.1.0 (Pi only, no queueing or progress); 0.2.0 keeps its behaviour for Pi (same
command line, plus `--` before the task so a task starting with `-` is not read as an option).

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


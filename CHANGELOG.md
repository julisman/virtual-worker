# Changelog

All notable changes to Virtual Worker are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- Models: prompt-cache warm-up. After a llama.cpp model is activated and passes its
  probe, the most recently used agent's fixed prompt start (its tool definitions and
  system prompt, built exactly like a new session's first turn) is prefilled into the
  server's cache, so the first message of a new session only processes what's new.
  With a 10.4K-token agent on Inkling 2 Mini: 516 tokens processed instead of 10,441,
  first text after 40 s instead of 95 s. The Models header shows "warming cache…";
  evals skip it. `VW_WARMUP_AGENTS` sets how many agents to warm (default 1, 0 = off).
- Models: LoRA adapters for GGUF models. On Device tags each GGUF as a model, a LoRA
  adapter or a vision projector (from its `general.type`), and only models get
  **Activate**. A base model offers an adapter menu listing the adapters built for its
  architecture; the chosen one is served with llama-server's `--lora`.
  `POST /api/runtime/start` takes `adapter` for GGUF models too, rejects (400) an adapter or
  projector as the base and an adapter for a different architecture, and
  `GET /api/runtime/status` reports the active `adapter`.
- Models: a per-model thinking level (off / low / medium / high) for GGUF models whose
  chat template has a thinking knob. It is mapped onto the template's own setting
  (`enable_thinking` for Qwen, `reasoning_effort` for Inkling and gpt-oss) and passed
  as llama-server's `--chat-template-kwargs`, so it holds for every client of the
  model. `POST /api/runtime/start` takes `thinking`; it is remembered across restarts.
- Debug: a context-window meter. Every run records its peak prompt size (the largest
  single model call, not the sum across calls), the model's context window, and the
  prompt size of each call. Runs and sessions show `ctx <used> / <window> · <pct>%`,
  and an expanded run charts the context growing call by call.
- Schedules: context control. A schedule can always start a new session
  (`sessionMode: "fresh"`) or share one session across runs (`"shared"`, the default).
  **Reset context** (`POST /api/agents/{id}/schedules/{sid}/reset-context`) moves the
  next run to a clean session and releases the old session's unlocked tools, pinned
  clock and reasoning sidecars. Agents get `schedule_reset_context` and
  `schedule_set_session_mode`, and `schedule_create` takes `fresh_session`.

- Deliveries page: pagination (25 / 50 / 100 rows per page, page numbers) with the
  search done on the server, so the whole log is reachable instead of the newest 500.
  `GET /api/deliveries` takes `offset` and `q` and returns `total` and `byStatus`; the
  sent / failed counts now cover every matching row.
- README: a 60-second explainer video with voice-over (`docs/media/explainer.mp4`).

### Changed

- Engines: on macOS, updating llama.cpp installs the newest upstream build
  (`b<N>`, pre-release builds included) into the app's engine folder, in dev and
  service mode as well as the packaged app. The versioned "latest" release and
  Homebrew lag new model architectures by weeks (Inkling 2 Mini needs a build from
  20 Nov 2026 on). The installed version is reported as the build number.

### Fixed

- Chat: with your own multi-model upstream (`VW_UPSTREAM_URL` pointing at, say, a
  llama.cpp router), Chat now requests `VW_DEFAULT_MODEL` when it is set. It used to
  request the first model the upstream listed, so the router loaded that one instead.
- Tests: the suite ran against the developer's real data dir and model port. Runtime
  tests wrote into the real `llama-server.log`, deleted `llama-server.json`, and a
  forced start killed the live model server on port 8080 mid-answer.
  `tests/conftest.py` now points `VW_HOME` at a temp dir and `LLAMA_PORT` at an unused
  port before anything imports `config`.
- Chat channels: `/clear` and `/compact` now work on Telegram, WhatsApp, Discord and Slack.
  Before this fix they reached the model as plain text. `/clear` is an alias of `/reset` and `/new`;
  `/compact` folds the older turns of the conversation into one recap and keeps the last
  four messages. Commands are matched on their first word, so `/reset now` and Telegram's
  `/clear@YourBot` both work, and the Telegram bot registers its commands for the "/" menu.

- Models: a model server that crashed while loading was reported as still loading
  for up to five minutes, because the exited process was never reaped. It now fails
  at once with the server's error, and an `unknown model architecture` error says to
  update llama.cpp.
- Evals and onboarding no longer offer LoRA adapter or projector GGUFs as chat
  models (`textGenerative` is now set for GGUF files too).
- Engines: installing a llama.cpp release dropped the tarball's library symlinks
  (`libllama.1.dylib → libllama.1.0.0.dylib`), which are the names llama-server links
  against, so the installed server couldn't start. They are now recreated as
  same-folder links (links that point elsewhere are skipped), and files are replaced
  rather than overwritten in place, so a running server isn't disturbed.
- Agent loop: the empty-reply nudge reused the `_mode` variable, which switched off
  window-mode context metering for the rest of that run.

- Browser control: with Settings → Browser → "Never steal focus" and Virtual Worker
  attached to your own Chrome, a new agent tab opens in the background instead of
  becoming the active tab (Chrome's `Target.createTarget` with `background: true`;
  falls back to a normal tab if Chrome refuses).
- Telegram: replies render Markdown (bold, italic, headings, bullets, links, code)
  instead of showing raw `**` markers. Converted to Telegram HTML; if Telegram rejects
  the markup the reply is resent as plain text.
- WhatsApp (linked and Cloud): Markdown `**bold**`, `__bold__`, `~~strike~~`, headings
  and `[text](url)` links are converted to WhatsApp markup; native `*bold*` / `_italic_`
  is left as written.
- Anthropic gateway: stop sending `temperature`/`top_p` to Claude 5.5 models
  (Opus, Sonnet, Haiku 5.x), which reject them with "`temperature` is deprecated
  for this model".

### Added

- **Train** page (Model → Train): local LoRA fine-tuning with MLX on Apple Silicon.
  Build a dataset from the replies rated up or corrected in Chat, or upload JSONL; pick a
  downloaded or Hugging Face base model; watch train and validation loss live; the adapter
  is fused into `local/<name>` on the Models page and served in one click. Vision-language
  bases train their text side. One job at a time, memory-capped, admin-only in team mode.
  API under `/api/finetune`.
- `./vw restart` and `./vw start` rebuild the web UI when the frontend source is newer
  than the last build (e.g. after `git pull`), so the service never serves a stale UI.
  `restart` builds before stopping the old service; a failed rebuild keeps the previous
  build. `--no-build` skips it.
- `browser_tab_close` browser tool: an agent can close its current tab, a tab by index,
  or all its other tabs, so tabs no longer pile up. In attach mode it only closes tabs the
  agent opened (or popups they spawned), never the user's; the last tab is blanked rather
  than closing the browser. Added to the browser tool chip and the Social Lead-Gen template;
  the social skills now close their tabs at the end of a run.
- Social lead-gen skill pack (`skills/social/`, eight skills) and a Social Lead-Gen
  worker template: prospecting, budgeted public replies, DM and comment triage with
  WhatsApp hand-off, health checks, insight research and watchlists, driven by the
  brand's logged-in browser; guardrails live in a bundled script and a human-only
  control panel.
- Evaluation suites: benchmark on-device models on reusable cases scored by exact
  match, keywords, tool calls or an LLM judge; leaderboard with quality, tool
  reliability, speed and memory; per-case drill-down; import/export; suites built from
  chat feedback; promote the winner.
- Coding harness: see your Claude Code and Codex sessions and send them prompts from any
  chat channel (`/code …`, `/codex …`), through a worker's `code_*` tools, or the API;
  results flow back into the chat, with progress posts while a run works, and replying
  to a job message continues that session. Opt-in per worker; new sessions confined to
  allowed roots.
- Chrome companion extension that groups agent tabs when attached to your own browser.

## [0.1.1] - 2026-11-07

### Fixed

- The ten `skills/data` packs (CSV cleaner, JSON wrangler, log analyzer, invoice
  processor and friends) were missing from the 0.1.0 archive: an unanchored
  `data/` rule in `.gitignore` hid them. The rule now matches only the
  repository's own data directory.
- The packaged-engine update test assumed macOS; it now passes on Linux CI.

## [0.1.0] - 2026-11-07

First public release. Virtual Worker is a local-first platform for running
autonomous AI workers on your own machine: agents with a persona, tools, skills,
memory, a task board, schedules and guardrails, served by a local model by
default and reachable from the chat apps you already use.

### Highlights

- **Runs on your machine.** A managed local model server (llama.cpp, or MLX on
  Apple Silicon) with a model hub that shows what fits your hardware, resumable
  downloads and one-click activation. Any OpenAI-compatible server works as an
  upstream. Nothing leaves the machine unless you connect something.
- **Workers, not chatbots.** Each worker has a persona, a working folder it
  cannot leave, tools, skills, memory that learns from feedback, a task board
  with a definition of done, schedules, triggers and guardrails with a kill
  switch. An opt-in duty worker picks up board tasks on its own and verifies
  its work before closing them.
- **Chat where people already are.** WhatsApp (linked device with QR or pairing
  code, or the official Cloud API), Telegram, Discord and Slack, through one
  channel plugin interface. Every channel dials out, so no public host is
  needed. Pairing approval, allow-lists, group mention policies, per-chat
  routing, media in and out, and a full delivery audit.
- **Guided first run.** A setup wizard picks a model for your hardware, deploys
  a starter worker from a template and optionally connects a chat app.
- **Everything audited.** Every outbound send has a row in Deliveries. Every
  model call is captured in the trace viewer. Analytics shows cost, usage and
  per-worker scorecards.

### Added

#### Model runtime and providers
- Managed llama.cpp and MLX engines with version checks and updates.
- Model hub with fit estimates, chunked resumable downloads and gated-repo
  support through `HF_TOKEN`.
- Per-worker external providers (bring your own key) for DeepSeek, OpenAI,
  Anthropic, OpenCode Go and any OpenAI-compatible gateway, normalized to one streaming
  shape with retries, prompt caching, reasoning effort and discovered context
  windows. Credentials are stored once and never returned.
- ChatGPT subscription sign-in through the open-source Codex CLI's public OAuth
  flow, and a pasted `claude setup-token` for Claude. Both opt-in per worker
  and subject to the vendor's terms.
- An OpenAI-compatible gateway with Anthropic Messages, OpenAI Responses and
  Gemini translators, so coding agents can use the local model. Minted
  `sk-vw-…` tokens, hashed at rest.

#### Workers and harness
- Worker CRUD with persona, model source, tools, skills, MCP servers,
  knowledge bases, wikis, custom tools, guardrails and a working folder.
- A bounded agent loop with repeat and empty-reply guards, context compression
  with recoverable originals, token-accurate context windows, a verify pass,
  and one run entry point shared by every surface.
- Built-in tools: files, shell with tiers, web fetch and search (self-hosted
  SearXNG by default), browser control through Playwright, documents (PDF,
  Word, Excel, PowerPoint, CSV), memory, knowledge, wiki, schedules, delivery,
  team delegation and chat-channel sends.
- Skills as portable `SKILL.md` packs with progressive disclosure, a skill
  factory, and a Skills library in the app.
- Multi-agent teams: delegation, ask-and-wait with budgets, and an inbox with
  flow-back into the originating chat or channel.

#### Board, schedules, delivery
- Task board with definition of done, an activity feed and the duty worker.
- Cron and one-time schedules, file-watch and inbound webhook triggers.
- Delivery to in-app chat, desktop notifications, webhooks (allow-listed),
  email over SMTP (allow-listed recipients), connected chat channels and
  Obsidian vaults, with a Deliveries page over the audit log.

#### Chat channels
- Channel plugin contract and a shared manager: dedup, policies, pairing,
  bindings, per-conversation queues with debounce, slash commands, history
  with tool provenance, reasoning stripped from replies, acks on long runs,
  timeouts, typing indicators and media handling.
- WhatsApp linked device (Node sidecar on Baileys with QR and pairing code),
  WhatsApp Cloud API webhook with signature checks, Telegram long polling,
  Discord Gateway with session resume, Slack Socket Mode.

#### Knowledge and templates
- Knowledge bases with cited retrieval, and agent-maintained wikis as plain
  markdown folders with lint and a graph view.
- Templates: bundle format with typed variables, a gallery, deploy, export and
  import with dependency checks, and git-backed registries with provenance,
  version checks and diffed updates. A registry scaffold and a template lint
  tool that runs in CI.

#### Observability, trust and operations
- Capture middleware and a trace viewer for every model call, analytics with
  budgets, a retention loop with tunable windows.
- Feedback capture on chat replies (up, down, edit) with a curated JSONL
  export for fine-tuning.
- Security baseline: local-only CORS, host allow-list, log redaction,
  write-only secrets, private-address guards on outbound requests, path
  confinement.
- Optional team mode behind a flag: accounts, roles with a per-route floor,
  an audit log and a login rate limiter.
- Backup and restore of the whole data directory as one `.vwbak` file, with a
  rollback snapshot before every import and opt-in scheduled local snapshots.
- A dev launcher with hot reload, an always-on service mode (`./vw`) with a
  supervisor, log file and install-as-login-service, a headless `vw run`, and
  an Electron plus PyInstaller desktop scaffold.
- In-app documentation for every screen, an architecture guide, an install
  guide, a security policy and a contributing guide.

### Known limitations

- Windows runs through WSL only.
- Slack file uploads are not sent; the reply names the file instead.
- Desktop builds are not published; the scaffold builds locally.
- The browser recorder, voice, evaluation suites and fine-tuning are on the
  roadmap but not in this release.
- The WhatsApp linked-device transport relies on an unofficial client library.
  Use a dedicated number and read the disclosure in the app.

[Unreleased]: https://github.com/julisman/virtual-worker/compare/v0.1.1...HEAD
[0.1.1]: https://github.com/julisman/virtual-worker/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/julisman/virtual-worker/releases/tag/v0.1.0

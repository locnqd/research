---
title: "Context compaction in coding agents"
kind: answer
date: 2026-12-22
checked: 2026-12-29
status: active
confidence: high
summary: Claude Code, Codex and OpenCode each use a different rule for shortening a long conversation. This note gives the formulas, default trigger points and settings.
---
# Context compaction in coding agents

## Question

Coding agents replace older conversation with a summary when it becomes long. This is called compaction. At what size does each tool compact, what is kept, and which settings change this?

## Answer

| Tool | Default trigger | On a 1M window | Setting |
|---|---|---|---|
| Claude Code | About 367K tokens on current Claude models | About 967K if the full 1M window is selected | `/autocompact 200k` sets a 200K window, so compaction starts earlier than that. For one launch, use `claude --autocompact 200k` |
| Codex 0.180.0 | 90% of the model's configured window: 244,800 for GPT-6.3 Astra, 450,000 for GPT-6.2 Sol | Not in this version's model list. Its largest window is 872,000, which gives 784,800 | `model_auto_compact_token_limit` in `config.toml` |
| OpenCode 2.7.0 | 85% of the model's input window, always leaving at least 16,000 tokens free on windows of 32,000 or more | 850,000 | `compaction.buffer`, such as `"20%"` |

Two practical points follow:

- **Lasting rules belong in files, not only in the conversation.** A summary can lose details. In Claude Code, the root `CLAUDE.md` is loaded again from disk after compaction, while anything said only in the conversation depends on the summary.
- **Default settings can pass a price increase.** GPT-6.2 Sol in Codex and Haiku 5.5 in Claude Code can both do so long before compaction starts. See [Price steps](#price-steps).

Confidence is high for the formulas, which come from official documentation and the source code of the named versions. They can change in any release.

## Evidence

### Claude Code

On current models with a native 1M window, the automatic setting is 400K, and compaction runs at about 367K tokens. With the window set to 1M, it runs at about 967K. In both cases the trigger is about 33K below the window. The smallest window that can be set is 100K. These values come from the [model configuration](https://code.claude.com/docs/en/model-config#context-window-and-auto-compaction) page.

Some sessions run longer before compacting, such as one resumed when it was already past 400K. Others compact earlier. A local session left idle for about an hour can compact once it reaches 200K, under conditions that the documentation lists. The [`idleCompaction`](https://code.claude.com/docs/en/settings-reference#idlecompaction) setting turns this off.

After compaction, Claude Code [reloads or keeps](https://code.claude.com/docs/en/context-window#what-survives-compaction) the system prompt, the root `CLAUDE.md`, general rules, automatic memory, skill descriptions and the plan from plan mode. It adds back the skills that were used, up to a size limit. For files, Claude receives only the paths of up to five recently modified ones. Rules in subfolders, and rules limited to certain paths, load again when they are needed.

### Codex

The [source code](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/protocol/src/openai_models.rs#L618-L630) and the [status check](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/core/src/session/context_window.rs) give this rule for the default setting:

```text
limit   = min(model_auto_compact_token_limit, 90% of the window)
compact when tokens in use >= limit, or >= 95% of the window
```

For example, this line in Codex's `config.toml` makes compaction start at 200,000 tokens:

```toml
model_auto_compact_token_limit = 200000
```

- The [model list](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/models-manager/models.json) sets the window to 272,000 for GPT-6.3 Astra and 500,000 for GPT-6.2 Sol. Both can be raised to 872,000 with `model_context_window`. Codex can update this list from its server, so the values on a given installation may differ.
- Since version 0.180.0, Codex can also count the text of the message that is about to be sent. It [estimates](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/core/src/session/turn.rs#L273-L285) the tokens from the length of the text and leaves out attachments. If this would reach the limit, the conversation is normally [compacted first](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/core/src/session/turn.rs#L1735-L1746). The step is [skipped in some cases](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/core/src/session/context_window.rs#L154-L170), such as right after new instructions were added. Version 0.179.0 did not have it.
- A limit above 90% of the window has no effect, unless `model_auto_compact_token_limit_scope` is changed to [leave out the fixed beginning](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/core/src/session/context_window.rs#L94-L120) of the conversation from the count.
- [`model_post_turn_compact_threshold_percent`](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/config/src/config_toml.rs#L199-L202) can compact earlier, after a finished answer. It is off by default. It counts a percentage of the usable window, which is 95% of the full one. At 80, GPT-6.3 Astra compacts at 206,720 tokens.
- An optional token budget feature can add a buffer to the limit. It was not tested.

What remains depends on the provider. With server-side compaction, Codex normally keeps [up to 64,000 tokens](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/core/src/compact_remote_v2.rs#L101) of selected messages next to the compacted item, plus any pinned items. When it writes a summary locally, it keeps [up to 20,000 tokens](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/core/src/compact.rs#L73) of user messages.

### OpenCode

The [documentation](https://github.com/anomalyco/opencode/blob/0bca64a044e2313bc4120aabb9b7eef995dcee1c/services/site/src/docs/content/compaction.mdx) and [source code](https://github.com/anomalyco/opencode/blob/0bca64a044e2313bc4120aabb9b7eef995dcee1c/packages/core/src/session/compaction.ts#L1278-L1286) agree:

```text
window = the smaller of the model's input limit and context limit
free   = the larger of 15% of the window and 16,000 tokens
compact at window - free
```

| Window | Compacts at |
|---:|---:|
| 128,000 | 108,800 |
| 200,000 | 170,000 |
| 1,000,000 | 850,000 |

Windows below 32,000 keep only 15% free. OpenCode keeps about 15,000 tokens of recent conversation word for word next to the summary. By default it starts writing the summary up to 60,000 tokens early, so the session often does not have to wait. When it uses such an early summary, it [keeps everything said since then](https://github.com/anomalyco/opencode/blob/0bca64a044e2313bc4120aabb9b7eef995dcee1c/packages/core/src/session/compaction.ts#L453-L488), which can be more than 15,000 tokens.

### Price steps

Some models charge more for the whole request once the input passes a certain size. The figures below are API prices. Subscription limits may count differently.

| Model and tool | Price rises above | Default compaction | Result |
|---|---:|---:|---|
| GPT-6.3 Astra in Codex | [272,000](https://developers.openai.com/api/docs/models/gpt-6.3-astra) | 244,800 | Normally compacts before the increase |
| GPT-6.2 Sol in Codex | [272,000](https://developers.openai.com/api/docs/models/gpt-6.2-sol) | 450,000 | Can cost double for input and 1.5 times for output above 272,000 |
| Haiku 5.5 in Claude Code | [100,000](https://platform.claude.com/docs/en/about-claude/pricing) | About 367,000 | Can cost five times as much above 100,000 |

For GPT-6.2 Sol, setting `model_auto_compact_token_limit` to a value such as 250000 keeps compaction below the step. For Haiku, setting the window to the 100K minimum makes compaction start before the step.

## Gaps and risks

- **Antigravity CLI is not covered.** Its [change log](https://github.com/google-antigravity/antigravity-cli/blob/main/CHANGELOG.md) documents `AGY_CLI_AUTO_COMPACT_OVERRIDE`, but no published default was found for the current version. In November 2026 a maintainer [gave 256,000 tokens](https://github.com/google-antigravity/antigravity-cli/issues/1432) as the default for version 1.5.1.
- **The rules were read, not measured.** The numbers come from documentation and code, not from observed sessions.
- **A session can pass its trigger.** One large file or tool result can exceed it in a single step.
- **Effects on quality were not tested.** This covers both the quality of the summaries and whether a certain conversation size makes answers worse.

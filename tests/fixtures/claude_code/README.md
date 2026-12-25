# Claude Code hook events

`skill_event.json` (`PreToolUse`, matcher `Skill`) and `expansion_event.json`
(`UserPromptExpansion`) are what Claude Code wrote to a hook's standard input
for an ordinary project skill. The only edits replace the home directory with
`/home/user` and the session id with zeros.

Claude Code version: **2.1.358**. Captured with `claude -p` in a throwaway
project, with project settings only and a throwaway plugin loaded with
`--plugin-dir`.

The name is `tool_input.skill` for the `Skill` tool and `command_name` for a
typed command. A `Skill` tool event carries no `command_source`.

| Case | Invoked as | Name in the event | `command_source` |
|---|---|---|---|
| Project skill | tool `ordinary-skill` | `ordinary-skill` | none |
| Project skill | typed `/ordinary-skill` | `ordinary-skill` | `projectSettings` |
| Directory `dir-name`, `name: front-name` | tool `dir-name` | `dir-name` | none |
| Directory `dir-name`, `name: front-name` | tool `front-name` | `front-name` | none |
| Directory `dir-name`, `name: front-name` | typed `/dir-name` | `dir-name` | `projectSettings` |
| Directory `dir-name`, `name: front-name` | typed `/front-name` | `dir-name` | `projectSettings` |
| Top-level `clash-skill`, beside a nested one | tool `clash-skill` | `clash-skill` | none |
| Top-level `clash-skill`, beside a nested one | typed `/clash-skill` | `clash-skill` | `projectSettings` |
| Nested `sub/.claude/skills/clash-skill`, after reading a file in `sub/` | tool `sub:clash-skill` | `sub:clash-skill` | none |
| Nested, after reading a file in `sub/` | typed `/sub:clash-skill` | `sub:clash-skill` | `projectSettings` |
| Nested, session started in `sub/` | typed `/clash-skill` | `clash-skill` | `projectSettings` |
| Built-in skill | tool `dataviz` | `dataviz` | none |
| Built-in skill | typed `/dataviz` | `dataviz` | `bundled` |
| Built-in command | tool `init` | `init` | none |
| Built-in command | typed `/init` | `init` | `builtin` |
| `.claude/commands/plain-command.md` | tool `plain-command` | `plain-command` | none |
| `.claude/commands/plain-command.md` | typed `/plain-command` | `plain-command` | `projectSettings` |
| Plugin skill | tool `cap-plugin:plug-skill` | `cap-plugin:plug-skill` | none |
| Plugin skill | tool `plug-skill` | `plug-skill` | none |
| Plugin skill | typed `/cap-plugin:plug-skill` | `cap-plugin:plug-skill` | `plugin` |
| Plugin skill | typed `/plug-skill` | `cap-plugin:plug-skill` | `plugin` |
| `name: collide` in `collide-dir`, and `commands/collide.md` | tool `collide` | `collide` | none |
| `name: collide` in `collide-dir`, and `commands/collide.md` | typed `/collide` | `collide` | `projectSettings` |
| The same skill, by directory | tool `collide-dir` | `collide-dir` | none |
| The same skill, by directory | typed `/collide-dir` | `collide-dir` | `projectSettings` |

## Which file loads on a name collision

When a skill's frontmatter `name` is also the name of a `.claude/commands`
file, Claude Code loaded the **command file**, both through the `Skill` tool
and typed. The skill still loaded by its directory name. Separately, typed
`/clash-skill` in a session started in `sub/` loaded the nested skill, not the
top-level one.

## A frontmatter name that reaches a nested skill

**Observed by the security review** of the planned hook, on Claude Code
2.1.358, not in the capture run above. The project had
`.claude/skills/dir-name` with `name: front-name`, and
`sub/.claude/skills/front-name`. After a `Read` of a file under `sub/`, the
`Skill` tool call `front-name` loaded the **nested** skill, with no `sub:`
prefix. A hook that accepts the top-level skill because its frontmatter `name`
matches would check one file while another loads.

## Cases with no typed event

- Typed `/context`, a built-in command that runs locally, raised no event.
- Typed `/sub:clash-skill` as the first prompt of a session started at the
  project root raised no `UserPromptExpansion`: the nested skill was not yet a
  command. Claude then called the `Skill` tool with `sub:clash-skill`.
- Typed `/sub:clash-skill` in a session started in `sub/` raised no event and
  loaded nothing.

## Same directory name at the top level and nested

Observed with Claude Code 2.1.358 in headless `claude -p` runs, 2 of 2 in each
setup: with `.claude/skills/foo` and `sub/.claude/skills/foo`, after a file under
`sub/` was read, `Skill(foo)` and a typed `/foo` both loaded the top-level skill.
This held with no frontmatter `name` on either, with `name: foo` on both, and with
`name: bar` on the top-level one only. The nested skill loaded as `sub:foo`.
The interactive terminal was not tested.

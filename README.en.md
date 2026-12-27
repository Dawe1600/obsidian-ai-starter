# Sejfmate

An AI assistant that works in your Obsidian vault, keeping notes, tasks and its own memory in plain Markdown files. It is a ready-made set of files that you download and open in your agentic tool, not a separate app.

[Polski](README.md)

[![CI](https://github.com/Dawe1600/sejfmate/actions/workflows/ci.yml/badge.svg)](https://github.com/Dawe1600/sejfmate/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-3776AB.svg)](docs/struktura.md#skrypty)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-en-dark.svg">
  <img alt="Sejfmate: an Obsidian vault kept for you by an AI agent" src="assets/banner-en-light.svg" width="100%">
</picture>

> [!IMPORTANT]
> **Sejfmate itself is in Polish.** That covers the agent's rules, the starter notes and everything in `docs/`. The default preferences also tell the agent to write in Polish. This page is a shorter version of the [Polish README](README.md).

Two names you will see throughout: *sejf* means "vault", and *Pulpit* is the dashboard note where the vault starts.

## What it does

- **Setup by conversation:** the agent asks about your role, needs and working style, then creates the folders, the dashboard and its own profile.
- **Note keeping:** decisions, tasks and procedures go into the relevant notes, and the course of the day into a daily note.
- **Memory between sessions:** a short index holds your profile and preferences, with details in separate files.
- **Meeting recordings:** a transcript, a summary and a task list, provided your model can read audio files.
- **Vault checks:** a linter finds dead links, orphaned notes, missing tags, Polish national ID (PESEL) and bank account numbers, and more.

![The dashboard and folder tree in Obsidian](assets/pulpit.png)

*Demo vault with sample data.*

## Quick start

1. Clone the repository, or download and unpack a ZIP from [Releases](https://github.com/Dawe1600/sejfmate/releases).

   ```bash
   git clone https://github.com/Dawe1600/sejfmate.git
   ```

2. Open the **root folder** (the one containing `.agents/` and `sejf/`) in an agentic tool such as Antigravity, OpenCode, Claude Code or Cursor.
3. Send a first message, for example "Cześć, zaczynamy!" ("Hi, let's start!"). The agent asks questions in three steps and sets up the vault. It also deletes `assets/`, which only holds the images for this README.
4. In Obsidian, choose "Open folder as vault" and select the **`sejf/`** subfolder.

Sejfmate has been tested in Claude Code, in Antigravity with Gemini Flash 3.8, and in OpenCode with MiMo-V2.6-Flash Free.

## How it works

The agent's rules, memory, skills and scripts live in `.agents/`. Your notes live in `sejf/`, the only folder you open in Obsidian, so the agent's files stay out of its file tree and graph.

Memory is an index, `MEMORY.md`, plus topic files that are read when needed. In Claude Code a hook loads the index at the start of a session. In other tools the agent reads it because its rules say so.

The dashboard links only to the main note of each category, and no note links back to it. This keeps the graph readable:

![Graph view of the demo vault in Obsidian](assets/graf.png)

*Demo vault. The folder colours were set in the graph options; by default the graph is grey.*

Notes and memory are files on your disk, but your agentic tool may send what it reads to the model provider, so check that provider's terms.

## Scripts and tests

The scripts need Python 3.8+ and nothing beyond the standard library. Python is optional: without it, the agent does the same work directly on the files.

```bash
python .agents/scripts/daily_note.py            # create today's note from the template
python .agents/scripts/vault_lint.py            # check the notes and the agent's memory size
python .agents/scripts/sync_skills.py           # refresh the copy of the skills for Claude Code
python -m unittest discover -s tests -v         # run the tests
```

[CI](.github/workflows/ci.yml) runs the tests, the vault lint and a check of the skills copy on Ubuntu and Windows, on every push and pull request. macOS is not covered.

The linter is also available as a separate program, [sejf-cli](https://github.com/Dawe1600/sejf-cli). Detailed documentation, in Polish, is in [`docs/`](docs/).

## License

[MIT](LICENSE)

The project was previously called `obsidian-ai-starter`.

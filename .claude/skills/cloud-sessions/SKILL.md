---
name: cloud-sessions
description: Use whenever working in a Claude Code cloud session, opening a pull request with `gh`, or when a network request fails behind a proxy.
---

# Cloud Sessions

- `gh pr create` is blocked in cloud sessions (it uses GraphQL).
  Open pull requests with `gh api repos/OWNER/REPO/pulls -f title=... -f head=... -f base=main -f body=...`.
- Cloud sessions reach the network only through an allowlisting proxy.
  Hosts needed: NuGet (`api.nuget.org`, `*.nuget.org`), PyPI (`pypi.org`, `files.pythonhosted.org`), and LLVM (`apt.llvm.org`, `github.com` for LLVM release downloads).

## Background

- Problem: these notes sat in `AGENTS.md`, loaded into every session, though they matter only in cloud sessions.
- Tried: moving them from `AGENTS.md` into this skill.
- Result: not yet known.

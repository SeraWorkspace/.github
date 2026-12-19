# Contributing to SeraWorkspace

Every repository in this organization follows the same flow.

1. **Branch, never push to `main`.** `main` is protected everywhere: create a branch (`feat/…`, `fix/…`, `docs/…`) or fork, then open a pull request.
2. **Small, focused commits** using [Conventional Commits](https://www.conventionalcommits.org): `feat:`, `fix:`, `docs:`, `ci:`, `chore:`, `perf:`, `refactor:`, `test:`.
3. **CI must be green** before a pull request is merged.
4. **Respect the framework.** Sera is built around registries — chart families, variants, aliases and methods are declared, never wired by hand. Read the repository's own `CONTRIBUTING.md` and `ARCHITECTURE.md` before a larger change.
5. **Talk first for big changes.** Open a [discussion](https://github.com/SeraWorkspace/Sera-workspace/discussions) or an issue so the design can be agreed before the code is written.

Each repository can add its own rules on top of these in its own `CONTRIBUTING.md`.

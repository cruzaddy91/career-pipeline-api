# Security Policy

## Supported versions

This is a personal learning and portfolio project. Only the `main` branch is maintained.

## Reporting a vulnerability

If you find a security issue, please open a private report via GitHub Security Advisories
on this repository, or contact the maintainer directly. Do not open a public issue for
anything that could expose user data or credentials.

## Secrets handling

- No secrets are committed to this repository. Real values live only in a local, gitignored
  `.env` file (see [`.env.example`](.env.example) for the variable names).
- The USAJOBS API key and any database credentials must never appear in source, tests, or
  commit history. If a secret is ever committed, assume it is compromised and rotate it.
- GitHub secret scanning and push protection are enabled on this repository.

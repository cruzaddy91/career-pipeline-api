# Security Policy

## Supported versions

This is a personal learning and portfolio project. Only the `main` branch is maintained.

## Reporting a vulnerability

If you find a security issue, please open a private report via GitHub Security Advisories
on this repository, or contact the maintainer directly. Do not open a public issue for
anything that could expose user data or credentials.

## Security posture of the API itself

**This API is intentionally unauthenticated, and it is not deployed anywhere.** Every route,
including writes, is open. That is a deliberate choice for a local-first learning repository,
not an oversight, and it is recorded here so the absence is legible rather than ambiguous.

Two things keep that acceptable today. Nothing is deployed, and `docker-compose.yml` binds
Postgres to `127.0.0.1` so the database is not reachable off the host.

The README describes AWS analogs for how this would run on ECS Fargate or App Runner. Before
any of that became real, the following would be prerequisites rather than enhancements:

- Authentication on every write route, and authorization if more than one identity exists
- An explicit CORS allowlist. No middleware is configured at all right now, which is
  safe-by-default but unstated
- Rate limiting at the edge, since USAJOBS ingestion endpoints are trivially abusable
- TLS termination and a security-header policy
- Secrets from a managed store such as AWS Secrets Manager or SSM Parameter Store, not from
  a `.env` file baked into an image

## Secrets handling

- No secrets are committed to this repository. Real values live only in a local, gitignored
  `.env` file (see [`.env.example`](.env.example) for the variable names).
- The USAJOBS API key and any database credentials must never appear in source, tests, or
  commit history. If a secret is ever committed, assume it is compromised and rotate it.
- GitHub secret scanning and push protection are enabled on this repository.

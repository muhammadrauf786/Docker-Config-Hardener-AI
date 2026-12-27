# Docker Config Hardener AI: Dockerfile Checks, Honest Limits

A small Python checker that reads a Dockerfile line by line, flags USER lines containing root or the digit 0, flags every EXPOSE line, reports a missing USER directive, and optionally asks a model to rewrite the file as a hardened version. It is a teaching checker, not a CI gate.

Full write-up: https://muhammadrauf.com/dockerfile-security-checker-python-non-root-user/

## Honest scope, read first

Verified on 2026-12-27 by running the tool and probing the analyser directly: numeric non-root users such as USER 1000, USER 10001, and USER 10001:10001 are flagged as running as root because the rule searches for the digit 0 anywhere in the line. Named users containing zero or starting with root, such as app10 and rooty, are flagged too, and a fake USERNAME line is treated as USER. Stages are not tracked: a builder stage with USER appuser hides a final stage with no USER that ships running as root, while a correct multi-stage file with root only in the builder is flagged. Lowercase user root is reported as missing USER. A USER build argument variable and a continuation line split pass whatever they resolve to. Latest tags, secrets in build arguments, curl piped to shell, remote ADD, chmod 777, and missing HEALTHCHECK are never checked. docker-compose.yml is not parsed despite the PRD promise: privileged mode and root user in compose produced only the missing USER finding. EXPOSE is documentation metadata and does not publish a port, yet every EXPOSE line is flagged. Findings exit zero, banner lines print before JSON, and only a missing file exits one. The whole Dockerfile, including any secret looking lines and planted comment text, reaches the model prompt verbatim with no redaction or untrusted data boundary. The model rewrite is never parsed, linted, built, or diffed, is capped at 400 tokens so real files truncate silently, and empty choices or empty content become AI Error strings inside the hardened Dockerfile field. Live model behaviour was not verified; fake replies forced those failures.

## Features

- USER line check for root wording and missing USER directive
- EXPOSE line information findings
- Optional model generated hardened Dockerfile in a JSON report
- One unit test covering missing USER plus EXPOSE

## Installation

```bash
git clone https://github.com/muhammadrauf786/Docker-Config-Hardener-AI.git
cd Docker-Config-Hardener-AI
pip install -r requirements.txt
python src/docker_hardener.py --file Dockerfile
```

Python 3.9 or newer. Set OPENAI_API_KEY only if you accept the prompt behaviour above, and redact secrets from the file first.

## Hardening order that matters

1. Pin the base image by version and digest, minimal or distroless final stage, rebuild on schedule.
2. Multi-stage build: compilers and build secrets stay in the builder.
3. Dedicated non-root user with a high numeric uid, correct file ownership, USER last in the final stage, verified with whoami in the running container.
4. No secrets in layers: secret mounts at build, runtime injection after start, dockerignore before copying context.
5. Verified downloads only, pinned packages, COPY over remote ADD, never pipe a remote script into a shell.
6. HEALTHCHECK on the real application path, deliberate file permissions.
7. Hadolint plus image vulnerability scanning in CI with a failing exit code.
8. Runtime least privilege: drop capabilities, no privileged mode, no Docker socket mount, read only root filesystem, resource limits, no new privileges.

## Testing

```bash
python -m unittest discover -s tests -v
```

One test passes. Probes on 2026-12-27 verified numeric user false positives, stage tracking misses, lowercase and continuation behaviour, unchecked latest tags and secret arguments, compose not parsed, findings exiting zero, planted text and secret looking lines reaching the model prompt verbatim, and empty model replies becoming AI Error strings.

## Limitations

- Digit search root test, no stage tracking, no Dockerfile parser
- No base pinning, secret, download, permission, or healthcheck checks
- Compose not parsed, EXPOSE flagged although it publishes nothing
- Findings exit zero, banners before JSON
- Model rewrite unredacted input, unverified output, 400 token truncation

## Contributing

See CONTRIBUTING.md. Stage aware parsing and a correct root test come before new checks. Never commit real Dockerfiles containing secrets as test fixtures.

## License

MIT License. See the `LICENSE` file for details. Copyright holder Shahzad Sial as stated in that file.

Maintainer: Muhammad Rauf. Related AI automation work: https://muhammadrauf.com/ai-solutions/

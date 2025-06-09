# Docker Config Hardener AI

![License](https://img.shields.io/badge/license-MIT-blue.svg)

## Description
The Docker Config Hardener AI parses `Dockerfile` configurations for common DevSecOps misconfigurations, such as running containers as the root user or exposing unnecessary ports. When an issue is found, it queries OpenAI to generate a secure, copy-paste-ready snippet to fix the `Dockerfile`.

## Features
- **Static Analysis:** Detects bad practices (missing `USER` instruction, `USER root`).
- **AI Remediation:** Suggests actionable code fixes to harden the configuration.
- **JSON Report:** Easily integrates into CI/CD pipelines.

## Setup
1. `pip install -r requirements.txt`
2. Set your `OPENAI_API_KEY` in your environment.

## Usage
Run the hardener against a `Dockerfile`:
```bash
python src/docker_hardener.py --file Dockerfile
```

# JobAgentMCP

---

## Overview

Coming...

---

## Quick Start

### Option 1: GitHub Codespaces / VSCode Dev Container (Recommended)

1. Open the repo in GitHub Codespace / VSCode Dev Container
2. Wait for the container to build. Everything is preconfigured via the devcontainer.json.
3. Run:

```
jobagentmcp
```

### Option 2: Local Setup

1. Clone the repository and navigate to the project directory:

```bash
git clone https://github.com/joopixel1/JobAgentMCP.git
cd JobAgentMCP
```

2. Run Setup:

```bash
python -m venv .venv
source .venv/bin/activate
# Windows: .venv\Scripts\activate

make install
```

3. Run:

```bash
jobagentmcp
```

---

## Development

Lint + format:

```bash
make lint
make format
```

Run tests:

```bash
make test
```

---

## Project Structure

```text
src/jobagentmcp/
  command/              # Typer commands
  db/                   # DB Layer
  repository/           # Repository access layer
  service/              # External Service Integrations
  util/                 # Utils
  cli.py                # CLI entrypoint
  dependency.py         # Dependency Setup
```

---

## License

AGPL-3.0

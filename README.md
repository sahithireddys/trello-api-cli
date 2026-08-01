# Trello Card CLI

## Overview

Trello Card CLI is a Python command-line application that creates Trello cards using the Trello REST API. It allows users to create a card in a specified board list, attach one or more existing labels, and add a comment after the card is created.

This project communicates directly with the Trello REST API using the `requests` library and does not rely on any Trello SDK.

---

## Features

- Create Trello cards from the command line
- Select boards and lists using either names or IDs
- Add one or more existing labels
- Add a comment to the created card
- Optional card description
- Environment variable based authentication
- Clear validation and error messages
- Fully type checked using mypy
- Linted using Ruff
- Unit tested with pytest

---

## Requirements

- Python 3.10+
- Trello API Key
- Trello API Token

---

## Technologies Used

- Python 3.13
- requests
- pytest
- mypy
- Ruff
- argparse

---

## Installation

Clone the repository:

```bash
git clone <repository>
cd trello-card-cli
```

Create a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the project:

```bash
python -m pip install -e ".[dev]"
```

---

## Authentication

Export your Trello credentials before running the CLI.

```bash
export TRELLO_API_KEY="YOUR_API_KEY"
export TRELLO_API_TOKEN="YOUR_API_TOKEN"
```

---

## Usage

Create a card using board and list names:

```bash
trello-card add \
    --board "Engineering" \
    --list "To Do" \
    --name "Investigate deployment issue" \
    --description "Reproduce the reported issue." \
    --label "Bug" \
    --comment "Investigation started."
```

Create a card using IDs:

```bash
trello-card add \
    --board-id BOARD_ID \
    --list-id LIST_ID \
    --name "Deploy new release" \
    --label-id LABEL_ID \
    --comment "Deployment scheduled."
```

Display help:

```bash
trello-card --help
```

---

## Running Tests

Run unit tests:

```bash
pytest
```

Run tests with coverage:

```bash
pytest --cov=trello_card_cli --cov-report=term-missing
```

Run linting:

```bash
ruff check src tests
```

Run static type checking:

```bash
mypy src
```

---

## Manual Integration Test

The application was validated against a private Trello test board using a real
Trello API key and token.

The integration test confirmed that the CLI can:

- Authenticate using environment variables
- Resolve a board by name
- Resolve a list by name
- Resolve multiple labels by name
- Create a Trello card
- Attach multiple existing labels
- Add a comment to the created card
- Return the URL of the created card

Credentials were provided only through environment variables and were not stored
in the repository.

---

## Project Structure

```
src/
    cli.py
    client.py
    config.py
    exceptions.py
    models.py
    service.py

tests/
```

---

## Design Decisions

- Uses the Trello REST API directly instead of a Trello SDK.
- Separates CLI, business logic, and HTTP communication into different modules.
- Uses typed dataclasses for Trello resources.
- Performs case-insensitive resource lookup.
- Provides meaningful error messages for missing or ambiguous resources.
- Includes unit tests that mock network communication.

---

## Limitations

- Labels must already exist on the board.
- Resource names must match exactly.
- Internet connectivity is required.
- Authentication is provided using environment variables.

---

## Future Improvements

Given more time I would add:

- Integration tests against a dedicated Trello test board
- Retry logic for transient network failures
- Dry-run mode
- Commands for listing boards, lists, and labels
- Configurable logging
- Shell auto-completion
- CI pipeline using GitHub Actions

---

## Time Spent

Approximately **X hours** (replace with your actual time).

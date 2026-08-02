# Trello Card CLI

## Overview

Trello Card CLI is a Python command-line application that creates Trello cards using the Trello REST API.

The CLI can:

- Create a card in a specified board list or column
- Resolve boards and lists by name or Trello ID
- Attach one or more existing labels
- Add a comment after card creation
- Add an optional card description
- Return the URL of the created card

The application communicates directly with the Trello REST API using the general-purpose `requests` HTTP library. It does not use a Trello SDK.

---

## Features

- Create Trello cards from the command line
- Select boards and lists by exact name or ID
- Case-insensitive board, list, and label name matching
- Attach one or more existing labels
- Add a required comment to the created card
- Add an optional card description
- Load credentials from environment variables
- Provide clear errors for missing or ambiguous resources
- Handle authentication, network, rate-limit, and server errors
- Support execution as an installed command or Python module
- Include automated tests using mocked HTTP communication
- Use static type checking and automated linting

---

## Requirements

- Python 3.10 or later
- A Trello account
- A Trello API key
- A Trello API token
- Access to the target Trello board

The application was developed and tested using Python 3.13.

---

## Technologies Used

- Python
- `argparse`
- `requests`
- `pytest`
- `pytest-cov`
- `mypy`
- Ruff
- Git

---

## Project Structure

```text
trello-card-cli/
├── .env.example
├── .gitignore
├── README.md
├── pyproject.toml
├── research-and-ai-usage.md
├── src/
│   └── trello_card_cli/
│       ├── __init__.py
│       ├── __main__.py
│       ├── cli.py
│       ├── client.py
│       ├── config.py
│       ├── exceptions.py
│       ├── models.py
│       └── service.py
└── tests/
    ├── __init__.py
    ├── test_cli.py
    ├── test_client.py
    ├── test_config.py
    └── test_service.py
```

---

## Installation

Extract the submitted archive and enter the project directory:

```bash
tar -xzf trello-card-cli.tar.gz
cd trello-card-cli
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Upgrade `pip`:

```bash
python -m pip install --upgrade pip
```

Install the application:

```bash
python -m pip install .
```

For development, testing, linting, and type-checking tools, install the project in editable mode with the development dependencies:

```bash
python -m pip install -e ".[dev]"
```

After installation, verify that the CLI is available:

```bash
trello-card --help
```

The package can also be run directly as a Python module:

```bash
python -m trello_card_cli --help
```

---

## Authentication

The application reads Trello credentials from environment variables.

Set the following variables before running the CLI:

```bash
export TRELLO_API_KEY="YOUR_API_KEY"
export TRELLO_API_TOKEN="YOUR_API_TOKEN"
```

An `.env.example` file is included as a reference:

```text
TRELLO_API_KEY=replace-with-your-api-key
TRELLO_API_TOKEN=replace-with-your-api-token
```

Real credentials must never be committed to Git.

Credentials are not accepted as command-line arguments because command-line values may appear in shell history or process listings.

---

## Usage

Display general help:

```bash
trello-card --help
```

Display help for the `add` command:

```bash
trello-card add --help
```

### Create a card using board, list, and label names

```bash
trello-card add \
  --board "Engineering" \
  --list "To Do" \
  --name "Investigate deployment issue" \
  --description "Reproduce and document the reported deployment failure." \
  --label "Bug" \
  --label "Cloud" \
  --comment "Initial investigation has started."
```

Board, list, and label names are matched using case-insensitive exact matching.

For example, the following values refer to the same label name:

```text
Bug
bug
BUG
```

Partial matches are intentionally not supported because selecting the wrong board, list, or label would be worse than requiring an exact name.

### Create a card using Trello IDs

```bash
trello-card add \
  --board-id "BOARD_ID" \
  --list-id "LIST_ID" \
  --name "Deploy new release" \
  --description "Deploy the approved release to the production environment." \
  --label-id "LABEL_ID" \
  --comment "Deployment has been scheduled."
```

Names are convenient for interactive use. IDs are preferable for automation because IDs are stable and avoid ambiguity when resources share the same name.

### Use multiple labels

The `--label` and `--label-id` options can be supplied multiple times:

```bash
trello-card add \
  --board "Engineering" \
  --list "To Do" \
  --name "Investigate cloud image failure" \
  --label "Bug" \
  --label "Cloud" \
  --label "High Priority" \
  --comment "The incident has been assigned for investigation."
```

At least one `--label` or `--label-id` argument is required.

### Run through the Python module entry point

```bash
python -m trello_card_cli add \
  --board "Engineering" \
  --list "To Do" \
  --name "Example card" \
  --label "Bug" \
  --comment "Created using the Python module entry point."
```

### Successful output

A successful command prints the card name and URL:

```text
Created card: Investigate deployment issue
URL: https://trello.com/c/example-card
```

---

## Exit Codes

The CLI uses the following exit codes:

- `0` — The card and comment were created successfully
- `1` — A configuration, network, Trello API, or resource-resolution error occurred
- `2` — Invalid command-line usage

Expected operational errors are displayed without exposing a Python traceback or credentials.

---

## Running Tests

Install the development dependencies first:

```bash
python -m pip install -e ".[dev]"
```

Run the complete unit test suite:

```bash
pytest
```

Run the tests with coverage:

```bash
pytest --cov=trello_card_cli --cov-report=term-missing
```

The final development run contained 23 passing tests.

The automated tests do not contact Trello. HTTP sessions and responses are mocked, and the service layer is tested using a fake gateway.

---

## Code Quality Checks

Check formatting:

```bash
ruff format --check src tests
```

Apply formatting when developing:

```bash
ruff format src tests
```

Run lint checks:

```bash
ruff check src tests
```

Run static type checking:

```bash
mypy src
```

Before the final archive was prepared, the project passed:

- Ruff formatting checks
- Ruff lint checks
- mypy static type checking
- All automated tests

---

## Manual Integration Test

The application was validated against a private Trello test board using a real Trello API key and token supplied through environment variables.

The manual integration test verified that the CLI could:

- Authenticate with the Trello REST API
- Resolve a board by name
- Resolve a list by name
- Resolve multiple labels by name
- Create a card in the requested list
- Attach multiple existing labels
- Add the requested description
- Add a comment to the created card
- Return the URL of the created card

No credentials or private board identifiers are stored in the repository.

### Edge case discovered during integration testing

During the first live integration run, the Trello API returned valid labels that did not have names.

The initial response parser incorrectly treated every label name as a required, non-empty field. This caused the CLI to fail before it could resolve the requested named labels.

The label parsing logic was updated so that:

- A label ID remains required
- A label name may be empty
- Unexpected non-string values are still rejected

A regression test was added to cover both named and unnamed labels. After the change, all automated tests passed and the end-to-end integration test completed successfully.

---

## Design

The project separates the application into distinct layers.

### `cli.py`

Responsible for:

- Defining command-line arguments
- Validating user input
- Creating application dependencies
- Displaying success and error messages
- Returning appropriate exit codes

### `service.py`

Responsible for the card-creation workflow:

1. Resolve the requested board
2. Resolve the requested list
3. Resolve requested labels
4. Create the card
5. Add the comment

The service depends on a protocol rather than directly depending on the concrete HTTP client. This makes the workflow easy to test using an in-memory fake implementation.

### `client.py`

Responsible for:

- Sending authenticated Trello REST API requests
- Reusing an HTTP session
- Applying request timeouts
- Parsing JSON responses
- Handling HTTP and network failures
- Converting API data into typed models

### `config.py`

Responsible for:

- Reading credentials from environment variables
- Trimming values
- Detecting missing credentials
- Producing a validated immutable configuration object

### `models.py`

Contains typed dataclasses representing selected Trello resources:

- Board
- Board list
- Label
- Card

API responses are validated when they are converted into models.

### `exceptions.py`

Defines application-specific exceptions that can be presented safely to CLI users.

---

## Name Resolution

Resource names are:

1. Trimmed
2. Compared case-insensitively
3. Required to match exactly

When no matching resource is found, the CLI reports a not-found error.

When multiple resources have the same matching name, the CLI reports an ambiguity error and asks the user to provide an ID.

This avoids silently selecting the wrong resource.

---

## Error Handling

The application provides user-friendly handling for:

- Missing API key or token
- Authentication failures
- Permission failures
- Missing Trello resources
- Ambiguous resource names
- Invalid Trello API responses
- Network failures
- Trello rate limits
- Trello server errors

Authenticated request URLs are not included in user-facing errors, which helps prevent accidental exposure of credentials.

---

## Security Considerations

- Trello credentials are loaded from environment variables
- Real credentials are excluded from Git
- `.env` files are ignored
- Credentials are not printed by the application
- Credentials are not accepted as command-line arguments
- Authenticated request URLs are not exposed in error messages
- Test credentials are not required for automated tests
- Tokens used for temporary testing should be revoked when no longer needed

---

## Known Limitations

- Labels must already exist on the selected board
- Resource names must match exactly
- Internet connectivity is required for live usage
- Authentication uses environment variables rather than an interactive login flow
- The card-creation and comment-creation API calls are not transactional
- If card creation succeeds but adding the comment fails, the card may remain without the requested comment
- Automatic retries are not currently enabled for card creation because retrying a non-idempotent request could create duplicate cards

---

## Next Development Steps

Given additional development time, I would prioritize:

1. Add a dry-run mode that resolves resources and displays the intended operation without creating a card
2. Add commands for listing accessible boards, lists, and labels
3. Add automated integration tests against a dedicated private Trello test board
4. Improve partial-success reporting when card creation succeeds but comment creation fails
5. Add structured logging with credential redaction
6. Add configurable request timeouts
7. Add retry and backoff handling for safe, idempotent GET requests
8. Add support for card due dates, members, attachments, and positions
9. Add shell completion
10. Add continuous integration across the supported Python versions
11. Add packaging and release automation
12. Add optional support for a local configuration file while preserving secure credential handling

---

## Estimated Time Spent

Approximately 9 hours.

This included:

- Reviewing and planning the requirements
- Designing the project structure
- Implementing the Trello REST API client
- Building the CLI
- Implementing board, list, and label resolution
- Adding configuration and error handling
- Creating typed data models
- Writing automated tests
- Running formatting, linting, and type checks
- Performing manual integration testing
- Investigating and fixing the unnamed-label API edge case
- Adding a regression test
- Writing documentation
- Maintaining a logical Git commit history

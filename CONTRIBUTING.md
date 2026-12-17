# Contributing to Hexlify

Thank you for considering a contribution.

## Development setup

Hexlify supports Python 3.10 or newer and has no runtime dependencies.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip build
python -m pip install -e .
```

## Run tests

```bash
python3 -m unittest discover -s tests -v
```

Add or update tests for every behavior change. Keep tests deterministic and independent of external services.

## Code and pull requests

1. Create a focused branch for your change.
2. Keep modules small and responsibilities clear.
3. Preserve source binary data; never modify input files during inspection or conversion.
4. Document new CLI options and examples in `README.md` and `docs/usage.md`.
5. Update `CHANGELOG.md` when a user-visible behavior changes.
6. Run the complete test suite before opening a pull request.

Please explain the problem, the proposed change, and how it was tested in your pull request.

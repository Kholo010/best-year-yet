# best-year-yet
week1-Project1

A Streamlit tracker for the 12 Week Year method: goals, weekly tactics, weekly review and execution score (target 85%).

## Run

Requires [uv](https://docs.astral.sh/uv/).

```bash
uv sync                          # install dependencies into .venv
uv run streamlit run app.py      # or: make run
```

## Develop

| Command | What it does |
|---|---|
| `make dev` | Install the app plus lint, test and audit tools |
| `make lint` | Check formatting (ruff), lint (ruff) and types (ty) |
| `make format` | Auto-format and apply safe lint fixes |
| `make test` | Run pytest with coverage (minimum 80%) |
| `make audit` | Scan dependencies for known vulnerabilities |

Add packages with `uv add <pkg>` (or `uv add --group test <pkg>` for dev tools) instead of editing `pyproject.toml` by hand.

## Set up your plan

Edit `data/plan.json`:
- `start_date` – first day of your 12-week cycle (`YYYY-MM-DD`).
- `goals` – each goal has `tactics`; each tactic has a unique `id`, `text`, and `weeks` (`"all"` or a list such as `[2, 4, 6]`).

Completion ticks and review notes are saved by the app to `data/progress.json`.

See [ARCHITECTURE.md](ARCHITECTURE.md) for a diagram of how the app fits together.

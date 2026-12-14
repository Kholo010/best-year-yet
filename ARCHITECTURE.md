# Architecture

```mermaid
flowchart LR
    subgraph DATA["Config & data"]
        PLAN["data/plan.json<br/><i>goals & tactics<br/>(edited by hand)</i>"]
        PROG["data/progress.json<br/><i>ticks & review notes<br/>(written by the app)</i>"]
        CFG[".streamlit/config.toml<br/><i>theme: colors & fonts</i>"]
    end

    subgraph CODE["Python modules"]
        STORE["storage.py<br/><i>load / save,<br/>current week, scores</i>"]
        THEME["theme.py<br/><i>chart palette</i>"]
        APP["app.py<br/><i>Streamlit UI</i>"]
    end

    subgraph UI["User interface"]
        SIDE["Sidebar<br/><i>cycle & current week</i>"]
        T1["📈 Progress<br/><i>metrics, weekly score chart,<br/>goal progress bars</i>"]
        T2["📅 This Week<br/><i>goals & tactics due</i>"]
        T3["📝 Weekly Review<br/><i>tick tactics, notes,<br/>score vs 85%</i>"]
    end

    PLAN -->|load_plan| STORE
    PROG <-->|load_progress / save_progress| STORE
    STORE -->|current_week, week_score,<br/>goal_progress| APP
    THEME -->|bar & line colors| APP
    CFG -.->|Streamlit theme| UI
    APP --> SIDE & T1 & T2 & T3
    T3 -->|Save review| STORE

    classDef data fill:#EADCCB,stroke:#D9C2A7,color:#3B332B
    classDef code fill:#B8653F,stroke:#9C4E31,color:#FFFFFF
    classDef ui fill:#8E9B7E,stroke:#5E6650,color:#FFFFFF
    class PLAN,PROG,CFG data
    class STORE,THEME,APP code
    class SIDE,T1,T2,T3 ui
    style DATA fill:#F5EEE4,stroke:#D9C2A7,color:#3B332B
    style CODE fill:#F5EEE4,stroke:#D9C2A7,color:#3B332B
    style UI fill:#F5EEE4,stroke:#D9C2A7,color:#3B332B
```

## Files

| File | Responsibility |
|---|---|
| `app.py` | Entry point. Builds the sidebar and the three tabs and handles the "Save review" button. |
| `storage.py` | Reads and writes the JSON files; works out the current week, which tactics are due, and the weekly and per-goal scores. |
| `theme.py` | Palette constants for the Plotly chart, which the Streamlit theme doesn't reach. |
| `.streamlit/config.toml` | App-wide theme: colors, fonts, corner radius. |
| `data/plan.json` | Your goals and tactics for the 12-week cycle, edited by hand. |
| `data/progress.json` | Completion ticks and reflection notes per week, written by the app (git-ignored). |
| `pyproject.toml` / `uv.lock` | Dependencies and tool settings (ruff, ty, pytest), managed with uv. |
| `tests/` | pytest suite: `storage.py` logic plus an AppTest run of the app. |

## Data flow

1. Each time the page loads or a widget changes, Streamlit reruns `app.py` from top to bottom.
2. `app.py` loads the plan and progress through `storage.py`, then works out the current week (1–12) from `start_date`.
3. The tabs are drawn from that data. Scores are `completed ÷ planned` tactics for each week, measured against the 85% target.
4. In **Weekly Review**, "Save review" writes ticks and notes to `progress.json` through `save_progress`, then reruns the app, so every tab shows the new score.

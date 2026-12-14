"""12 Week Year tracker: progress, this week's plan, and the weekly review."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import storage as s
import theme

st.set_page_config(page_title="12 Week Year", page_icon="🎯", layout="wide")

plan = s.load_plan()
progress = s.load_progress()
raw_week = s.raw_week(plan)
this_week = s.current_week(plan)

# ---------- Sidebar ----------
with st.sidebar:
    st.title("🎯 12 Week Year")
    st.subheader(plan.get("cycle_name", "Current cycle"))
    st.write(f"**Start date:** {s.start_date(plan):%d %b %Y}")
    if raw_week < 1:
        st.info(f"Cycle starts on {s.start_date(plan):%d %b %Y}.")
    elif raw_week > s.WEEKS_IN_CYCLE:
        st.success("Cycle complete! 🎉")
    else:
        st.write(f"**Current week:** {this_week} of {s.WEEKS_IN_CYCLE}")
    st.caption("Edit goals and tactics in `data/plan.json`.")

tab_progress, tab_week, tab_review = st.tabs(["📈 Progress", "📅 This Week", "📝 Weekly Review"])

# ---------- Tab 1: Progress ----------
with tab_progress:
    st.header("Progress")

    scores = {w: s.week_score(plan, progress, w)[2] for w in range(1, this_week + 1)}
    scored = [p for p in scores.values() if p is not None]
    latest = scores.get(this_week)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Current week", f"{this_week} / {s.WEEKS_IN_CYCLE}")
    c2.metric("This week's score", f"{latest:.0%}" if latest is not None else "—")
    c3.metric("Average score", f"{sum(scored) / len(scored):.0%}" if scored else "—")
    c4.metric("Weeks remaining", s.WEEKS_IN_CYCLE - this_week)

    weeks = list(range(1, s.WEEKS_IN_CYCLE + 1))
    values = [None if (pct := scores.get(w)) is None else pct * 100 for w in weeks]
    colors = [
        theme.ON_TARGET if v is not None and v >= s.TARGET_SCORE * 100 else theme.BELOW_TARGET
        for v in values
    ]
    fig = go.Figure(
        go.Bar(
            x=weeks,
            y=values,
            marker_color=colors,
            text=[f"{v:.0f}%" if v is not None else "" for v in values],
            textposition="outside",
            hovertemplate="Week %{x}: %{y:.0f}%<extra></extra>",
        )
    )
    fig.add_hline(
        y=s.TARGET_SCORE * 100,
        line_dash="dash",
        line_color=theme.TARGET_LINE,
        annotation_text="85% target",
        annotation_position="top left",
        annotation_font_color=theme.MUTED,
    )
    fig.update_traces(textfont_color=theme.ESPRESSO)
    fig.update_layout(
        xaxis={"title": "Week", "tickmode": "linear", "dtick": 1, "range": [0.5, 12.5]},
        yaxis={"title": "Execution score (%)", "range": [0, 110], "gridcolor": theme.TAN},
        height=400,
        margin={"t": 30, "b": 40},
        showlegend=False,
    )
    on_target = sum(v is not None and v >= s.TARGET_SCORE * 100 for v in values)
    st.plotly_chart(
        fig,
        width="stretch",
        alt=(
            f"Weekly execution scores: {on_target} of {len(scored)} "
            "scored weeks met the 85% target."
        ),
    )

    st.subheader("Goal progress (cycle to date)")
    for goal in plan["goals"]:
        done, planned = s.goal_progress(progress, goal, this_week)
        pct = done / planned if planned else 0.0
        st.write(f"**{goal['title']}** — {done}/{planned} tactics ({pct:.0%})")
        st.progress(pct)

# ---------- Tab 2: This Week ----------
with tab_week:
    first, last = s.week_dates(plan, this_week)
    st.header(f"Week {this_week} of {s.WEEKS_IN_CYCLE}")
    st.caption(f"{first:%a %d %b} to {last:%a %d %b %Y}")

    for goal in plan["goals"]:
        tactics = [t for t in goal["tactics"] if s.tactic_in_week(t, this_week)]
        with st.expander(f"🎯 {goal['title']}", expanded=True):
            if not tactics:
                st.write("_No tactics planned this week._")
            for t in tactics:
                icon = "✅" if s.is_done(progress, this_week, t["id"]) else "⬜"
                st.write(f"{icon} {t['text']}")
    st.caption("Mark tactics as done in the **Weekly Review** tab.")

# ---------- Tab 3: Weekly Review ----------
with tab_review:
    st.header("Weekly Review")
    week = st.selectbox(
        "Week",
        list(range(1, s.WEEKS_IN_CYCLE + 1)),
        index=this_week - 1,
        format_func=lambda w: f"Week {w}" + (" (current)" if w == this_week else ""),
    )

    rows = [
        {
            "id": t["id"],
            "Goal": g["title"],
            "Tactic": t["text"],
            "Done": s.is_done(progress, week, t["id"]),
        }
        for g, t in s.tactics_for_week(plan, week)
    ]

    if not rows:
        st.info("No tactics planned for this week.")
    else:
        df = pd.DataFrame(rows).set_index("id")
        edited = st.data_editor(
            df,
            key=f"review_{week}",
            hide_index=True,
            width="stretch",
            disabled=["Goal", "Tactic"],
            alt=f"Tactics planned for week {week}; tick Done for each one completed.",
            column_config={"Done": st.column_config.CheckboxColumn("Done")},
        )

        done = int(edited["Done"].sum())
        planned = len(edited)
        pct = done / planned
        st.subheader("Score")
        col_a, col_b = st.columns([1, 3])
        col_a.metric("Execution score", f"{pct:.0%}", f"{done} / {planned} tactics")
        if pct >= s.TARGET_SCORE:
            col_b.success(f"✅ {done} / {planned} = {pct:.0%} — target of 85% met!")
        else:
            col_b.warning(f"⚠️ {done} / {planned} = {pct:.0%} — below the 85% target.")

        notes = st.text_area(
            "Reflection: what worked, what didn't, what will you change?",
            value=progress["notes"].get(str(week), ""),
            key=f"notes_{week}",
            height=150,
        )

        if st.button("💾 Save review", type="primary"):
            progress["weeks"][str(week)] = {
                tid: bool(row["Done"]) for tid, row in edited.iterrows()
            }
            progress["notes"][str(week)] = notes
            s.save_progress(progress)
            st.toast(f"Week {week} review saved.", icon="💾")
            st.rerun()

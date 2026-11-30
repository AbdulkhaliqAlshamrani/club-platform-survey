"""
Case 3 – One Platform for University Clubs
Streamlit dashboard for the cleaned + processed survey data.

Run:  streamlit run app.py
Needs survey_processed.csv in the same folder (created by the notebook, Part 2 step 15).
"""
import pandas as pd
import plotly.express as px
import streamlit as st

# ------------------------------------------------------------------ setup
st.set_page_config(page_title="Club Platform Survey", page_icon="📊", layout="wide")

BLUE, ORANGE, GREEN = "#257de0", "#E66A23", "#00b894"
RED, GRAY = "#ec4647", "#9c9c9c"
GROUP_ORDER = ["Non-member students", "Club members", "Staff & advisors", "Club leaders"]

TOOLS = {"sat_lms": "LMS", "sat_whatsapp": "WhatsApp",
         "sat_educate": "Educate", "sat_outlook": "Outlook"}
PAINS = {
    "pain_scattered": "Info scattered in many places",
    "pain_no_record": "No record of activities",
    "pain_hard_to_find_clubs": "Hard to know which clubs exist",
    "pain_slow_registration": "Slow / confusing registration",
    "pain_miss_announcements": "Miss important announcements",
}
FEATURES = {
    "feat_calendar": "One calendar for all events",
    "feat_notifications": "All notifications in one place",
    "feat_one_click_register": "One-click registration",
    "feat_certificate": "Exportable record / certificate",
    "feat_qr_checkin": "QR check-in",
    "feat_online_approval": "Online approval workflow",
}


@st.cache_data
def load_data():
    df = pd.read_csv("survey_processed.csv", parse_dates=["timestamp"])
    df["clubs_label"] = df["clubs_member"].map({0: "0 clubs", 1: "1 club", 2: "2 clubs", 3: "3+ clubs"})
    return df


def style(fig, height=360):
    """Same clean look for every chart."""
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=50, b=10),
                      plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                      title_font_size=16, legend_title_text="")
    fig.update_xaxes(showgrid=True, gridcolor="rgba(128,128,128,0.2)")
    fig.update_yaxes(showgrid=False)
    return fig


def avg_bar(series, title, color, x_range):
    """Horizontal bar chart of averages, highest at the top."""
    data = series.sort_values().reset_index()
    data.columns = ["item", "average"]
    fig = px.bar(data, x="average", y="item", orientation="h", title=title,
                 text=data["average"].round(2), color_discrete_sequence=[color])
    fig.update_traces(textposition="outside", cliponaxis=False,
                      hovertemplate="%{y}: %{x:.2f}<extra></extra>")
    fig.update_xaxes(range=x_range, title="")
    fig.update_yaxes(title="")
    return style(fig)


df = load_data()

# ------------------------------------------------------------------ sidebar filters
st.sidebar.title("Filters")
groups = st.sidebar.multiselect("Group", GROUP_ORDER, default=GROUP_ORDER)
colleges = st.sidebar.multiselect("College", sorted(df["college"].unique()),
                                  default=sorted(df["college"].unique()))
years = st.sidebar.multiselect("Year of study", sorted(df["year"].unique()),
                               default=sorted(df["year"].unique()))
genders = st.sidebar.multiselect("Gender", sorted(df["gender"].unique()),
                                 default=sorted(df["gender"].unique()))

data = df[df["group"].isin(groups) & df["college"].isin(colleges)
          & df["year"].isin(years) & df["gender"].isin(genders)]

st.sidebar.markdown("---")
st.sidebar.caption(f"Showing **{len(data)}** of {len(df)} responses")
st.sidebar.caption("MIS 318 · Portfolio Project · Case 3")

# ------------------------------------------------------------------ header
st.title("One Platform for University Clubs")
st.markdown("Survey of students, club members, club leaders, staff and advisors at Al Yamamah University "
            "about using **one club platform** instead of LMS, WhatsApp, Educate and Outlook.")

if data.empty:
    st.warning("No responses match these filters. Select at least one option in each filter.")
    st.stop()

# ------------------------------------------------------------------ KPI row
nps = (data["nps_group"].eq("Promoter").mean() - data["nps_group"].eq("Detractor").mean()) * 100
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Responses", f"{len(data)}")
k2.metric("Avg. minutes searching / week", f"{data['minutes_searching'].mean():.0f}")
k3.metric("Events missed (total)", f"{data['events_missed'].sum()}")
k4.metric("Would use the platform", f"{(data['will_use'] == 'Yes').mean() * 100:.0f}%",
          help="Answered 4 or 5 on 'How likely are you to use one club platform?'")
k5.metric("Net Promoter Score", f"{nps:.0f}",
          help="% promoters (9–10) minus % detractors (0–6), from -100 to +100")

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["① The problem", "② Current tools", "③ Needs", "④ Adoption", "Data"])

# ------------------------------------------------------------------ tab 1: the problem
with tab1:
    st.subheader("How much do people lose with the current tools?")
    by_clubs = (data.groupby("clubs_label")
                    .agg(minutes=("minutes_searching", "mean"),
                         missed=("events_missed", "mean"),
                         people=("role", "count"))
                    .reset_index())

    c1, c2 = st.columns(2)
    fig = px.bar(by_clubs, x="clubs_label", y="minutes", text=by_clubs["minutes"].round(0),
                 title="Minutes per week looking for club info", color_discrete_sequence=[BLUE],
                 hover_data={"people": True, "clubs_label": False})
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_xaxes(title="Number of clubs")
    fig.update_yaxes(title="Minutes / week")
    c1.plotly_chart(style(fig), width="stretch")

    fig = px.bar(by_clubs, x="clubs_label", y="missed", text=by_clubs["missed"].round(1),
                 title="Events missed last semester (found out too late)",
                 color_discrete_sequence=[ORANGE], hover_data={"people": True, "clubs_label": False})
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_xaxes(title="Number of clubs")
    fig.update_yaxes(title="Events missed (average)")
    c2.plotly_chart(style(fig), width="stretch")

    c3, c4 = st.columns(2)
    source = data[data["hear_first"] != "Not specified"]["hear_first"].value_counts().sort_values()
    fig = px.bar(x=source.values, y=source.index, orientation="h", text=source.values,
                 title="Where people hear about club events first", color_discrete_sequence=[BLUE])
    fig.update_traces(textposition="outside", cliponaxis=False,
                      hovertemplate="%{y}: %{x} people<extra></extra>")
    fig.update_xaxes(title="Respondents")
    fig.update_yaxes(title="")
    c3.plotly_chart(style(fig), width="stretch")

    load = data.groupby("group")[["emails_per_week", "whatsapp_groups"]].mean().reindex(
        [g for g in GROUP_ORDER if g in data["group"].unique()]).round(1).reset_index()
    load = load.melt(id_vars="group", var_name="channel", value_name="average")
    load["channel"] = load["channel"].replace({"emails_per_week": "Club emails / week",
                                               "whatsapp_groups": "Club WhatsApp groups"})
    fig = px.bar(load, x="average", y="group", color="channel", barmode="group", orientation="h",
                 text="average", title="Information load per group",
                 color_discrete_sequence=[BLUE, ORANGE])
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_xaxes(title="Average")
    fig.update_yaxes(title="")
    fig.update_layout(legend=dict(orientation="h", y=1.12, x=0))
    c4.plotly_chart(style(fig), width="stretch")

    st.info(f"People in these filters spend on average **{data['minutes_searching'].mean():.0f} minutes a week** "
            f"looking for club information and missed **{data['events_missed'].sum()} events** in total. "
            "The more clubs someone is in, the more time they lose.")

# ------------------------------------------------------------------ tab 2: current tools
with tab2:
    st.subheader("How satisfied are people with the current tools? (0–5)")
    tool_avg = data[list(TOOLS)].mean().rename(TOOLS)
    c1, c2 = st.columns([1, 1])
    fig = avg_bar(tool_avg, "Average satisfaction per tool", BLUE, [0, 5.4])
    fig.add_vline(x=2.5, line_dash="dash", line_color=GRAY,
                  annotation_text="mid-point", annotation_position="top")
    c1.plotly_chart(fig, width="stretch")

    # long format (melt) -> average per tool per group
    long = data.melt(id_vars="group", value_vars=list(TOOLS), var_name="tool", value_name="score")
    long["tool"] = long["tool"].map(TOOLS)
    heat = long.pivot_table(index="group", columns="tool", values="score", aggfunc="mean").reindex(
        [g for g in GROUP_ORDER if g in data["group"].unique()])
    fig = px.imshow(heat.round(2), text_auto=True, aspect="auto", zmin=0, zmax=5,
                    color_continuous_scale=["#e8f1fc", BLUE],
                    title="Satisfaction by group (darker = happier)")
    fig.update_xaxes(title="")
    fig.update_yaxes(title="")
    c2.plotly_chart(style(fig), width="stretch")

    best, worst = tool_avg.idxmax(), tool_avg.idxmin()
    st.info(f"**{best}** is the best-rated tool ({tool_avg.max():.2f}/5) and **{worst}** the worst "
            f"({tool_avg.min():.2f}/5). The official channels are rated below the mid-point.")

# ------------------------------------------------------------------ tab 3: needs
with tab3:
    st.subheader("Which problems hurt most, and which features matter most? (1–5)")
    pain_avg = data[list(PAINS)].mean().rename(PAINS)
    feat_avg = data[list(FEATURES)].mean().rename(FEATURES)
    c1, c2 = st.columns(2)
    c1.plotly_chart(avg_bar(pain_avg, "Pain points (average)", ORANGE, [1, 5.4]),
                    width="stretch")
    c2.plotly_chart(avg_bar(feat_avg, "Feature importance (average)", GREEN, [1, 5.4]),
                    width="stretch")

    st.markdown("##### Feature importance by group")
    feat_group = data.groupby("group")[list(FEATURES)].mean().rename(columns=FEATURES).reindex(
        [g for g in GROUP_ORDER if g in data["group"].unique()]).round(2)
    st.dataframe(feat_group.style.background_gradient(cmap="Greens", axis=None, vmin=1, vmax=5)
                 .format("{:.2f}"), width="stretch")

    st.info(f"Biggest problem: **{pain_avg.idxmax()}** ({pain_avg.max():.2f}). "
            f"Most wanted feature: **{feat_avg.idxmax()}** ({feat_avg.max():.2f}).")

# ------------------------------------------------------------------ tab 4: adoption
with tab4:
    st.subheader("Who would use one platform?")
    present = [g for g in GROUP_ORDER if g in data["group"].unique()]

    c1, c2 = st.columns(2)
    will = (data.groupby("group")["will_use"].apply(lambda s: (s == "Yes").mean() * 100)
                .reindex(present).reset_index(name="pct"))
    fig = px.bar(will, x="pct", y="group", orientation="h", text=will["pct"].round(0).astype(int).astype(str) + "%",
                 title="% likely to use the platform (4 or 5)", color_discrete_sequence=[BLUE])
    fig.update_traces(textposition="outside", cliponaxis=False,
                      hovertemplate="%{y}: %{x:.0f}%<extra></extra>")
    fig.update_xaxes(range=[0, 105], title="% of group")
    fig.update_yaxes(title="")
    c1.plotly_chart(style(fig), width="stretch")

    nps_share = (data.groupby("group")["nps_group"].value_counts(normalize=True)
                     .mul(100).rename("pct").reset_index())
    fig = px.bar(nps_share, x="pct", y="group", color="nps_group", orientation="h",
                 category_orders={"group": present[::-1],
                                  "nps_group": ["Detractor", "Passive", "Promoter"]},
                 color_discrete_map={"Detractor": RED, "Passive": GRAY, "Promoter": BLUE},
                 text=nps_share["pct"].round(0).astype(int).astype(str) + "%",
                 title="Would recommend to a friend (NPS groups)")
    fig.update_traces(textposition="inside", insidetextanchor="middle",
                      hovertemplate="%{y} · %{fullData.name}: %{x:.0f}%<extra></extra>")
    fig.update_xaxes(range=[0, 100], title="% of group")
    fig.update_yaxes(title="")
    fig.update_layout(legend=dict(orientation="h", y=1.12, x=0))
    c2.plotly_chart(style(fig), width="stretch")

    c3, c4 = st.columns(2)
    freq = (data[data["use_frequency"] != "Not specified"]["use_frequency"].value_counts()
                .reindex(["Daily", "Weekly", "Monthly", "Rarely"]).dropna().reset_index())
    freq.columns = ["frequency", "people"]
    fig = px.bar(freq, x="frequency", y="people", text="people",
                 title="If the platform existed, how often would you use it?",
                 color_discrete_sequence=[BLUE])
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_xaxes(title="")
    fig.update_yaxes(title="Respondents")
    c3.plotly_chart(style(fig), width="stretch")

    load_bins = pd.cut(data["info_load"], bins=[-1, 4, 9, 19, 1000],
                       labels=["0–4", "5–9", "10–19", "20+"])
    by_load = (data.groupby(load_bins, observed=True)
                   .agg(likely=("likely_to_use", "mean"), people=("role", "count")).reset_index())
    fig = px.bar(by_load, x="info_load", y="likely", text=by_load["likely"].round(2),
                 title="More club info to handle → more likely to use it",
                 color_discrete_sequence=[GREEN], hover_data={"people": True, "info_load": False})
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_xaxes(title="Club emails per week + WhatsApp groups")
    fig.update_yaxes(title="Likely to use (avg, 1–5)", range=[0, 5.4])
    c4.plotly_chart(style(fig), width="stretch")

    st.info(f"Overall NPS for this selection is **{nps:.0f}**. Club leaders are the most ready to adopt the "
            "platform, so it should launch with them and with the most active members.")

# ------------------------------------------------------------------ tab 5: data
with tab5:
    st.subheader("Cleaned and processed data")
    st.caption("Cleaned in the notebook (Part 1), processed with new columns (Part 2).")
    st.dataframe(data, width="stretch", height=420)
    st.download_button("Download filtered data (CSV)", data.to_csv(index=False).encode("utf-8"),
                       file_name="club_survey_filtered.csv", mime="text/csv")

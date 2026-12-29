import pandas as pd
import plotly.express as px
import streamlit as st
import folium
from folium.plugins import HeatMap, Fullscreen, MarkerCluster
import streamlit.components.v1 as components

# -----------------------------------------------------------------------------
# 1. PAGE CONFIG & CUSTOM CSS
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Crime Intelligence & Hotspot Unit",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .stApp {
        background: radial-gradient(circle at top right, #0f1f3d 0%, #070d19 60%, #050911 100%);
        color: #e5e7eb;
    }
    [data-testid="stSidebar"] {
        background: #0b1324;
        border-right: 1px solid #1e3a5f;
    }
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    .banner {
        background: linear-gradient(120deg, #0b2447 0%, #19376d 60%, #0f1f3d 100%);
        border: 1px solid #264878;
        border-left: 6px solid #d4af37;
        padding: 20px 26px;
        border-radius: 12px;
        margin-bottom: 18px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35);
    }
    .banner h1 {
        margin: 0;
        font-size: 1.75rem;
        font-weight: 800;
        color: #ffffff;
        letter-spacing: 1.5px;
    }
    .banner p {
        margin: 6px 0 0;
        color: #cbd5e1;
        font-size: 0.88rem;
    }
    [data-testid="stMetric"] {
        background: linear-gradient(180deg, #111c33 0%, #0d1629 100%);
        border: 1px solid #1e3a5f;
        border-top: 3px solid #d4af37;
        border-radius: 10px;
        padding: 16px 18px;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.25);
    }
    [data-testid="stMetricLabel"] {
        color: #94a3b8 !important;
        font-size: 0.82rem !important;
        font-weight: 600 !important;
        text-transform: uppercase;
    }
    [data-testid="stMetricValue"] {
        color: #f8fafc !important;
        font-size: 1.45rem !important;
        font-weight: 700 !important;
    }
    .insight-box {
        background: rgba(25, 55, 109, 0.28);
        border: 1px solid #2b4c7e;
        border-left: 4px solid #38bdf8;
        border-radius: 8px;
        padding: 12px 18px;
        margin: 14px 0 20px 0;
        font-size: 0.92rem;
        color: #e2e8f0;
    }
    .insight-box b { color: #facc15; }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #0b1324;
        padding: 6px;
        border-radius: 10px;
        border: 1px solid #1e3a5f;
    }
    .stTabs [data-baseweb="tab"] {
        height: 40px;
        border-radius: 8px;
        color: #94a3b8;
        font-weight: 600;
        padding: 0 18px;
    }
    .stTabs [aria-selected="true"] {
        background-color: #19376d !important;
        color: #ffffff !important;
        border: 1px solid #d4af37 !important;
    }
    .pill {
        display: inline-block;
        padding: 3px 10px;
        border-radius: 12px;
        font-size: 0.78rem;
        font-weight: 700;
        margin-right: 8px;
    }
    .pill-high { background: rgba(239,68,68,0.2); color: #f87171; border: 1px solid #ef4444; }
    .pill-med  { background: rgba(245,158,11,0.2); color: #fbbf24; border: 1px solid #f59e0b; }
    .pill-low  { background: rgba(34,197,94,0.2); color: #4ade80; border: 1px solid #22c55e; }
</style>

<div class="banner">
    <h1>🛡️ CRIME INTELLIGENCE &amp; HOTSPOT UNIT</h1>
    <p>India Focused Command View &nbsp;|&nbsp; No API Key Required &nbsp;|&nbsp; <i>Synthetic Academic Dataset</i></p>
</div>
""", unsafe_allow_html=True)

# India Geographic Bounds
INDIA_SW = [6.0, 68.0]
INDIA_NE = [37.5, 97.5]
INDIA_CENTER = [22.5, 80.5]

CITY_CENTERS = {
    "Delhi": (28.6139, 77.2090, 11),
    "Mumbai": (19.0760, 72.8777, 11),
    "Bengaluru": (12.9716, 77.5946, 11),
    "Chennai": (13.0827, 80.2707, 11),
    "Kolkata": (22.5726, 88.3639, 11),
    "Hyderabad": (17.3850, 78.4867, 11),
    "Pune": (18.5204, 73.8567, 11),
    "Ahmedabad": (23.0225, 72.5714, 11),
    "Jaipur": (26.9124, 75.7873, 11),
    "Lucknow": (26.8467, 80.9462, 11),
}

# -----------------------------------------------------------------------------
# 2. DATA LOADING & HELPERS
# -----------------------------------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("india_crime_synthetic_3000.csv", parse_dates=["date"])
    if "day_of_week" not in df.columns:
        df["day_of_week"] = df["date"].dt.day_name()
    if "year" not in df.columns:
        df["year"] = df["date"].dt.year
    if "hour" not in df.columns and "time" in df.columns:
        df["hour"] = pd.to_datetime(df["time"], errors="coerce").dt.hour.fillna(0).astype(int)
    df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")
    df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")
    df = df.dropna(subset=["latitude", "longitude"])
    return df

def safe_mode(series):
    m = series.mode()
    return m.iloc[0] if not m.empty else "N/A"

def style_fig(fig, height=360):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111c33",
        plot_bgcolor="#111c33",
        font=dict(color="#e2e8f0", size=12),
        title=dict(font=dict(size=15, color="#f8fafc")),
        margin=dict(l=14, r=14, t=48, b=14),
        height=height,
    )
    fig.update_xaxes(showgrid=True, gridcolor="rgba(148,163,184,0.12)")
    fig.update_yaxes(showgrid=True, gridcolor="rgba(148,163,184,0.12)")
    return fig

def render_plotly(fig):
    try:
        st.plotly_chart(fig, width="stretch")
    except TypeError:
        st.plotly_chart(fig, use_container_width=True)

def render_df(data, hide_index=True, column_config=None):
    kwargs = {"hide_index": hide_index}
    if column_config is not None:
        kwargs["column_config"] = column_config
    try:
        st.dataframe(data, width="stretch", **kwargs)
    except TypeError:
        st.dataframe(data, use_container_width=True, **kwargs)

df = load_data()

# -----------------------------------------------------------------------------
# 3. SIDEBAR CONTROLS
# -----------------------------------------------------------------------------
st.sidebar.markdown("## 🎛️ Control Panel")
city = st.sidebar.selectbox(
    "Jurisdiction (City)",
    ["All India"] + sorted(df["city"].dropna().unique().tolist())
)

years_avail = sorted(df["year"].dropna().unique().tolist())
years = st.sidebar.multiselect("Year", years_avail, default=years_avail)

cats = st.sidebar.multiselect(
    "Crime Category",
    sorted(df["crime_category"].dropna().unique().tolist())
)

area_types = []
if "area_type" in df.columns:
    area_types = st.sidebar.multiselect(
        "Area Type",
        sorted(df["area_type"].dropna().unique().tolist())
    )

start_hr, end_hr = st.sidebar.slider("Time Window (24-Hour)", 0, 23, (0, 23))

st.sidebar.markdown("---")
st.sidebar.markdown("### 🗺️ India Map Settings")
map_style = st.sidebar.radio(
    "Map Tiles (No API Key)",
    ["Clean Street (Esri)", "Topo / Terrain (Esri)", "Satellite (Esri)"],
    index=0
)
india_only_coords = st.sidebar.checkbox("Keep Points Inside India Bounds", value=True)
lock_india_view = st.sidebar.checkbox("Lock Pan/Zoom to India", value=True)
show_heatmap = st.sidebar.checkbox("Density Heatmap", value=True)
show_clusters = st.sidebar.checkbox("Incident Clusters", value=False)
show_zones = st.sidebar.checkbox("Zone Risk Markers", value=True)

# Filter Data
d = df[df["year"].isin(years) & df["hour"].between(start_hr, end_hr)].copy()
if city != "All India":
    d = d[d["city"] == city]
if cats:
    d = d[d["crime_category"].isin(cats)]
if area_types and "area_type" in d.columns:
    d = d[d["area_type"].isin(area_types)]
if india_only_coords:
    d = d[
        d["latitude"].between(INDIA_SW[0], INDIA_NE[0]) &
        d["longitude"].between(INDIA_SW[1], INDIA_NE[1])
    ]

if d.empty:
    st.warning("⚠️ Is filter combination par koi record nahi mila. Filters broad karein.")
    st.stop()

st.sidebar.markdown("---")
st.sidebar.info(f"**Active Records:** {len(d):,} / {len(df):,}")

# -----------------------------------------------------------------------------
# 4. KPI METRICS & TACTICAL SUMMARY
# -----------------------------------------------------------------------------
night_rate = ((d["hour"] >= 20) | (d["hour"] < 5)).mean()
top_offence = safe_mode(d["crime_type"])
top_zone = safe_mode(d["area"])
peak_hour = int(safe_mode(d["hour"]))
peak_label = f"{peak_hour:02d}:00 - {(peak_hour + 1) % 24:02d}:00"

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Incidents", f"{len(d):,}", f"{len(d)/len(df):.1%}")
k2.metric("Top Offence", top_offence)
k3.metric("Priority Zone", top_zone)
k4.metric("Night Share", f"{night_rate:.1%}")
k5.metric("Peak Hour", peak_label)

st.markdown(f"""
<div class="insight-box">
    📌 <b>Tactical Brief ({city}):</b> Highest activity <b>{top_zone}</b> mein hai, dominant offence <b>{top_offence}</b> hai,
    aur peak window <b>{peak_label}</b> (Night share: <b>{night_rate:.1%}</b>).
</div>
""", unsafe_allow_html=True)

# Zone Aggregation
zones = (
    d.groupby("area", as_index=False)
    .agg(
        city=("city", "first"),
        incidents=("incident_id", "size"),
        main_offence=("crime_type", safe_mode),
        main_category=("crime_category", safe_mode),
        peak_hour=("hour", lambda s: int(safe_mode(s))),
        night_pct=("hour", lambda s: round(((s >= 20) | (s < 5)).mean() * 100, 1)),
        lat=("latitude", "mean"),
        lon=("longitude", "mean"),
    )
    .sort_values("incidents", ascending=False)
)
rank = zones["incidents"].rank(pct=True)
zones["priority"] = ["HIGH" if r > 0.8 else "MEDIUM" if r > 0.5 else "LOW" for r in rank]

# -----------------------------------------------------------------------------
# 5. TABS
# -----------------------------------------------------------------------------
t1, t2, t3, t4 = st.tabs([
    "🗺️ India Hotspot Map",
    "📊 Crime Analytics",
    "🎯 Zone Priority",
    "📋 Incident Log"
])

# === TAB 1: INDIA MAP ===
with t1:
    if map_style == "Satellite (Esri)":
        tile_url = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
        tile_attr = "Tiles &copy; Esri"
    elif map_style == "Topo / Terrain (Esri)":
        tile_url = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{z}/{y}/{x}"
        tile_attr = "Tiles &copy; Esri"
    else:
        tile_url = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}"
        tile_attr = "Tiles &copy; Esri"

    if city in CITY_CENTERS:
        center_lat, center_lon, zoom_lvl = CITY_CENTERS[city]
    elif city == "All India":
        center_lat, center_lon, zoom_lvl = INDIA_CENTER[0], INDIA_CENTER[1], 5
    else:
        center_lat, center_lon, zoom_lvl = float(d["latitude"].mean()), float(d["longitude"].mean()), 10

    map_kwargs = {
        "location": [center_lat, center_lon],
        "zoom_start": zoom_lvl,
        "tiles": tile_url,
        "attr": tile_attr,
        "min_zoom": 4,
        "max_zoom": 18,
        "control_scale": True,
    }
    if lock_india_view:
        map_kwargs["max_bounds"] = True
        map_kwargs["min_lat"] = INDIA_SW[0]
        map_kwargs["max_lat"] = INDIA_NE[0]
        map_kwargs["min_lon"] = INDIA_SW[1]
        map_kwargs["max_lon"] = INDIA_NE[1]

    m = folium.Map(**map_kwargs)

    # Subtle India bounding outline
    folium.Rectangle(
        bounds=[INDIA_SW, INDIA_NE],
        color="#d4af37",
        weight=1.5,
        fill=False,
        dash_array="6, 6",
        tooltip="India Focus Boundary"
    ).add_to(m)

    if show_heatmap:
        HeatMap(
            d[["latitude", "longitude"]].values.tolist(),
            radius=16,
            blur=20,
            min_opacity=0.35
        ).add_to(m)

    if show_clusters:
        cluster = MarkerCluster(name="Incidents").add_to(m)
        for _, row in d.head(600).iterrows():
            folium.CircleMarker(
                location=[row["latitude"], row["longitude"]],
                radius=4,
                color="#0284c7",
                fill=True,
                fill_opacity=0.75,
                tooltip=f"{row['crime_type']} | {row['area']} ({row['hour']:02d}:00)"
            ).add_to(cluster)

    if show_zones:
        colors = {"HIGH": "#dc2626", "MEDIUM": "#d97706", "LOW": "#16a34a"}
        for _, z in zones.iterrows():
            popup_html = f"""
            <div style="font-family:sans-serif; width:205px; line-height:1.45;">
                <h4 style="margin:0 0 6px 0; color:#0f172a;">{z['area']} ({z['city']})</h4>
                <b>Priority:</b> <span style="color:{colors[z['priority']]}; font-weight:bold;">{z['priority']}</span><br>
                <b>Incidents:</b> {z['incidents']}<br>
                <b>Top Offence:</b> {z['main_offence']}<br>
                <b>Peak Hour:</b> {z['peak_hour']:02d}:00<br>
                <b>Night Share:</b> {z['night_pct']}%
            </div>
            """
            folium.CircleMarker(
                location=[z["lat"], z["lon"]],
                radius=6 + min(z["incidents"] / 15, 8),
                color="#0f172a",
                weight=1.5,
                fill=True,
                fill_color=colors[z["priority"]],
                fill_opacity=0.85,
                popup=folium.Popup(popup_html, max_width=240),
                tooltip=f"{z['area']} | {z['incidents']} incidents | {z['priority']}"
            ).add_to(m)

    Fullscreen().add_to(m)
    components.html(m.get_root().render(), height=560, scrolling=False)

    st.markdown("""
    <div style="margin-top:8px;">
        <span class="pill pill-high">● HIGH (Top 20%)</span>
        <span class="pill pill-med">● MEDIUM (50–80%)</span>
        <span class="pill pill-low">● LOW (Bottom 50%)</span>
    </div>
    """, unsafe_allow_html=True)

# === TAB 2: CRIME ANALYTICS ===
with t2:
    c1, c2 = st.columns(2)
    top_types = d["crime_type"].value_counts().head(10).sort_values()
    fig_top = px.bar(
        x=top_types.values, y=top_types.index, orientation="h",
        title="Top 10 Offences", labels={"x": "Incidents", "y": ""},
        color=top_types.values, color_continuous_scale="YlOrRd"
    )
    fig_top.update_layout(coloraxis_showscale=False)
    with c1:
        render_plotly(style_fig(fig_top))

    fig_cat = px.pie(
        d, names="crime_category", hole=0.55,
        title="Crime Category Share",
        color_discrete_sequence=px.colors.qualitative.Bold
    )
    fig_cat.update_traces(textposition="inside", textinfo="percent+label")
    with c2:
        render_plotly(style_fig(fig_cat))

    c3, c4 = st.columns(2)
    monthly = d.groupby(d["date"].dt.to_period("M").astype(str)).size()
    fig_month = px.area(
        x=monthly.index, y=monthly.values,
        title="Monthly Incident Trend", labels={"x": "Month", "y": "Incidents"},
        color_discrete_sequence=["#38bdf8"]
    )
    with c3:
        render_plotly(style_fig(fig_month))

    hourly = d.groupby("hour").size().reindex(range(24), fill_value=0)
    fig_hour = px.bar(
        x=hourly.index, y=hourly.values,
        title="24-Hour Risk Profile", labels={"x": "Hour", "y": "Incidents"},
        color=hourly.values, color_continuous_scale="Reds"
    )
    fig_hour.update_layout(coloraxis_showscale=False)
    with c4:
        render_plotly(style_fig(fig_hour))

    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    grid = pd.crosstab(d["day_of_week"], d["hour"]).reindex(index=order, fill_value=0)
    fig_heat = px.imshow(
        grid, aspect="auto", color_continuous_scale="Reds",
        title="Day vs Hour Activity Matrix"
    )
    render_plotly(style_fig(fig_heat, height=340))

# === TAB 3: ZONE PRIORITY ===
with t3:
    prio_filter = st.multiselect(
        "Filter by Priority Level",
        ["HIGH", "MEDIUM", "LOW"],
        default=["HIGH", "MEDIUM", "LOW"]
    )
    z_table = zones[zones["priority"].isin(prio_filter)].drop(columns=["lat", "lon"]).copy()
    z_table = z_table.rename(columns={
        "area": "Zone / Area", "city": "City", "incidents": "Incidents",
        "main_offence": "Top Offence", "main_category": "Category",
        "peak_hour": "Peak Hour (24h)", "night_pct": "Night Crime (%)",
        "priority": "Priority"
    })

    def highlight_priority(val):
        if val == "HIGH":
            return "background-color: rgba(239,68,68,0.25); color: #fca5a5; font-weight: bold;"
        elif val == "MEDIUM":
            return "background-color: rgba(245,158,11,0.22); color: #fde68a; font-weight: bold;"
        return "background-color: rgba(34,197,94,0.2); color: #86efac; font-weight: bold;"

    styled_zones = (
        z_table.style.map(highlight_priority, subset=["Priority"])
        if hasattr(z_table.style, "map")
        else z_table.style.applymap(highlight_priority, subset=["Priority"])
    )
    render_df(styled_zones, hide_index=True)
    st.download_button(
        "⬇️ Download Zone Priority Report (CSV)",
        z_table.to_csv(index=False).encode("utf-8"),
        file_name=f"zone_priority_{city.lower().replace(' ', '_')}.csv",
        mime="text/csv"
    )

# === TAB 4: INCIDENT LOG ===
with t4:
    search_q = st.text_input("🔍 Search records (ID, Area, City, Crime Type)")
    log = d.sort_values(["date", "time"], ascending=False).copy()
    if search_q:
        q = search_q.strip().lower()
        mask = (
            log["incident_id"].astype(str).str.lower().str.contains(q, na=False) |
            log["area"].astype(str).str.lower().str.contains(q, na=False) |
            log["city"].astype(str).str.lower().str.contains(q, na=False) |
            log["crime_type"].astype(str).str.lower().str.contains(q, na=False)
        )
        log = log[mask]

    cols_to_show = [
        c for c in ["incident_id", "date", "time", "city", "area", "area_type", "crime_category", "crime_type"]
        if c in log.columns
    ]
    render_df(
        log[cols_to_show],
        hide_index=True,
        column_config={"date": st.column_config.DateColumn("Date", format="YYYY-MM-DD")}
    )
    st.download_button(
        "⬇️ Download Filtered Incident Log (CSV)",
        log[cols_to_show].to_csv(index=False).encode("utf-8"),
        file_name="filtered_incident_log.csv",
        mime="text/csv"
    )
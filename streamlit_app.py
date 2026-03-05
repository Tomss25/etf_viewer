"""ETF Screener Pro — Streamlit Cloud"""
import io
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from data_loader import load_etf_data, get_dashboard_stats

# ── Config ───────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ETF Screener Pro",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ──────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
section[data-testid="stSidebar"] {
    background: linear-gradient(135deg, #0a1628 0%, #0f1f3d 100%);
    border-right: 2px solid #3b82f6;
}
section[data-testid="stSidebar"] * { color: #cbd5e1 !important; }
section[data-testid="stSidebar"] .stRadio label { font-size: 0.9rem; padding: 0.3rem 0; }
section[data-testid="stSidebar"] hr { border-color: #1e3a5f; }
section[data-testid="stSidebar"] .stFileUploader label { color: #94a3b8 !important; }
.brand { color: white !important; font-size: 1.15rem; font-weight: 700; letter-spacing: 0.3px; }
.subtitle { color: #94a3b8; font-size: 0.82rem; }
.page-title { font-size: 1.4rem; font-weight: 700; color: #0a1628; margin: 0; }
.kpi-card {
    background: white; border: 1px solid #e2e8f0;
    border-left: 3px solid #3b82f6; border-radius: 8px;
    padding: 1rem 1.25rem; margin-bottom: 0.25rem;
}
.kpi-card.green  { border-left-color: #10b981; }
.kpi-card.red    { border-left-color: #ef4444; }
.kpi-card.amber  { border-left-color: #f59e0b; }
.kpi-label { font-size: 0.72rem; font-weight: 600; text-transform: uppercase;
             letter-spacing: 0.5px; color: #94a3b8; margin-bottom: 0.25rem; }
.kpi-value { font-size: 1.75rem; font-weight: 700; color: #0a1628; font-family: monospace; }
.kpi-sub   { font-size: 0.8rem; color: #64748b; margin-top: 0.1rem; }
.section-header {
    font-size: 0.8rem; font-weight: 600; text-transform: uppercase;
    letter-spacing: 0.5px; color: #64748b;
    border-bottom: 1px solid #e2e8f0; padding-bottom: 0.4rem; margin-bottom: 0.5rem;
}
</style>
""", unsafe_allow_html=True)

# ── Session state ─────────────────────────────────────────────────────────────
for k, v in [("selected_isin", None), ("page", "Dashboard")]:
    if k not in st.session_state:
        st.session_state[k] = v

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="brand">📈 ETF Screener Pro</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Modello di Scoring Proprietario<br>Borsa Italiana</div>',
                unsafe_allow_html=True)
    st.markdown("---")
    uploaded = st.file_uploader("Carica modello Excel (.xlsx)", type=["xlsx"])
    st.markdown("---")
    if uploaded:
        page = st.radio("Navigazione", ["Dashboard", "Screener", "Confronta ETF", "Dettaglio ETF"],
                        label_visibility="collapsed")
    else:
        st.info("Carica il file Excel del modello ETF per iniziare")
        page = None

if uploaded is None:
    st.markdown("## ETF Screener Pro")
    st.markdown("Carica il file **ETF model OTTIMIZZATO_.xlsx** dalla barra laterale per iniziare.")
    st.stop()

# ── Data loading ──────────────────────────────────────────────────────────────
@st.cache_data(show_spinner=False)
def load_data(file_bytes: bytes):
    return load_etf_data(io.BytesIO(file_bytes))

with st.spinner("Caricamento dati in corso..."):
    data = load_data(uploaded.getvalue())

df = data["master"]
stats = get_dashboard_stats(df)
CATEGORIES = sorted(df["CATEGORIA"].dropna().unique().tolist())
ASSET_CLASSES = sorted(df["ASSET_CLASS"].dropna().unique().tolist())

PALETTE = ["#3b82f6", "#ef4444", "#10b981", "#f59e0b", "#8b5cf6", "#14b8a6", "#6366f1", "#22d3ee"]

# ── Helpers ───────────────────────────────────────────────────────────────────
def fmt(v, dec=2, suffix=""):
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return "—"
    return f"{float(v):.{dec}f}{suffix}"

def kpi_card(label, value, sub="", css_class=""):
    st.markdown(f"""
    <div class="kpi-card {css_class}">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-sub">{sub}</div>
    </div>""", unsafe_allow_html=True)

def score_style(v):
    if pd.isna(v): return ""
    if v >= 8:  return "background-color:#ecfdf5;color:#065f46;font-weight:600"
    if v >= 6:  return "background-color:#eff6ff;color:#1e40af;font-weight:600"
    if v >= 4:  return "background-color:#fffbeb;color:#92400e;font-weight:600"
    return "background-color:#fef2f2;color:#991b1b;font-weight:600"

def plotly_base():
    return dict(
        plot_bgcolor="white", paper_bgcolor="white",
        margin=dict(l=0, r=0, t=40, b=0),
        font=dict(family="DM Sans, sans-serif", size=12, color="#64748b"),
    )

# ── DASHBOARD ─────────────────────────────────────────────────────────────────
def render_dashboard():
    st.markdown('<div class="page-title">Dashboard</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="subtitle">Panoramica aggregata su {stats["total_etf"]} ETF analizzati — Borsa Italiana</div>',
                unsafe_allow_html=True)
    st.markdown("")

    # KPI row
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi_card("ETF Analizzati", stats["total_etf"], f'{stats["total_categories"]} categorie')
    with c2:
        kpi_card("Score Medio", f'{stats["avg_score"]:.2f}', f'Mediana: {stats["median_score"]:.2f}', "green")
    with c3:
        n_exc = stats["band_counts"].get("Eccellente", 0)
        kpi_card("Eccellenti (≥8)", n_exc, f'{n_exc/stats["total_etf"]*100:.1f}% del totale', "green")
    with c4:
        n_deb = stats["band_counts"].get("Debole", 0)
        kpi_card("Deboli (<4)", n_deb, f'{n_deb/stats["total_etf"]*100:.1f}% del totale', "red")

    st.markdown("")

    # Charts row 1
    c1, c2, c3 = st.columns(3)

    with c1:
        sd = stats["score_distribution"]
        fig = go.Figure(go.Bar(
            x=[d["range"] for d in sd],
            y=[d["count"] for d in sd],
            marker_color=["#ef4444", "#f59e0b", "#3b82f6", "#22d3ee", "#10b981"],
            marker_line_width=0,
        ))
        fig.update_layout(title="Distribuzione Score Finale", height=300, showlegend=False,
                          yaxis=dict(gridcolor="#f1f5f9"), xaxis=dict(showgrid=False), **plotly_base())
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        ad = sorted(stats["asset_distribution"], key=lambda x: x["count"], reverse=True)
        fig = go.Figure(go.Pie(
            labels=[d["ASSET_CLASS"] for d in ad],
            values=[d["count"] for d in ad],
            hole=0.55,
            marker_colors=PALETTE[:len(ad)],
        ))
        fig.update_layout(title="ETF per Asset Class", height=300,
                          legend=dict(font=dict(size=11), orientation="v"),
                          margin=dict(l=0, r=0, t=40, b=0), paper_bgcolor="white")
        st.plotly_chart(fig, use_container_width=True)

    with c3:
        fig = go.Figure(go.Bar(
            y=[d["ASSET_CLASS"] for d in ad],
            x=[round(d["avg_score"], 2) if d["avg_score"] else 0 for d in ad],
            orientation="h",
            marker_color=PALETTE[:len(ad)],
            marker_line_width=0,
        ))
        fig.update_layout(title="Score Medio per Asset Class", height=300, showlegend=False,
                          xaxis=dict(range=[0, 10], gridcolor="#f1f5f9"),
                          yaxis=dict(showgrid=False, tickfont=dict(size=10)), **plotly_base())
        st.plotly_chart(fig, use_container_width=True)

    # Top 10 table
    st.markdown('<div class="section-header">Top 10 ETF — Score più alto</div>', unsafe_allow_html=True)
    top10 = pd.DataFrame(stats["top10"])
    if not top10.empty:
        disp = top10[["ISIN", "NOME", "CATEGORIA", "SCORE_FINALE", "SCORE_GLOBALE",
                      "SCORE_CATEGORIA", "TER", "AUM_MLN"]].copy()
        disp.columns = ["ISIN", "Nome", "Categoria", "Score", "Sc.Globale", "Sc.Cat.", "TER%", "AUM M€"]
        disp.index = range(1, len(disp) + 1)
        styled = (disp.style
                  .map(score_style, subset=["Score"])
                  .format({"Score": "{:.2f}", "Sc.Globale": "{:.2f}",
                           "Sc.Cat.": lambda v: f"{v:.2f}" if pd.notna(v) else "—",
                           "TER%": lambda v: f"{v:.2f}" if pd.notna(v) else "—",
                           "AUM M€": lambda v: f"{v:.1f}" if pd.notna(v) else "—"}))
        st.dataframe(styled, use_container_width=True, height=400)

    st.markdown("")

    # Top categories charts
    c1, c2 = st.columns(2)
    with c1:
        tc = stats["top_categories"]
        fig = go.Figure(go.Bar(
            y=[d["categoria"][:35] + "…" if len(d["categoria"]) > 35 else d["categoria"] for d in tc],
            x=[d["count"] for d in tc],
            orientation="h", marker_color="#3b82f6", marker_line_width=0,
        ))
        fig.update_layout(title="Top 15 Categorie — Per numero ETF", height=400, showlegend=False,
                          xaxis=dict(gridcolor="#f1f5f9"),
                          yaxis=dict(showgrid=False, tickfont=dict(size=10), autorange="reversed"),
                          **plotly_base())
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        cs = stats["category_avg_scores"]
        fig = go.Figure(go.Bar(
            y=[d["categoria"][:35] + "…" if len(d["categoria"]) > 35 else d["categoria"] for d in cs],
            x=[round(d["avg_score"], 2) for d in cs],
            orientation="h", marker_color="#10b981", marker_line_width=0,
        ))
        fig.update_layout(title="Top 15 Categorie — Score medio più alto (min. 3 ETF)", height=400,
                          showlegend=False,
                          xaxis=dict(range=[0, 10], gridcolor="#f1f5f9"),
                          yaxis=dict(showgrid=False, tickfont=dict(size=10), autorange="reversed"),
                          **plotly_base())
        st.plotly_chart(fig, use_container_width=True)


# ── SCREENER ──────────────────────────────────────────────────────────────────
def render_screener():
    st.markdown('<div class="page-title">Screener ETF</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Filtra, ordina e seleziona ETF</div>', unsafe_allow_html=True)
    st.markdown("")

    with st.container():
        c1, c2, c3, c4, c5, c6, c7 = st.columns([1.5, 2.5, 1.2, 1, 1, 1, 2])
        with c1:
            flt_asset = st.selectbox("Asset Class", ["Tutte"] + ASSET_CLASSES)
        with c2:
            flt_cat = st.selectbox("Categoria", ["Tutte"] + CATEGORIES)
        with c3:
            flt_band = st.selectbox("Rating", ["Tutti", "Eccellente", "Buono", "Sufficiente", "Debole"])
        with c4:
            flt_smin = st.number_input("Score Min", 0.0, 10.0, 0.0, 0.5)
        with c5:
            flt_smax = st.number_input("Score Max", 0.0, 10.0, 10.0, 0.5)
        with c6:
            flt_ter = st.number_input("TER Max%", 0.0, 5.0, 5.0, 0.05)
        with c7:
            flt_search = st.text_input("Cerca ISIN / Nome")

    # Apply filters
    flt = df.copy()
    if flt_asset != "Tutte":
        flt = flt[flt["ASSET_CLASS"] == flt_asset]
    if flt_cat != "Tutte":
        flt = flt[flt["CATEGORIA"] == flt_cat]
    if flt_band != "Tutti":
        flt = flt[flt["SCORE_BAND"] == flt_band]
    flt = flt[(flt["SCORE_FINALE"] >= flt_smin) & (flt["SCORE_FINALE"] <= flt_smax)]
    flt = flt[flt["TER"] <= flt_ter]
    if flt_search.strip():
        q = flt_search.strip()
        mask = (flt["NOME"].str.contains(q, case=False, na=False) |
                flt["ISIN"].str.contains(q, case=False, na=False) |
                flt["CATEGORIA"].str.contains(q, case=False, na=False))
        flt = flt[mask]
    flt = flt.sort_values("SCORE_FINALE", ascending=False)

    st.markdown(f"**{len(flt)} ETF trovati**")

    cols_in  = ["ISIN", "NOME", "CATEGORIA", "ASSET_CLASS", "SCORE_FINALE", "SCORE_BAND",
                "SCORE_GLOBALE", "SCORE_CATEGORIA", "TER", "AUM_MLN", "SPREAD", "TRACKING_DIFF"]
    cols_out = ["ISIN", "Nome", "Categoria", "Asset", "Score", "Rating",
                "Sc.Glob", "Sc.Cat", "TER%", "AUM M€", "Spread", "TD"]
    disp = flt[cols_in].copy()
    disp.columns = cols_out
    disp = disp.reset_index(drop=True)

    styled = (disp.style
              .map(score_style, subset=["Score"])
              .format({
                  "Score":   lambda v: f"{v:.2f}" if pd.notna(v) else "—",
                  "Sc.Glob": lambda v: f"{v:.2f}" if pd.notna(v) else "—",
                  "Sc.Cat":  lambda v: f"{v:.2f}" if pd.notna(v) else "—",
                  "TER%":    lambda v: f"{v:.2f}" if pd.notna(v) else "—",
                  "AUM M€":  lambda v: f"{v:.1f}" if pd.notna(v) else "—",
                  "Spread":  lambda v: f"{v:.4f}" if pd.notna(v) else "—",
                  "TD":      lambda v: f"{v:.4f}" if pd.notna(v) else "—",
              }))
    st.dataframe(styled, use_container_width=True, height=520)

    # ETF detail selection
    if not flt.empty:
        st.markdown("---")
        st.markdown('<div class="section-header">Dettaglio ETF</div>', unsafe_allow_html=True)
        labels = [f"{row.ISIN} — {row.NOME[:60]}" for row in flt[["ISIN", "NOME"]].itertuples()]
        sel = st.selectbox("Seleziona un ETF dalla lista filtrata", ["—"] + labels)
        if sel != "—":
            isin = sel.split(" — ")[0]
            st.session_state.selected_isin = isin
            render_etf_detail(isin)


# ── ETF DETAIL ────────────────────────────────────────────────────────────────
def render_etf_detail(isin: str):
    row = df[df["ISIN"] == isin]
    if row.empty:
        st.error(f"ETF {isin} non trovato")
        return
    e = row.iloc[0]

    st.markdown(f"### {e['NOME']}")
    st.markdown(f"`{e['ISIN']}` &nbsp;|&nbsp; **{e['CATEGORIA']}** &nbsp;|&nbsp; {e['ASSET_CLASS']}")
    st.markdown("")

    # KPI
    score = e["SCORE_FINALE"]
    score_css = "green" if (pd.notna(score) and score >= 8) else "amber" if (pd.notna(score) and score >= 4) else "red"
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1: kpi_card("Score Finale",    fmt(score),           e.get("SCORE_BAND", ""), score_css)
    with c2: kpi_card("Score Globale",   fmt(e.get("SCORE_GLOBALE")))
    with c3: kpi_card("Score Categoria", fmt(e.get("SCORE_CATEGORIA")),
                      f"su {e['N_ETF_CATEGORIA']} ETF")
    with c4: kpi_card("TER",   fmt(e.get("TER"),    2, "%"), "", "amber")
    with c5: kpi_card("AUM",   fmt(e.get("AUM_MLN"), 1, "M"))
    with c6: kpi_card("Spread", fmt(e.get("SPREAD"), 4))

    st.markdown("")
    c1, c2 = st.columns([1, 1.5])

    with c1:
        radar_labels = ["Track.Diff.", "TE 1Y", "TE 3Y", "Spread", "Replica", "AUM", "Commissioni"]
        radar_keys   = ["P_TD", "P_TE_1Y", "P_TE_3Y", "P_SPREAD", "P_REPLICA", "P_AUM", "P_COMM"]
        vals = [float(e.get(k, 0)) if pd.notna(e.get(k)) else 0 for k in radar_keys]
        fig = go.Figure(go.Scatterpolar(
            r=vals + [vals[0]], theta=radar_labels + [radar_labels[0]],
            fill="toself",
            fillcolor="rgba(59,130,246,0.15)",
            line=dict(color="#3b82f6", width=2),
            marker=dict(size=5, color="#3b82f6"),
        ))
        fig.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 10], tickfont=dict(size=9)),
                       angularaxis=dict(tickfont=dict(size=10))),
            showlegend=False, height=340,
            margin=dict(l=40, r=40, t=20, b=20), paper_bgcolor="white",
            title="Punteggi per Parametro",
        )
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.markdown('<div class="section-header">Dettagli e Metriche</div>', unsafe_allow_html=True)
        details = {
            "ISIN":               e["ISIN"],
            "Categoria":          e["CATEGORIA"],
            "Asset Class":        e["ASSET_CLASS"],
            "Distribuzione":      e.get("DISTRIBUZIONE") or "—",
            "Replica":            e.get("REPLICA_METHOD") or "—",
            "Tracking Difference": fmt(e.get("TRACKING_DIFF"), 6),
            "Tracking Error 1Y":  fmt(e.get("TE_1Y"), 6),
            "Tracking Error 3Y":  fmt(e.get("TE_3Y"), 6),
            "TER":                fmt(e.get("TER"), 2, "%"),
            "Spread Medio":       fmt(e.get("SPREAD"), 4),
            "AUM":                fmt(e.get("AUM_MLN"), 1, " M€"),
            "— Punteggi Scoring Model (0-10) —": "",
            "P. Tracking Diff.":  fmt(e.get("P_TD"), 1),
            "P. Tracking Error":  fmt(e.get("P_TE"), 1),
            "P. TE 1Y":           fmt(e.get("P_TE_1Y"), 1),
            "P. TE 3Y":           fmt(e.get("P_TE_3Y"), 1),
            "P. Spread":          fmt(e.get("P_SPREAD"), 1),
            "P. Replica":         fmt(e.get("P_REPLICA"), 1),
            "P. AUM":             fmt(e.get("P_AUM"), 1),
            "P. Commissioni":     fmt(e.get("P_COMM"), 1),
        }
        detail_df = pd.DataFrame(details.items(), columns=["Parametro", "Valore"])
        detail_df = detail_df.set_index("Parametro")
        st.dataframe(detail_df, use_container_width=True, height=340)

    # Peers
    cat = e["CATEGORIA"]
    peers = (df[df["CATEGORIA"] == cat]
             .nlargest(10, "SCORE_FINALE")[["ISIN", "NOME", "SCORE_FINALE", "TER", "AUM_MLN"]]
             .copy())
    peers.columns = ["ISIN", "Nome", "Score", "TER%", "AUM M€"]
    peers.index = range(1, len(peers) + 1)

    st.markdown(f'<div class="section-header">Top 10 nella stessa Categoria: {cat}</div>',
                unsafe_allow_html=True)

    def hl_current(row):
        return ["background-color:#eff6ff"] * len(row) if row["ISIN"] == isin else [""] * len(row)

    styled_peers = (peers.style
                    .apply(hl_current, axis=1)
                    .map(score_style, subset=["Score"])
                    .format({
                        "Score": lambda v: f"{v:.2f}" if pd.notna(v) else "—",
                        "TER%":  lambda v: f"{v:.2f}" if pd.notna(v) else "—",
                        "AUM M€": lambda v: f"{v:.1f}" if pd.notna(v) else "—",
                    }))
    st.dataframe(styled_peers, use_container_width=True)


# ── CONFRONTA ─────────────────────────────────────────────────────────────────
def render_compare():
    st.markdown('<div class="page-title">Confronta ETF</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Analisi side-by-side dei punteggi per parametro</div>',
                unsafe_allow_html=True)
    st.markdown("")

    all_labels = [f"{row.ISIN} — {row.NOME[:70]}" for row in df[["ISIN", "NOME"]].itertuples()]
    selected = st.multiselect(
        "Cerca e seleziona ETF da confrontare (min. 2, max. 6 — digita per filtrare)",
        all_labels, max_selections=6,
    )

    if len(selected) < 2:
        st.info("Seleziona almeno 2 ETF per avviare il confronto")
        return

    isins = [s.split(" — ")[0] for s in selected]
    etfs = df[df["ISIN"].isin(isins)].set_index("ISIN").loc[isins].reset_index()

    radar_labels = ["Track.Diff.", "TE 1Y", "TE 3Y", "Spread", "Replica", "AUM", "Commissioni"]
    radar_keys   = ["P_TD", "P_TE_1Y", "P_TE_3Y", "P_SPREAD", "P_REPLICA", "P_AUM", "P_COMM"]

    c1, c2 = st.columns(2)

    with c1:
        fig = go.Figure()
        for i, (_, e) in enumerate(etfs.iterrows()):
            vals = [float(e.get(k, 0)) if pd.notna(e.get(k)) else 0 for k in radar_keys]
            col  = PALETTE[i % len(PALETTE)]
            nome = (e["NOME"][:30] + "…") if len(e["NOME"]) > 30 else e["NOME"]
            # hex to rgba for fill
            r, g, b = int(col[1:3], 16), int(col[3:5], 16), int(col[5:7], 16)
            fig.add_trace(go.Scatterpolar(
                r=vals + [vals[0]], theta=radar_labels + [radar_labels[0]],
                fill="toself",
                fillcolor=f"rgba({r},{g},{b},0.12)",
                line=dict(color=col, width=2),
                marker=dict(size=4, color=col),
                name=nome,
            ))
        fig.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 10], tickfont=dict(size=9))),
            showlegend=True, height=400,
            legend=dict(font=dict(size=10), orientation="h", y=-0.18),
            margin=dict(l=40, r=40, t=40, b=60),
            title="Radar — Punteggi per Parametro", paper_bgcolor="white",
        )
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        fig = go.Figure()
        bar_labels = ["Score Finale", "Score Globale", "Score Categoria"]
        bar_keys   = ["SCORE_FINALE", "SCORE_GLOBALE", "SCORE_CATEGORIA"]
        for i, (_, e) in enumerate(etfs.iterrows()):
            nome = (e["NOME"][:25] + "…") if len(e["NOME"]) > 25 else e["NOME"]
            fig.add_trace(go.Bar(
                name=nome,
                x=bar_labels,
                y=[float(e.get(k, 0)) if pd.notna(e.get(k)) else 0 for k in bar_keys],
                marker_color=PALETTE[i % len(PALETTE)],
                marker_line_width=0,
            ))
        fig.update_layout(
            title="Score Complessivi a Confronto", barmode="group", height=400,
            yaxis=dict(range=[0, 10], gridcolor="#f1f5f9"),
            xaxis=dict(showgrid=False),
            legend=dict(font=dict(size=10), orientation="h", y=-0.18),
            margin=dict(l=0, r=0, t=40, b=60),
            plot_bgcolor="white", paper_bgcolor="white",
        )
        st.plotly_chart(fig, use_container_width=True)

    # Comparison table
    st.markdown('<div class="section-header">Tabella Comparativa Dettagliata</div>', unsafe_allow_html=True)
    rows_def = [
        ("ISIN",              "ISIN",           "text"),
        ("Categoria",         "CATEGORIA",      "text"),
        ("Asset Class",       "ASSET_CLASS",    "text"),
        ("Score Finale",      "SCORE_FINALE",   "score"),
        ("Score Globale",     "SCORE_GLOBALE",  "num2"),
        ("Score Categoria",   "SCORE_CATEGORIA","num2"),
        ("Rating",            "SCORE_BAND",     "text"),
        ("TER %",             "TER",            "num2"),
        ("AUM M€",            "AUM_MLN",        "num1"),
        ("Spread",            "SPREAD",         "num4"),
        ("Tracking Diff.",    "TRACKING_DIFF",  "num4"),
        ("TE 1Y",             "TE_1Y",          "num4"),
        ("TE 3Y",             "TE_3Y",          "num4"),
        ("Distribuzione",     "DISTRIBUZIONE",  "text"),
        ("Replica",           "REPLICA_METHOD", "text"),
        ("P. Tracking Diff.", "P_TD",           "num1"),
        ("P. Tracking Error", "P_TE",           "num1"),
        ("P. TE 1Y",          "P_TE_1Y",        "num1"),
        ("P. TE 3Y",          "P_TE_3Y",        "num1"),
        ("P. Spread",         "P_SPREAD",       "num1"),
        ("P. Replica",        "P_REPLICA",      "num1"),
        ("P. AUM",            "P_AUM",          "num1"),
        ("P. Commissioni",    "P_COMM",         "num1"),
    ]

    def fmtv(v, ftype):
        if v is None or (isinstance(v, float) and np.isnan(v)):
            return "—"
        if ftype == "num2":  return f"{float(v):.2f}"
        if ftype == "num1":  return f"{float(v):.1f}"
        if ftype == "num4":  return f"{float(v):.4f}"
        if ftype == "score": return f"{float(v):.2f}"
        return str(v) if v else "—"

    table = {"Parametro": [r[0] for r in rows_def]}
    for _, e in etfs.iterrows():
        nome = (e["NOME"][:30] + "…") if len(e["NOME"]) > 30 else e["NOME"]
        table[nome] = [fmtv(e.get(key), ftype) for _, key, ftype in rows_def]

    cdf = pd.DataFrame(table).set_index("Parametro")
    st.dataframe(cdf, use_container_width=True, height=650)


# ── DETTAGLIO ETF ─────────────────────────────────────────────────────────────
def render_detail():
    st.markdown('<div class="page-title">Dettaglio ETF</div>', unsafe_allow_html=True)
    st.markdown("")

    all_labels = [f"{row.ISIN} — {row.NOME[:70]}" for row in df[["ISIN", "NOME"]].itertuples()]

    default = 0
    if st.session_state.selected_isin:
        for i, lbl in enumerate(all_labels):
            if lbl.startswith(st.session_state.selected_isin):
                default = i + 1
                break

    sel = st.selectbox("Cerca ETF per ISIN o nome", ["—"] + all_labels, index=default)
    if sel == "—":
        st.info("Seleziona un ETF per visualizzarne il dettaglio")
        return

    isin = sel.split(" — ")[0]
    st.session_state.selected_isin = isin
    render_etf_detail(isin)


# ── Router ────────────────────────────────────────────────────────────────────
if page == "Dashboard":
    render_dashboard()
elif page == "Screener":
    render_screener()
elif page == "Confronta ETF":
    render_compare()
elif page == "Dettaglio ETF":
    render_detail()

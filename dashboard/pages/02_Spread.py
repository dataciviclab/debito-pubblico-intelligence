"""Spread BTP-Bund — Confronto rendimenti 10Y europei."""

import streamlit as st
from sources import load_rendimento_10y

st.title("📈 Spread BTP-Bund")

# ── Filtro anni ───────────────────────────────────────────────────
col1, col2 = st.columns(2)
with col1:
    year_start = st.selectbox("Da", list(range(1980, 2027)), index=30)
with col2:
    year_end = st.selectbox("A", list(range(1980, 2027)), index=46)

# ── Rendimenti 10Y multi-paese ────────────────────────────────────
st.subheader("Rendimento Titoli di Stato 10Y")

rendimenti = load_rendimento_10y()
if rendimenti.empty:
    st.warning("Nessun dato disponibile.")
    st.stop()

anni = rendimenti["mese"].str.slice(0, 4).astype(int)
df = (
    rendimenti.loc[anni.between(year_start, year_end), ["mese", "paese", "rendimento_pct"]]
    .sort_values(["mese", "paese"])
    .reset_index(drop=True)
)

if df.empty:
    st.warning("Nessun dato disponibile.")
    st.stop()

# Mappa codici paesi
PAESI = {"IT": "🇮🇹 Italia", "DE": "🇩🇪 Germania", "FR": "🇫🇷 Francia", "ES": "🇪🇸 Spagna", "US": "🇺🇸 USA", "JP": "🇯🇵 Giappone"}

selected = st.multiselect(
    "Paesi",
    list(PAESI.keys()),
    default=["IT", "DE"],
    format_func=lambda x: PAESI.get(x, x),
)

if selected:
    df_filtered = df[df["paese"].isin(selected)]
    pivot = df_filtered.pivot(index="mese", columns="paese", values="rendimento_pct")

    try:
        import plotly.graph_objects as go

        fig = go.Figure()
        colors = {"IT": "#1f77b4", "DE": "#2ca02c", "FR": "#ff7f0e", "ES": "#d62728", "US": "#9467bd", "JP": "#8c564b"}
        for paese in selected:
            if paese in pivot.columns:
                fig.add_trace(go.Scatter(
                    x=pivot.index,
                    y=pivot[paese],
                    name=PAESI.get(paese, paese),
                    line={"color": colors.get(paese, "#333"), "width": 2},
                ))
        fig.update_layout(yaxis_title="Rendimento 10Y (%)", height=500, margin={"t": 30})
        st.plotly_chart(fig, width='stretch')
    except ImportError:
        st.line_chart(pivot)

# ── Spread BTP-Bund ───────────────────────────────────────────────
st.subheader("📊 Spread BTP-Bund (IT − DE)")

it = df.loc[df["paese"] == "IT", ["mese", "rendimento_pct"]]
de = df.loc[df["paese"] == "DE", ["mese", "rendimento_pct"]]
df_spread = (
    it.merge(de, on="mese", suffixes=("_it", "_de"))
    .assign(spread=lambda x: x["rendimento_pct_it"] - x["rendimento_pct_de"])
    .loc[:, ["mese", "spread"]]
    .sort_values("mese")
    .reset_index(drop=True)
)

if not df_spread.empty:
    try:
        import plotly.graph_objects as go

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df_spread["mese"],
            y=df_spread["spread"],
            name="Spread BTP-Bund",
            line={"color": "#e74c3c", "width": 2},
            fill="tozeroy",
            fillcolor="rgba(231, 76, 60, 0.1)",
        ))
        fig.add_hline(y=0, line_dash="dash", line_color="gray")
        fig.update_layout(
            yaxis_title="Spread (punti percentuali)",
            xaxis_title="Mese",
            height=400,
            margin={"t": 30},
        )
        st.plotly_chart(fig, width='stretch')
    except ImportError:
        st.line_chart(df_spread.set_index("mese")["spread"])

    # KPI spread — i valori della serie sono in punti percentuali (0,89 = 89 pb)
    latest_spread = df_spread["spread"].iloc[-1]
    avg_spread = df_spread["spread"].mean()
    # Se un paese "core" paga più dell'Italia, è una notizia: dirlo coi dati.
    try:
        ultimo = df.groupby("paese")["rendimento_pct"].last()
        if "FR" in ultimo and "IT" in ultimo and ultimo["FR"] > ultimo["IT"]:
            st.caption(
                f"All'ultimo mese disponibile la Francia rende **{ultimo['FR']:.2f}%** "
                f"contro il **{ultimo['IT']:.2f}%** italiano: lo spread IT-DE non racconta più tutto."
            )
    except Exception:
        pass

    col1, col2 = st.columns(2)
    col1.metric("Spread attuale", f"{latest_spread:.2f} pp",
                delta=f"{latest_spread * 100:.0f} pb", delta_color="off")
    col2.metric("Spread medio", f"{avg_spread:.2f} pp",
                delta=f"{avg_spread * 100:.0f} pb", delta_color="off")
    st.caption(
        "Serie mensile di convergenza Eurostat (`irt_lt_mcby_m`), non il differenziale "
        "intraday dei titoli a 10 anni."
    )

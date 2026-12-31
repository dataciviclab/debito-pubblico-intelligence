"""Flussi Banca d'Italia — FPI debito PA."""

import pandas as pd
import streamlit as st
from sources import load_debito_ap, load_fabbisogno

st.title("🏦 Flussi Banca d'Italia (FPI)")

# ── Filtro ────────────────────────────────────────────────────────
col1, col2 = st.columns(2)
with col1:
    year_start = st.selectbox("Da anno", list(range(2010, 2027)), index=0)
with col2:
    year_end = st.selectbox("A anno", list(range(2010, 2027)), index=16)

fabbisogno = load_fabbisogno()
debito_ap = load_debito_ap()
if fabbisogno.empty or debito_ap.empty:
    st.warning("Nessun dato disponibile.")
    st.stop()


def _mensile(df: pd.DataFrame, mask: pd.Series, colonna: str) -> pd.DataFrame:
    d = df.loc[mask].copy()
    d["data"] = pd.to_datetime(d["data"])
    d = d[d["data"].dt.year.between(year_start, year_end)].copy()
    d["mese"] = d["data"].dt.strftime("%Y-%m")
    out = d.groupby("mese", as_index=False)["valore_mln_eur"].sum()
    return (
        out.rename(columns={"valore_mln_eur": colonna})
        .sort_values("mese")
        .reset_index(drop=True)
    )


# ── Emissioni nette titoli ───────────────────────────────────────
st.subheader("Emissioni Nette Titoli a Medio/Lungo Termine")

df_emissioni = _mensile(
    fabbisogno,
    (fabbisogno["tavola_nome"] == "fabbisogno_ap_strumenti")
    & fabbisogno["codice"].isin(["S13.F32", "S13.F31"]),
    "emissioni_mln",
)

if not df_emissioni.empty:
    try:
        import plotly.graph_objects as go

        fig = go.Figure()
        colors = ["#2ca02c" if v >= 0 else "#d62728" for v in df_emissioni["emissioni_mln"]]
        fig.add_trace(go.Bar(
            x=df_emissioni["mese"],
            y=df_emissioni["emissioni_mln"] / 1e3,
            marker_color=colors,
            name="Emissioni nette (mld €)",
        ))
        fig.add_hline(y=0, line_color="gray")
        fig.update_layout(
            xaxis_title="Mese",
            yaxis_title="Emissioni nette (mld €)",
            height=400,
            margin={"t": 30},
        )
        st.plotly_chart(fig, width='stretch')
    except ImportError:
        st.bar_chart(df_emissioni.set_index("mese")["emissioni_mln"] / 1e3)

# ── Stock debito PA ──────────────────────────────────────────────
st.subheader("Stock Debito PA")

df_stock = _mensile(
    debito_ap,
    (debito_ap["tavola_nome"] == "debito_ap_sottosettori")
    & (debito_ap["codice"] == "S1311.MGD"),
    "stock_mln",
)

if not df_stock.empty:
    try:
        import plotly.graph_objects as go

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df_stock["mese"],
            y=df_stock["stock_mln"] / 1e3,
            name="Stock Debito PA (mld €)",
            line={"color": "#1f77b4", "width": 2},
            fill="tozeroy",
            fillcolor="rgba(31,119,180,0.1)",
        ))
        fig.update_layout(
            xaxis_title="Mese",
            yaxis_title="Stock (mld €)",
            height=400,
            margin={"t": 30},
        )
        st.plotly_chart(fig, width='stretch')
    except ImportError:
        st.line_chart(df_stock.set_index("mese")["stock_mln"] / 1e3)

# ── Fabbisogno netto ─────────────────────────────────────────────
st.subheader("Fabbisogno Netto")

df_fabb = _mensile(
    fabbisogno,
    (fabbisogno["tavola_nome"] == "fabbisogno_ap_strumenti")
    & (fabbisogno["codice"] == "S13.FAB"),
    "fabbisogno_mln",
)

if not df_fabb.empty:
    try:
        import plotly.graph_objects as go

        colors = ["#d62728" if v > 0 else "#2ca02c" for v in df_fabb["fabbisogno_mln"]]
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=df_fabb["mese"],
            y=df_fabb["fabbisogno_mln"] / 1e3,
            marker_color=colors,
            name="Fabbisogno netto (mld €)",
        ))
        fig.add_hline(y=0, line_color="gray")
        fig.update_layout(
            xaxis_title="Mese",
            yaxis_title="Fabbisogno (mld €)",
            height=400,
            margin={"t": 30},
        )
        st.plotly_chart(fig, width='stretch')
    except ImportError:
        st.bar_chart(df_fabb.set_index("mese")["fabbisogno_mln"] / 1e3)

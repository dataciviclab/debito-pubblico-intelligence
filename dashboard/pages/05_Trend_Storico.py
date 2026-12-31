"""Trend Storico — Dal 1861 a oggi: debito, PIL, saldo, interessi."""

import pandas as pd
import streamlit as st
from sources import load_serie_storiche

st.title("📜 Trend Storico — Dal 1861")

ocpi = load_serie_storiche()
if ocpi.empty:
    st.warning("Nessun dato disponibile.")
    st.stop()

# ── Serie disponibili ────────────────────────────────────────────
SERIE = {
    "D": ("Debito/PIL %", "% Pil"),
    "G": ("Saldo Primario %PIL", "% Pil"),
    "I": ("Spesa per Interessi %PIL", "% Pil"),
    "N": ("Crescita PIL Reale %", "variazione %"),
    "P": ("Inflazione %", "punti percentuali"),
}

selected_serie = st.multiselect(
    "Serie",
    list(SERIE.keys()),
    default=["D", "G", "I"],
    format_func=lambda x: SERIE[x][0],
)

# ── Filtro temporale ─────────────────────────────────────────────
col1, col2 = st.columns(2)
with col1:
    year_start = st.selectbox("Da", list(range(1861, 2026)), index=140)
with col2:
    year_end = st.selectbox("A", list(range(1861, 2026)), index=164)

# ── Grafico multi-series ─────────────────────────────────────────
def _serie(codice: str, anno_da: int, anno_a: int) -> pd.DataFrame:
    df = ocpi.loc[
        (ocpi["serie"] == codice) & ocpi["anno"].between(anno_da, anno_a),
        ["anno", "valore"],
    ]
    return df.sort_values("anno").reset_index(drop=True)


if selected_serie:
    st.subheader("Serie Selezionate")

    try:
        import plotly.graph_objects as go

        fig = go.Figure()
        colors = ["#1f77b4", "#2ca02c", "#ff7f0e", "#d62728", "#9467bd"]
        for i, s in enumerate(selected_serie):
            df = _serie(s, year_start, year_end)
            if not df.empty:
                fig.add_trace(go.Scatter(
                    x=df["anno"],
                    y=df["valore"],
                    name=SERIE[s][0],
                    line={"color": colors[i % len(colors)], "width": 2},
                ))
        fig.update_layout(
            yaxis_title="Valore",
            xaxis_title="Anno",
            height=500,
            margin={"t": 30},
        )
        st.plotly_chart(fig, width='stretch')
    except ImportError:
        for s in selected_serie:
            df = _serie(s, year_start, year_end)
            if not df.empty:
                st.subheader(SERIE[s][0])
                st.line_chart(df.set_index("anno")["valore"])

# ── Debito/PIL completo con eventi storici ───────────────────────
st.subheader("Debito/PIL con Eventi Storici")

df_dpil = _serie("D", year_start, year_end)

if not df_dpil.empty:
    try:
        import plotly.graph_objects as go

        EVENTI = [
            (1861, "Unità d'Italia"),
            (1915, "Prima Guerra Mondiale"),
            (1929, "Crac del '29"),
            (1940, "Seconda Guerra Mondiale"),
            (1981, "Divorzio Tesoro-Banca Italia"),
            (1992, "Crisi Lira / SME"),
            (2011, "Crisi Debito Euro"),
            (2020, "COVID-19"),
        ]

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df_dpil["anno"],
            y=df_dpil["valore"],
            name="Debito/PIL",
            line={"color": "#1f77b4", "width": 2},
            fill="tozeroy",
            fillcolor="rgba(31,119,180,0.1)",
        ))
        fig.add_hline(y=60, line_dash="dash", line_color="red", annotation_text="Maastricht")

        for anno, label in EVENTI:
            if year_start <= anno <= year_end:
                fig.add_vline(x=anno, line_dash="dot", line_color="gray", opacity=0.5)
                fig.add_annotation(x=anno, y=df_dpil["valore"].max() * 0.9, text=label, showarrow=False, textangle=-90, font={"size": 9})

        fig.update_layout(yaxis_title="Debito/PIL %", height=500, margin={"t": 30})
        st.plotly_chart(fig, width='stretch')
    except ImportError:
        st.line_chart(df_dpil.set_index("anno")["valore"])

# ── Tabella riepilogativa ────────────────────────────────────────
st.subheader("Valori Recenti")

df_tab = (
    ocpi.loc[
        ocpi["serie"].isin(selected_serie if selected_serie else ["D"])
        & (ocpi["anno"] >= year_end - 5),
        ["serie", "nome", "anno", "valore"],
    ]
    .sort_values(["anno", "serie"])
    .reset_index(drop=True)
)

if not df_tab.empty:
    pivot = df_tab.pivot(index="anno", columns="nome", values="valore")
    st.dataframe(pivot, width='stretch')

# =============================================================
#  📊 DASHBOARD FINANCIERO AVANZADO — v2.0
#  Diseño: Tema oscuro financiero · Gráficos Plotly interactivos
# =============================================================
import streamlit as st
import pandas as pd
import yfinance as yf
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import numpy as np
import time

# ── Paleta de colores ──────────────────────────────────────
COLORS = {
    "bg":        "#0D1117",
    "surface":   "#161B22",
    "surface2":  "#21262D",
    "border":    "#30363D",
    "accent":    "#58A6FF",
    "green":     "#3FB950",
    "red":       "#F85149",
    "yellow":    "#D29922",
    "purple":    "#BC8CFF",
    "orange":    "#FFA657",
    "text":      "#E6EDF3",
    "muted":     "#8B949E",
}

CHART_COLORS = [
    "#58A6FF", "#3FB950", "#F85149", "#D29922",
    "#BC8CFF", "#FFA657", "#79C0FF", "#56D364",
]

# ── Configuración global ───────────────────────────────────
st.set_page_config(
    page_title="Dashboard Financiero",
    layout="wide",
    page_icon="📊",
    initial_sidebar_state="expanded",
)

# ── CSS global ─────────────────────────────────────────────
st.markdown(f"""
<style>
  @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@300;400;500;600;700&display=swap');

  /* ── Reset & base */
  html, body, [data-testid="stAppViewContainer"] {{
    background-color: {COLORS['bg']} !important;
    color: {COLORS['text']} !important;
    font-family: 'IBM Plex Sans', sans-serif;
  }}
  [data-testid="stSidebar"] {{
    background-color: {COLORS['surface']} !important;
    border-right: 1px solid {COLORS['border']};
  }}

  /* ── Header principal */
  .dash-title {{
    font-family: 'IBM Plex Mono', monospace;
    font-size: 2rem;
    font-weight: 600;
    color: {COLORS['text']};
    letter-spacing: -0.5px;
    padding: 1.5rem 0 0.5rem 0;
    border-bottom: 1px solid {COLORS['border']};
    margin-bottom: 1.5rem;
  }}
  .dash-title span {{
    color: {COLORS['accent']};
  }}

  /* ── Sección headers */
  .section-header {{
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.75rem;
    font-weight: 600;
    color: {COLORS['muted']};
    letter-spacing: 2px;
    text-transform: uppercase;
    padding: 2rem 0 0.75rem 0;
    border-bottom: 1px solid {COLORS['border']};
    margin-bottom: 1.25rem;
  }}

  /* ── Metric cards */
  .metric-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 1rem;
    margin-bottom: 1.5rem;
  }}
  .metric-card {{
    background: {COLORS['surface']};
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    padding: 1rem 1.25rem;
    transition: border-color 0.2s;
  }}
  .metric-card:hover {{ border-color: {COLORS['accent']}; }}
  .metric-card .label {{
    font-size: 0.7rem;
    color: {COLORS['muted']};
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-bottom: 0.4rem;
  }}
  .metric-card .value {{
    font-family: 'IBM Plex Mono', monospace;
    font-size: 1.4rem;
    font-weight: 600;
    color: {COLORS['text']};
  }}
  .metric-card .delta {{
    font-size: 0.75rem;
    margin-top: 0.25rem;
  }}
  .metric-card .delta.up   {{ color: {COLORS['green']}; }}
  .metric-card .delta.down {{ color: {COLORS['red']}; }}

  /* ── Badge sectorial */
  .sector-badge {{
    display: inline-block;
    background: {COLORS['surface2']};
    border: 1px solid {COLORS['border']};
    border-radius: 4px;
    padding: 0.15rem 0.6rem;
    font-size: 0.7rem;
    font-family: 'IBM Plex Mono', monospace;
    color: {COLORS['accent']};
    margin-bottom: 0.5rem;
  }}

  /* ── Expander */
  [data-testid="stExpander"] {{
    background: {COLORS['surface']} !important;
    border: 1px solid {COLORS['border']} !important;
    border-radius: 8px !important;
    margin-bottom: 0.75rem;
  }}
  [data-testid="stExpander"] summary {{
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.82rem;
    color: {COLORS['muted']};
  }}

  /* ── Dataframe */
  [data-testid="stDataFrame"] {{ border-radius: 8px; overflow: hidden; }}

  /* ── Progress bar */
  [data-testid="stProgress"] > div > div {{
    background: {COLORS['accent']} !important;
  }}

  /* ── Selectbox / inputs */
  [data-testid="stSelectbox"], [data-testid="stTextArea"],
  [data-testid="stNumberInput"], [data-testid="stSlider"] {{
    color: {COLORS['text']} !important;
  }}

  /* ── Button primario */
  [data-testid="stButton"] button[kind="primary"] {{
    background: {COLORS['accent']};
    color: {COLORS['bg']};
    border: none;
    font-family: 'IBM Plex Mono', monospace;
    font-weight: 600;
    letter-spacing: 0.5px;
    border-radius: 6px;
    padding: 0.5rem 1.5rem;
    transition: opacity 0.2s;
  }}
  [data-testid="stButton"] button[kind="primary"]:hover {{ opacity: 0.85; }}

  /* ── Tag de estado */
  .tag {{
    display: inline-block;
    border-radius: 4px;
    padding: 0.15rem 0.6rem;
    font-size: 0.7rem;
    font-family: 'IBM Plex Mono', monospace;
    font-weight: 600;
  }}
  .tag.green  {{ background: rgba(63,185,80,.15); color: {COLORS['green']}; border: 1px solid {COLORS['green']}; }}
  .tag.red    {{ background: rgba(248,81,73,.15);  color: {COLORS['red']};   border: 1px solid {COLORS['red']}; }}
  .tag.yellow {{ background: rgba(210,153,34,.15); color: {COLORS['yellow']}; border: 1px solid {COLORS['yellow']}; }}

  /* ── Scrollbar */
  ::-webkit-scrollbar {{ width: 6px; height: 6px; }}
  ::-webkit-scrollbar-track {{ background: {COLORS['bg']}; }}
  ::-webkit-scrollbar-thumb {{ background: {COLORS['border']}; border-radius: 3px; }}

  /* ── Tabs */
  [data-testid="stTabs"] [role="tablist"] {{
    border-bottom: 1px solid {COLORS['border']};
    gap: 0;
  }}
  [data-testid="stTabs"] [role="tab"] {{
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.75rem;
    letter-spacing: 0.5px;
    padding: 0.5rem 1rem;
    color: {COLORS['muted']};
    border-bottom: 2px solid transparent;
  }}
  [data-testid="stTabs"] [role="tab"][aria-selected="true"] {{
    color: {COLORS['accent']};
    border-bottom-color: {COLORS['accent']};
  }}

  /* ── Sidebar labels */
  [data-testid="stSidebar"] label,
  [data-testid="stSidebar"] .stMarkdown p {{
    color: {COLORS['muted']} !important;
    font-size: 0.78rem;
  }}
  [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {{
    color: {COLORS['text']} !important;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.9rem;
  }}

  /* ── Alert boxes */
  [data-testid="stAlert"] {{ border-radius: 8px; font-size: 0.82rem; }}
</style>
""", unsafe_allow_html=True)

# ── Parámetros globales ────────────────────────────────────
Rf  = 0.0435
Rm  = 0.085
Tc0 = 0.21

SECTOR_RANK = {
    "Consumer Defensive": 1, "Consumer Cyclical": 2, "Healthcare": 3,
    "Technology": 4, "Financial Services": 5, "Industrials": 6,
    "Communication Services": 7, "Energy": 8, "Real Estate": 9,
    "Utilities": 10, "Basic Materials": 11, "Unknown": 99,
}

UMBRALES = {
    "Debt to Equity": 1.0, "Interest Coverage": 3.0, "Debt to EBITDA": 3.0,
    "Cash Flow to Debt": 0.2, "FCF to Debt": 0.1,
}


# =============================================================
# UTILIDADES
# =============================================================
def safe_first(obj):
    if obj is None: return None
    if hasattr(obj, "dropna"): obj = obj.dropna()
    return obj.iloc[0] if hasattr(obj, "iloc") and not obj.empty else obj

def seek_row(df, keys):
    for k in keys:
        if k in df.index: return df.loc[k]
    return pd.Series([0], index=df.columns[:1])

def fmt(x, dec=2, pct=False):
    if pd.isna(x): return "N/D"
    return f"{x*100:.{dec}f}%" if pct else f"{x:.{dec}f}"

def calc_ke(b):  return Rf + b * (Rm - Rf)
def calc_kd(i, d): return i / d if d else 0
def calc_wacc(mc, d, ke, kd, t):
    tot = (mc or 0) + (d or 0)
    return (mc/tot)ke + (d/tot)*kd(1-t) if tot else None

def cagr4(fin, metric):
    if metric not in fin.index: return None
    v = fin.loc[metric].dropna().iloc[:4]
    return (v.iloc[0]/v.iloc[-1])**(1/(len(v)-1))-1 if len(v)>1 and v.iloc[-1] else None


# =============================================================
# PLOTLY HELPERS — tema oscuro coherente
# =============================================================
def plotly_layout(title="", height=420):
    return dict(
        title=dict(text=title, font=dict(family="IBM Plex Mono", size=13, color=COLORS["muted"])),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="IBM Plex Sans", color=COLORS["text"], size=11),
        height=height,
        margin=dict(l=50, r=20, t=45, b=80),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            bordercolor=COLORS["border"],
            borderwidth=1,
            font=dict(size=10),
        ),
        xaxis=dict(
            gridcolor=COLORS["border"],
            linecolor=COLORS["border"],
            tickfont=dict(size=10, color=COLORS["muted"]),
        ),
        yaxis=dict(
            gridcolor=COLORS["border"],
            linecolor=COLORS["border"],
            tickfont=dict(size=10, color=COLORS["muted"]),
            zerolinecolor=COLORS["border"],
        ),
        hoverlabel=dict(
            bgcolor=COLORS["surface2"],
            bordercolor=COLORS["border"],
            font=dict(family="IBM Plex Mono", size=11),
        ),
    )

def bar_chart(df_dict, index_vals, title="", pct=False, height=380):
    """Crea un gráfico de barras agrupadas con Plotly."""
    fig = go.Figure()
    for i, (name, values) in enumerate(df_dict.items()):
        color = CHART_COLORS[i % len(CHART_COLORS)]
        text_vals = [f"{v:.1f}%" if pct else f"{v:.2f}" for v in values]
        fig.add_trace(go.Bar(
            name=name,
            x=index_vals,
            y=values,
            marker_color=color,
            marker_line_width=0,
            text=text_vals,
            textposition="outside",
            textfont=dict(size=9, color=COLORS["muted"]),
            hovertemplate=f"<b>%{{x}}</b><br>{name}: <b>%{{y:.2f}}</b><extra></extra>",
        ))
    layout = plotly_layout(title, height)
    layout["barmode"] = "group"
    layout["xaxis"]["tickangle"] = -35
    fig.update_layout(**layout)
    return fig

def waterfall_chart(labels, values, title=""):
    """Gráfico de barras con color positivo/negativo."""
    colors = [COLORS["green"] if v >= 0 else COLORS["red"] for v in values]
    text_vals = [f"{v:+.2f}" for v in values]
    fig = go.Figure(go.Bar(
        x=labels, y=values,
        marker_color=colors,
        marker_line_width=0,
        text=text_vals,
        textposition="outside",
        textfont=dict(size=10),
        hovertemplate="<b>%{x}</b><br>Valor: <b>%{y:.2f}</b><extra></extra>",
    ))
    layout = plotly_layout(title, 360)
    layout["xaxis"]["tickangle"] = -35
    layout["shapes"] = [dict(
        type="line", x0=-0.5, x1=len(labels)-0.5, y0=0, y1=0,
        line=dict(color=COLORS["muted"], width=1, dash="dot"),
    )]
    fig.update_layout(**layout)
    return fig

def grouped_bar_capital(years, assets, liabilities, equity, ticker):
    """Evolución de activos, pasivos y patrimonio neto."""
    fig = go.Figure()
    datasets = [
        ("Activos Totales",  assets,      COLORS["accent"]),
        ("Pasivos Totales",  liabilities, COLORS["red"]),
        ("Patrimonio Neto",  equity,      COLORS["green"]),
    ]
    for name, vals, color in datasets:
        fig.add_trace(go.Bar(
            name=name, x=years, y=[v/1e9 for v in vals],
            marker_color=color, marker_line_width=0,
            text=[f"${v/1e9:.1f}B" for v in vals],
            textposition="outside",
            textfont=dict(size=9),
            hovertemplate=f"<b>%{{x}}</b><br>{name}: <b>${{y:.2f}}B</b><extra></extra>",
        ))
    layout = plotly_layout(f"Estructura de Capital — {ticker}", 400)
    layout["barmode"] = "group"
    layout["yaxis"]["title"] = "Miles de millones USD"
    fig.update_layout(**layout)
    return fig

def gauge_chart(value, title, min_v=0, max_v=30, threshold=None, invert=False):
    """Gauge circular para un único KPI."""
    if value is None or pd.isna(value):
        return None
    color = COLORS["green"]
    if threshold is not None:
        if invert:
            color = COLORS["green"] if value < threshold else COLORS["red"]
        else:
            color = COLORS["green"] if value > threshold else COLORS["red"]
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        title=dict(text=title, font=dict(family="IBM Plex Mono", size=11, color=COLORS["muted"])),
        number=dict(font=dict(family="IBM Plex Mono", size=22, color=COLORS["text"])),
        gauge=dict(
            axis=dict(range=[min_v, max_v], tickfont=dict(size=9, color=COLORS["muted"])),
            bar=dict(color=color, thickness=0.6),
            bgcolor="rgba(0,0,0,0)",
            borderwidth=0,
            steps=[
                dict(range=[min_v, max_v*0.4], color="rgba(248,81,73,.08)"),
                dict(range=[max_v*0.4, max_v*0.7], color="rgba(210,153,34,.08)"),
                dict(range=[max_v*0.7, max_v], color="rgba(63,185,80,.08)"),
            ],
            threshold=dict(
                line=dict(color=COLORS["yellow"], width=2),
                thickness=0.8,
                value=threshold,
            ) if threshold else {},
        ),
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        height=180,
        margin=dict(l=20, r=20, t=40, b=10),
        font=dict(color=COLORS["text"]),
    )
    return fig

def scatter_roic_wacc(df):
    """Scatter ROIC vs WACC coloreado por sector."""
    sub = df.dropna(subset=["ROIC", "WACC"]).copy()
    sub["color"] = (sub["ROIC"] > sub["WACC"]).map({True: COLORS["green"], False: COLORS["red"]})
    sub["crea_valor"] = ((sub["ROIC"] - sub["WACC"]) * 100).round(2)

    fig = go.Figure()
    for crea, grp in sub.groupby(sub["ROIC"] > sub["WACC"]):
        label = "Crea valor" if crea else "Destruye valor"
        color = COLORS["green"] if crea else COLORS["red"]
        fig.add_trace(go.Scatter(
            x=grp["WACC"] * 100,
            y=grp["ROIC"] * 100,
            mode="markers+text",
            name=label,
            text=grp["Ticker"],
            textposition="top center",
            textfont=dict(size=9, color=COLORS["text"]),
            marker=dict(size=10, color=color, line=dict(width=1, color=COLORS["bg"])),
            hovertemplate=(
                "<b>%{text}</b><br>"
                "WACC: %{x:.2f}%<br>"
                "ROIC: %{y:.2f}%<br>"
                "<extra></extra>"
            ),
        ))
    # Línea diagonal (ROIC = WACC)
    lim = max(sub[["ROIC","WACC"]].max().max() * 110, 0.15)
    fig.add_trace(go.Scatter(
        x=[0, lim*100], y=[0, lim*100],
        mode="lines",
        line=dict(color=COLORS["muted"], dash="dash", width=1),
        showlegend=False,
        hoverinfo="skip",
    ))
    layout = plotly_layout("ROIC vs WACC — Creación de Valor", 480)
    layout["xaxis"]["title"] = "WACC (%)"
    layout["yaxis"]["title"] = "ROIC (%)"
    fig.update_layout(**layout)
    return fig

def treemap_sector(df):
    """Treemap de market cap por sector."""
    sub = df.dropna(subset=["MarketCap"]).copy()
    sub["MCap_B"] = sub["MarketCap"] / 1e9
    fig = px.treemap(
        sub, path=["Sector", "Ticker"],
        values="MCap_B",
        color="MCap_B",
        color_continuous_scale=[[0, COLORS["surface2"]], [0.5, COLORS["accent"]], [1, COLORS["green"]]],
        hover_data={"MCap_B": ":.1f"},
        custom_data=["Nombre"],
    )
    fig.update_traces(
        textfont=dict(family="IBM Plex Mono", size=11),
        hovertemplate="<b>%{label}</b><br>Market Cap: $%{value:.1f}B<extra></extra>",
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=420,
        margin=dict(l=0, r=0, t=30, b=0),
        coloraxis_showscale=False,
        font=dict(color=COLORS["text"]),
    )
    return fig

def radar_chart(ticker, values_dict):
    """Radar de métricas normalizadas para una empresa."""
    categories = list(values_dict.keys())
    vals = list(values_dict.values())
    fig = go.Figure(go.Scatterpolar(
        r=vals + [vals[0]],
        theta=categories + [categories[0]],
        fill="toself",
        fillcolor=f"rgba(88,166,255,.15)",
        line=dict(color=COLORS["accent"], width=2),
        hovertemplate="%{theta}: <b>%{r:.1f}</b><extra></extra>",
    ))
    fig.update_layout(
        polar=dict(
            bgcolor="rgba(0,0,0,0)",
            gridshape="linear",
            radialaxis=dict(
                visible=True, range=[0, 100],
                gridcolor=COLORS["border"],
                linecolor=COLORS["border"],
                tickfont=dict(size=8, color=COLORS["muted"]),
            ),
            angularaxis=dict(
                gridcolor=COLORS["border"],
                linecolor=COLORS["border"],
                tickfont=dict(size=10, color=COLORS["text"]),
            ),
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        height=300,
        margin=dict(l=40, r=40, t=40, b=40),
        title=dict(text=f"Perfil Financiero — {ticker}",
                   font=dict(family="IBM Plex Mono", size=12, color=COLORS["muted"])),
        font=dict(color=COLORS["text"]),
    )
    return fig

def bullet_bars(df_ratios, ticker):
    """Bullet chart de ratios de sostenibilidad vs umbrales."""
    ratios = ["Debt to Equity", "Interest Coverage", "Debt to EBITDA", "Cash Flow to Debt", "FCF to Debt"]
    fig = go.Figure()
    for i, ratio in enumerate(ratios):
        val  = df_ratios.get(ratio)
        thr  = UMBRALES[ratio]
        if val is None or pd.isna(val): continue
        invert = ratio in ["Debt to Equity", "Debt to EBITDA"]
        ok = val < thr if invert else val > thr
        color = COLORS["green"] if ok else COLORS["red"]
        # fondo gris = rango máximo
        max_val = max(val * 1.5, thr * 2, 0.01)
        fig.add_trace(go.Bar(
            x=[max_val], y=[ratio], orientation="h",
            marker_color=COLORS["surface2"], showlegend=False,
            hoverinfo="skip", width=0.5,
        ))
        fig.add_trace(go.Bar(
            x=[val], y=[ratio], orientation="h",
            marker_color=color, showlegend=False, width=0.5,
            text=[f"{val:.2f}"],
            textposition="outside",
            textfont=dict(size=9, color=color),
            hovertemplate=f"<b>{ratio}</b>: {val:.2f}<br>Umbral: {thr}<extra></extra>",
        ))
        # línea de umbral
        fig.add_vline(x=thr, y0=i/len(ratios), y1=(i+1)/len(ratios),
                      line=dict(color=COLORS["yellow"], dash="dash", width=1.5))

    layout = plotly_layout("Ratios vs Umbrales", 300)
    layout["barmode"] = "overlay"
    layout["xaxis"]["showgrid"] = False
    layout["yaxis"]["tickfont"] = dict(size=10, color=COLORS["muted"])
    layout.pop("xaxis", None)
    fig.update_layout(**layout)
    return fig


# =============================================================
# CARGA DE DATOS (sin cambios en lógica)
# =============================================================
def obtener_datos(tk, Tc_def):
    try:
        tkr  = yf.Ticker(tk)
        info = tkr.info
        bs   = tkr.balance_sheet
        fin  = tkr.financials
        cf   = tkr.cashflow

        beta  = info.get("beta", 1)
        ke    = calc_ke(beta)
        debt  = safe_first(seek_row(bs, ["Total Debt", "Long Term Debt"])) or info.get("totalDebt", 0)
        cash  = safe_first(seek_row(bs, [
            "Cash And Cash Equivalents",
            "Cash And Cash Equivalents At Carrying Value",
            "Cash Cash Equivalents And Short Term Investments",
        ])) or 0
        equity = safe_first(seek_row(bs, ["Common Stock Equity", "Total Stockholder Equity"]))

        interest = safe_first(seek_row(fin, ["Interest Expense"]))
        ebt      = safe_first(seek_row(fin, ["Ebt", "EBT"]))
        tax_exp  = safe_first(seek_row(fin, ["Income Tax Expense"]))
        ebit     = safe_first(seek_row(fin, ["EBIT", "Operating Income", "Earnings Before Interest and Taxes"]))

        kd   = calc_kd(interest, debt)
        tax  = tax_exp / ebt if ebt else Tc_def
        mcap = info.get("marketCap", 0)
        wacc = calc_wacc(mcap, debt, ke, kd, tax)

        nopat    = ebit * (1 - tax) if ebit is not None else None
        invested = (equity or 0) + ((debt or 0) - (cash or 0))
        roic     = nopat / invested if (nopat is not None and invested) else None
        creacion = (roic - wacc) * 100 if all(v is not None for v in (roic, wacc)) else None

        price  = info.get("currentPrice")
        fcf    = safe_first(seek_row(cf, ["Free Cash Flow"]))
        shares = info.get("sharesOutstanding")
        pfcf   = price / (fcf/shares) if (fcf and shares) else None

        bs4  = bs.iloc[:, :4] if len(bs.columns) >= 4 else bs
        fin4 = fin.iloc[:, :4] if len(fin.columns) >= 4 else fin
        cf4  = cf.iloc[:, :4]  if len(cf.columns)  >= 4 else cf

        t_assets  = seek_row(bs4, ["Total Assets"])
        t_liabs   = seek_row(bs4, ["Total Liabilities Net Minority Interest", "Total Liabilities"])
        t_equity  = seek_row(bs4, ["Total Equity Gross Minority Interest", "Stockholders Equity"])
        t_debt    = seek_row(bs4, ["Total Debt", "Long Term Debt"])
        ebitda    = seek_row(fin4, ["EBITDA"])
        int_exp   = seek_row(fin4, ["Interest Expense"])
        op_cf     = seek_row(cf4,  ["Operating Cash Flow"])
        capex     = seek_row(cf4,  ["Capital Expenditure"])

        d2e  = t_debt.iloc[0]/t_equity.iloc[0]     if t_equity.iloc[0] != 0 else None
        icov = ebitda.iloc[0]/abs(int_exp.iloc[0])  if int_exp.iloc[0]  != 0 else None
        d2eb = t_debt.iloc[0]/ebitda.iloc[0]        if ebitda.iloc[0]   != 0 else None
        cf2d = op_cf.iloc[0]/t_debt.iloc[0]         if t_debt.iloc[0]   != 0 else None
        lev  = t_debt.iloc[0]/t_assets.iloc[0]      if t_assets.iloc[0] != 0 else None
        free = op_cf.iloc[0] + capex.iloc[0]
        f2d  = free/t_debt.iloc[0]                  if t_debt.iloc[0]   != 0 else None
        revenue = safe_first(seek_row(fin, ["Total Revenue", "Revenue"])) or 0

        return {
            "Ticker":       tk,
            "Nombre":       info.get("longName") or info.get("shortName") or tk,
            "País":         info.get("country", "N/D"),
            "Industria":    info.get("industry", "N/D"),
            "Sector":       info.get("sector", "Unknown"),
            "Precio":       price,
            "P/E":          info.get("trailingPE"),
            "P/B":          info.get("priceToBook"),
            "P/FCF":        pfcf,
            "Div Yield":    info.get("dividendYield"),
            "Payout":       info.get("payoutRatio"),
            "ROA":          info.get("returnOnAssets"),
            "ROE":          info.get("returnOnEquity"),
            "Curr Ratio":   info.get("currentRatio"),
            "Quick Ratio":  info.get("quickRatio"),
            "Debt/Eq":      info.get("debtToEquity"),
            "Oper Margin":  info.get("operatingMargins"),
            "Profit Margin":info.get("profitMargins"),
            "WACC":         wacc,
            "ROIC":         roic,
            "Creacion":     creacion,
            "Rev Growth":   cagr4(fin, "Total Revenue"),
            "EPS Growth":   cagr4(fin, "Net Income"),
            "FCF Growth":   cagr4(cf,  "Free Cash Flow") or cagr4(cf, "Operating Cash Flow"),
            "MarketCap":    mcap,
            # Series históricas
            "Total Assets":     t_assets,
            "Total Liabilities":t_liabs,
            "Total Equity":     t_equity,
            "Total Debt":       t_debt,
            # Ratios sostenibilidad
            "Debt to Equity":   d2e,
            "Interest Coverage":icov,
            "Debt to EBITDA":   d2eb,
            "Cash Flow to Debt":cf2d,
            "Leverage Ratio":   lev,
            "FCF to Debt":      f2d,
            "Total Revenue":    revenue,
            "Cash":             cash,
        }
    except Exception as e:
        st.error(f"Error en {tk}: {e}")
        return None


# =============================================================
# UI HELPERS
# =============================================================
def section(text, icon=""):
    st.markdown(f'<div class="section-header">{icon} &nbsp; {text}</div>', unsafe_allow_html=True)

def metric_card_html(label, value, delta=None, delta_ok=None):
    delta_html = ""
    if delta is not None:
        cls = "up" if delta_ok else "down"
        sym = "▲" if delta_ok else "▼"
        delta_html = f'<div class="delta {cls}">{sym} {delta}</div>'
    return f"""
    <div class="metric-card">
      <div class="label">{label}</div>
      <div class="value">{value}</div>
      {delta_html}
    </div>
    """

def kpi_row(items):
    html = '<div class="metric-grid">'
    for label, value, *rest in items:
        delta = rest[0] if rest else None
        ok    = rest[1] if len(rest) > 1 else None
        html += metric_card_html(label, value, delta, ok)
    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)


# =============================================================
# MAIN
# =============================================================
def main():

    # ── HEADER ────────────────────────────────────────────
    st.markdown("""
    <div class="dash-title">
        <span>◈</span> Dashboard Financiero <span>Avanzado</span>
    </div>
    """, unsafe_allow_html=True)

    # ── SIDEBAR ───────────────────────────────────────────
    with st.sidebar:
        st.markdown("### ⚙️ Configuración")
        t_in = st.text_area(
            "Tickers (separados por comas)",
            "HRL, AAPL, MSFT, ABT, O, XOM, KO, JNJ, CLX, CHD, CB, DDOG",
            height=100,
        )
        max_t = st.slider("Máximo de tickers", 1, 100, 50)
        st.markdown("---")
        st.markdown("*Parámetros WACC*")
        global Rf, Rm, Tc0
        Rf  = st.number_input("Tasa libre de riesgo (%)",       0.0, 20.0, 4.35) / 100
        Rm  = st.number_input("Retorno esperado del mercado (%)", 0.0, 30.0,  8.5) / 100
        Tc0 = st.number_input("Tasa impositiva corporativa (%)",  0.0, 50.0, 21.0) / 100
        st.markdown("---")
        st.markdown(
            '<p style="font-size:.7rem;color:#8B949E;text-align:center;">Datos: Yahoo Finance · Actualizado en tiempo real</p>',
            unsafe_allow_html=True,
        )

    # ── BOTÓN ─────────────────────────────────────────────
    if not st.button("🔍  Analizar Acciones", type="primary"):
        st.markdown("""
        <div style="display:flex;flex-direction:column;align-items:center;justify-content:center;
             height:60vh;gap:1rem;opacity:.5;">
          <div style="font-size:4rem;">📊</div>
          <div style="font-family:'IBM Plex Mono',monospace;font-size:.9rem;color:#8B949E;">
            Introduce tickers y pulsa <strong>Analizar</strong>
          </div>
        </div>
        """, unsafe_allow_html=True)
        return

    # ── CARGA ─────────────────────────────────────────────
    tickers = [t.strip().upper() for t in t_in.split(",") if t.strip()][:max_t]
    datos, errs = [], []
    pb  = st.progress(0)
    txt = st.empty()

    for i, tk in enumerate(tickers):
        txt.markdown(f'<span style="font-family:IBM Plex Mono;font-size:.8rem;color:{COLORS["muted"]};">⏳ {tk} ({i+1}/{len(tickers)})</span>', unsafe_allow_html=True)
        d = obtener_datos(tk, Tc0)
        if d: datos.append(d)
        else: errs.append({"Ticker": tk, "Error": "Sin datos"})
        pb.progress((i+1)/len(tickers))
        time.sleep(0.8)

    pb.empty(); txt.empty()

    if not datos:
        st.error("No se pudieron obtener datos.")
        return

    df = pd.DataFrame(datos)
    df["SectorRank"] = df["Sector"].map(SECTOR_RANK).fillna(99).astype(int)
    df = df.sort_values(["SectorRank", "Sector", "Ticker"])
    sectors = df["Sector"].unique()

    # ── KPIs GLOBALES ─────────────────────────────────────
    section("Vista General", "◈")

    total_mcap  = df["MarketCap"].sum() / 1e12
    avg_roe     = df["ROE"].mean() * 100
    creadoras   = (df["ROIC"] > df["WACC"]).sum()
    avg_div     = df["Div Yield"].mean() * 100

    kpi_row([
        ("Empresas analizadas",  str(len(df)),             None, None),
        ("Market Cap total",     f"${total_mcap:.2f}T",   None, None),
        ("ROE promedio",         f"{avg_roe:.1f}%",        None, avg_roe > 10),
        ("Crean valor (ROIC>WACC)", f"{creadoras}/{len(df)}", None, creadoras/len(df) > 0.5),
        ("Div Yield promedio",   f"{avg_div:.2f}%",        None, None),
    ])

    # ── TREEMAP market cap ────────────────────────────────
    col_map, col_scatter = st.columns([1, 1])
    with col_map:
        st.markdown('<p style="font-family:IBM Plex Mono;font-size:.72rem;color:#8B949E;letter-spacing:1px;">MARKET CAP POR SECTOR</p>', unsafe_allow_html=True)
        st.plotly_chart(treemap_sector(df), use_container_width=True, config={"displayModeBar": False})
    with col_scatter:
        st.markdown('<p style="font-family:IBM Plex Mono;font-size:.72rem;color:#8B949E;letter-spacing:1px;">CREACIÓN DE VALOR</p>', unsafe_allow_html=True)
        st.plotly_chart(scatter_roic_wacc(df), use_container_width=True, config={"displayModeBar": False})

    # ── TABLA RESUMEN ─────────────────────────────────────
    section("Tabla Resumen", "≡")
    cols_show = ["Ticker","Nombre","Sector","Precio","P/E","P/B","ROA","ROE",
                 "Oper Margin","Profit Margin","WACC","ROIC","Creacion","MarketCap"]

    df_disp = df[cols_show].copy()
    df_disp["Precio"]       = df_disp["Precio"].apply(lambda x: f"${x:,.2f}" if pd.notnull(x) else "—")
    df_disp["MarketCap"]    = df_disp["MarketCap"].apply(lambda x: f"${x/1e9:,.1f}B" if pd.notnull(x) else "—")
    df_disp["Creacion"]     = df_disp["Creacion"].apply(lambda x: f"{x:+.2f}%" if pd.notnull(x) else "—")
    for c in ["P/E","P/B"]:
        df_disp[c] = df_disp[c].apply(lambda x: f"{x:.1f}" if pd.notnull(x) else "—")
    for c in ["ROA","ROE","Oper Margin","Profit Margin","WACC","ROIC"]:
        df_disp[c] = df_disp[c].apply(lambda x: f"{x*100:.1f}%" if pd.notnull(x) else "—")

    st.dataframe(df_disp, use_container_width=True, height=420,
                 column_config={
                     "Creacion": st.column_config.TextColumn("Creación Valor"),
                     "Oper Margin": st.column_config.TextColumn("Mg Oper"),
                     "Profit Margin": st.column_config.TextColumn("Mg Neto"),
                 })

    if errs:
        with st.expander("🚫 Tickers con error"):
            st.dataframe(pd.DataFrame(errs), use_container_width=True)

    # ── SECCIÓN 2: VALORACIÓN ─────────────────────────────
    section("Análisis de Valoración por Sector", "◑")

    for sec in sectors:
        sdf = df[df["Sector"] == sec]
        if sdf.empty: continue
        with st.expander(f"  {sec}  ·  {len(sdf)} empresas"):
            val = sdf[["Ticker","P/E","P/B","P/FCF"]].set_index("Ticker").apply(pd.to_numeric, errors="coerce")
            fig = bar_chart(
                {c: val[c].values for c in val.columns},
                val.index.tolist(),
                title=f"Múltiplos de Valoración — {sec}",
            )
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    # ── SECCIÓN 3: RENTABILIDAD ───────────────────────────
    section("Rentabilidad y Eficiencia", "◐")
    tab1, tab2, tab3 = st.tabs(["ROE vs ROA", "Márgenes", "WACC vs ROIC"])

    with tab1:
        for sec in sectors:
            sdf = df[df["Sector"] == sec]
            if sdf.empty: continue
            with st.expander(f"  {sec}"):
                fig = bar_chart(
                    {"ROE": (sdf["ROE"]*100).values, "ROA": (sdf["ROA"]*100).values},
                    sdf["Ticker"].tolist(),
                    title=f"ROE vs ROA — {sec}", pct=True,
                )
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    with tab2:
        for sec in sectors:
            sdf = df[df["Sector"] == sec]
            if sdf.empty: continue
            with st.expander(f"  {sec}"):
                fig = bar_chart(
                    {"Mg Operativo": (sdf["Oper Margin"]*100).values,
                     "Mg Neto":      (sdf["Profit Margin"]*100).values},
                    sdf["Ticker"].tolist(),
                    title=f"Márgenes — {sec}", pct=True,
                )
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    with tab3:
        for sec in sectors:
            sdf = df[df["Sector"] == sec]
            if sdf.empty: continue
            with st.expander(f"  {sec}  — WACC vs ROIC"):
                # Creación de valor (waterfall)
                cv = ((sdf["ROIC"] - sdf["WACC"]) * 100).values
                fig = waterfall_chart(sdf["Ticker"].tolist(), cv,
                                      title=f"Spread ROIC−WACC — {sec} (%)")
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

                c1, c2, c3 = st.columns(3)
                with c1:
                    st.metric("ROIC Promedio",  f"{sdf['ROIC'].mean()*100:.2f}%")
                    st.metric("WACC Promedio",  f"{sdf['WACC'].mean()*100:.2f}%")
                with c2:
                    st.metric("ROIC Mediano",   f"{sdf['ROIC'].median()*100:.2f}%")
                    st.metric("WACC Mediano",   f"{sdf['WACC'].median()*100:.2f}%")
                with c3:
                    ok = (sdf["ROIC"] > sdf["WACC"]).sum()
                    st.metric("Crean valor", f"{ok}/{len(sdf)} ({ok/len(sdf)*100:.0f}%)")

    # ── SECCIÓN 4: ESTRUCTURA DE CAPITAL ─────────────────
    section("Estructura de Capital y Deuda", "◧")
    t_cap, t_sost = st.tabs(["Evolución Activos / Pasivos / PN", "Ratios de Sostenibilidad"])

    with t_cap:
        for sec in sectors:
            sdf = df[df["Sector"] == sec]
            if sdf.empty: continue
            with st.expander(f"  {sec}"):
                for _, row in sdf.iterrows():
                    ta = row["Total Assets"]
                    tl = row["Total Liabilities"]
                    te = row["Total Equity"]
                    if ta.empty: continue
                    years = [c.strftime("%Y") for c in ta.index]
                    fig = grouped_bar_capital(years, ta.values, tl.values, te.values, row["Ticker"])
                    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    with t_sost:
        with st.expander("ℹ️ Guía de Umbrales"):
            st.markdown("""
            | Ratio | Umbral | Lectura |
            |---|---|---|
            | Debt/Equity | < 1.0 | Más capital propio que deuda |
            | Interest Coverage | > 3.0 | Cubre intereses con holgura |
            | Debt/EBITDA | < 3.0 | ≤ 3 años para amortizar deuda |
            | CF/Debt | > 20% | Cash flow cubre 20%+ de deuda |
            | FCF/Debt | > 10% | FCF cubre 10%+ de deuda |
            """)

        for sec in sectors:
            sdf = df[df["Sector"] == sec]
            if sdf.empty: continue
            with st.expander(f"  {sec}"):
                ratios_cols = ["Ticker","Debt to Equity","Interest Coverage",
                               "Debt to EBITDA","Cash Flow to Debt","FCF to Debt"]
                tbl = sdf[ratios_cols].copy().set_index("Ticker")

                evaluacion = []
                for _, row in tbl.iterrows():
                    ok = all([
                        pd.notnull(row.get("Debt to Equity"))   and row["Debt to Equity"]   < UMBRALES["Debt to Equity"],
                        pd.notnull(row.get("Interest Coverage")) and row["Interest Coverage"] > UMBRALES["Interest Coverage"],
                        pd.notnull(row.get("Debt to EBITDA"))   and row["Debt to EBITDA"]   < UMBRALES["Debt to EBITDA"],
                        pd.notnull(row.get("Cash Flow to Debt")) and row["Cash Flow to Debt"] > UMBRALES["Cash Flow to Debt"],
                        pd.notnull(row.get("FCF to Debt"))       and row["FCF to Debt"]       > UMBRALES["FCF to Debt"],
                    ])
                    evaluacion.append("✅" if ok else "❌")
                tbl["Estado"] = evaluacion
                st.dataframe(tbl.round(2), use_container_width=True)

                # Gráfico de barras horizontal multi-ratio
                ratios_plot = ["Debt to Equity","Interest Coverage","Debt to EBITDA","Cash Flow to Debt","FCF to Debt"]
                fig = make_subplots(rows=2, cols=3,
                                    subplot_titles=ratios_plot + [""],
                                    vertical_spacing=0.18, horizontal_spacing=0.08)
                for idx, ratio in enumerate(ratios_plot):
                    r, c = divmod(idx, 3)
                    vals = sdf[ratio].values
                    thr  = UMBRALES[ratio]
                    inv  = ratio in ["Debt to Equity","Debt to EBITDA"]
                    colors_bar = [
                        COLORS["green"] if (v < thr if inv else v > thr) else COLORS["red"]
                        for v in vals
                    ]
                    fig.add_trace(go.Bar(
                        x=sdf["Ticker"].tolist(), y=vals,
                        marker_color=colors_bar, marker_line_width=0,
                        showlegend=False,
                        text=[f"{v:.2f}" for v in vals],
                        textposition="outside",
                        textfont=dict(size=8),
                        hovertemplate=f"<b>%{{x}}</b><br>{ratio}: <b>%{{y:.2f}}</b><extra></extra>",
                    ), row=r+1, col=c+1)
                    fig.add_hline(y=thr, line_dash="dash",
                                  line=dict(color=COLORS["yellow"], width=1.5),
                                  row=r+1, col=c+1)

                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    height=500,
                    font=dict(family="IBM Plex Sans", color=COLORS["text"], size=10),
                    margin=dict(l=30, r=20, t=50, b=30),
                )
                fig.update_xaxes(tickangle=-35, tickfont=dict(size=9, color=COLORS["muted"]),
                                 gridcolor=COLORS["border"], linecolor=COLORS["border"])
                fig.update_yaxes(gridcolor=COLORS["border"], linecolor=COLORS["border"],
                                 tickfont=dict(size=9, color=COLORS["muted"]))
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

                # Resumen
                pct = evaluacion.count("✅") / len(evaluacion) * 100
                c1, c2 = st.columns(2)
                with c1: st.metric("Deuda sostenible", f"{evaluacion.count('✅')}/{len(evaluacion)}")
                with c2: st.metric("Porcentaje", f"{pct:.0f}%")
                if pct > 70:   st.success("✅ Salud financiera sólida en este sector")
                elif pct > 40: st.warning("⚠️ Salud financiera mixta")
                else:          st.error("❌ Señales de alerta en sostenibilidad de deuda")

    # ── SECCIÓN 5: CRECIMIENTO ────────────────────────────
    section("Crecimiento CAGR 3–4 años", "↗️")

    for sec in sectors:
        sdf = df[df["Sector"] == sec]
        if sdf.empty: continue
        with st.expander(f"  {sec}"):
            fig = bar_chart(
                {
                    "Revenue CAGR":   (sdf["Rev Growth"]*100).values,
                    "EPS CAGR":       (sdf["EPS Growth"]*100).values,
                    "FCF CAGR":       (sdf["FCF Growth"]*100).values,
                },
                sdf["Ticker"].tolist(),
                title=f"Tasas de Crecimiento — {sec}", pct=True,
            )
            # Línea cero
            fig.add_hline(y=0, line_color=COLORS["muted"], line_dash="dot", line_width=1)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    # ── SECCIÓN 6: ANÁLISIS INDIVIDUAL ───────────────────
    section("Análisis Individual", "⊙")

    pick = st.selectbox("Selecciona empresa", df["Ticker"].unique(),
                        label_visibility="collapsed")
    raw = df[df["Ticker"] == pick].iloc[0]

    # Cabecera empresa
    st.markdown(f"""
    <div style="display:flex;align-items:center;gap:1rem;padding:1rem;
         background:{COLORS['surface']};border:1px solid {COLORS['border']};
         border-radius:10px;margin-bottom:1rem;">
      <div style="font-size:2.5rem;">🏢</div>
      <div>
        <div style="font-family:'IBM Plex Mono',monospace;font-size:1.1rem;
             font-weight:600;color:{COLORS['text']};">{raw['Nombre']}</div>
        <div style="margin-top:.3rem;">
          <span class="sector-badge">{raw['Sector']}</span>
          <span style="font-size:.75rem;color:{COLORS['muted']};margin-left:.5rem;">
            {raw['País']} · {raw['Industria']}
          </span>
        </div>
      </div>
      <div style="margin-left:auto;font-family:'IBM Plex Mono',monospace;
           font-size:1.8rem;font-weight:600;color:{COLORS['accent']};">
        ${raw['Precio']:,.2f}
      </div>
    </div>
    """, unsafe_allow_html=True)

    # KPIs de la empresa
    def fv(v, pct=False, mult=1, prefix="", suffix=""):
        if v is None or (isinstance(v, float) and np.isnan(v)): return "—"
        v2 = v * mult
        return f"{prefix}{v2*100:.1f}%" if pct else f"{prefix}{v2:,.2f}{suffix}"

    kpi_row([
        ("P/E",              fv(raw["P/E"])),
        ("P/B",              fv(raw["P/B"])),
        ("P/FCF",            fv(raw["P/FCF"])),
        ("Div Yield",        fv(raw["Div Yield"], pct=True)),
        ("ROE",              fv(raw["ROE"], pct=True)),
        ("ROA",              fv(raw["ROA"], pct=True)),
        ("Mg Operativo",     fv(raw["Oper Margin"], pct=True)),
        ("Mg Neto",          fv(raw["Profit Margin"], pct=True)),
        ("WACC",             fv(raw["WACC"], pct=True)),
        ("ROIC",             fv(raw["ROIC"], pct=True)),
        ("Market Cap",       f"${raw['MarketCap']/1e9:.1f}B" if raw["MarketCap"] else "—"),
        ("Current Ratio",    fv(raw["Curr Ratio"])),
    ])

    # ── Gráficos detalle ──────────────────────────────────
    col_radar, col_wacc, col_cap = st.columns([1, 1, 1])

    with col_radar:
        # Radar normalizado (0–100)
        def norm(v, lo, hi):
            if v is None or pd.isna(v): return 50
            return max(0, min(100, (v - lo) / (hi - lo) * 100))
        radar_vals = {
            "ROE":       norm((raw["ROE"] or 0)*100, -10, 40),
            "Mg Neto":   norm((raw["Profit Margin"] or 0)*100, -5, 30),
            "ROIC":      norm((raw["ROIC"] or 0)*100, -5, 30),
            "Crec. Rev": norm((raw["Rev Growth"] or 0)*100, -5, 25),
            "Curr Ratio":norm(raw["Curr Ratio"] or 1, 0, 4),
        }
        st.plotly_chart(radar_chart(pick, radar_vals), use_container_width=True,
                        config={"displayModeBar": False})

    with col_wacc:
        if pd.notnull(raw["ROIC"]) and pd.notnull(raw["WACC"]):
            roic_v = raw["ROIC"] * 100
            wacc_v = raw["WACC"] * 100
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=["WACC", "ROIC"],
                y=[wacc_v, roic_v],
                marker_color=[COLORS["muted"],
                              COLORS["green"] if roic_v > wacc_v else COLORS["red"]],
                marker_line_width=0,
                text=[f"{wacc_v:.2f}%", f"{roic_v:.2f}%"],
                textposition="outside",
                textfont=dict(size=12, family="IBM Plex Mono"),
                width=[0.4, 0.4],
            ))
            layout = plotly_layout("WACC vs ROIC", 280)
            layout["showlegend"] = False
            fig.update_layout(**layout)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
            if roic_v > wacc_v:
                st.success(f"✅ Crea valor · Spread: +{roic_v-wacc_v:.2f}%")
            else:
                st.error(f"❌ Destruye valor · Spread: {roic_v-wacc_v:.2f}%")

    with col_cap:
        ta = raw["Total Assets"]; tl = raw["Total Liabilities"]; te = raw["Total Equity"]
        if not ta.empty:
            years = [c.strftime("%Y") for c in ta.index]
            fig = grouped_bar_capital(years, ta.values, tl.values, te.values, pick)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    # Bullet chart ratios sostenibilidad
    st.markdown('<p style="font-family:IBM Plex Mono;font-size:.72rem;color:#8B949E;letter-spacing:1px;margin-top:1rem;">RATIOS DE SOSTENIBILIDAD vs UMBRALES</p>', unsafe_allow_html=True)
    ratios_dict = {k: raw.get(k) for k in UMBRALES.keys()}
    fig_bullet = bullet_bars(ratios_dict, pick)
    st.plotly_chart(fig_bullet, use_container_width=True, config={"displayModeBar": False})


if _name_ == "_main_":
    main()

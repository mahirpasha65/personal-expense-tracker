import html
import re
from datetime import date

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from report_generator import generate_excel_report
from budget_manager import set_budget, get_budget_summary
from analytics import (
    category_analysis,
    monthly_analysis,
    spending_trend,
    generate_insights,
)
from transaction_manager import (
    add_transaction,
    get_transactions,
    update_transaction,
    delete_transaction,
)
from sample_data import seed_sample_data

# ------------------------------------------------------------------
# PAGE SETUP
# ------------------------------------------------------------------
st.set_page_config(
    page_title="Smart Expense Tracker",
    page_icon="💲",
    layout="wide",
    initial_sidebar_state="expanded",
)

seed_sample_data()

# ------------------------------------------------------------------
# THEME PRESETS
# Add or tweak any theme here — the UI and Plotly graphs adapt automatically.
# ------------------------------------------------------------------
THEMES = {
    "Navy": {
        "ink": "#1B2A6B",
        "ink_hover": "#141F52",
        "btn_text": "#FFFFFF",
        "gold": "#F2A900",
        "bg": "#F3F4F1",
        "surface": "#FFFFFF",
        "text": "#161A22",
        "muted": "#5F6672",
        "line": "#DADDD5",
        "hover_bg": "#F0F2EC",
        "bar_track": "#E6E8E0",
        "good": "#1F7A4D",
        "bad": "#B8392B",
        "warn": "#D9962B",
        "warn_text": "#8A5A00",
        "spark_fill": "rgba(27, 42, 107, 0.08)",
        "is_dark": False,
    },
    "Emerald": {
        "ink": "#0F4C3A",
        "ink_hover": "#0A3629",
        "btn_text": "#FFFFFF",
        "gold": "#E07A5F",
        "bg": "#F7F8F6",
        "surface": "#FFFFFF",
        "text": "#111827",
        "muted": "#6B7280",
        "line": "#E2E5DF",
        "hover_bg": "#F0F4F2",
        "bar_track": "#E5E7EB",
        "good": "#15803D",
        "bad": "#DC2626",
        "warn": "#D97706",
        "warn_text": "#B45309",
        "spark_fill": "rgba(15, 76, 58, 0.08)",
        "is_dark": False,
    },
    "Royal Plum": {
        "ink": "#5B21B6",
        "ink_hover": "#4C1D95",
        "btn_text": "#FFFFFF",
        "gold": "#EC4899",
        "bg": "#FAF8FC",
        "surface": "#FFFFFF",
        "text": "#1E1B4B",
        "muted": "#64748B",
        "line": "#E9E5F0",
        "hover_bg": "#F3EFFE",
        "bar_track": "#EDE9FE",
        "good": "#059669",
        "bad": "#E11D48",
        "warn": "#D97706",
        "warn_text": "#B45309",
        "spark_fill": "rgba(91, 33, 182, 0.08)",
        "is_dark": False,
    },
    "Dark": {
        "ink": "#34D399",
        "ink_hover": "#10B981",
        "btn_text": "#06281E",
        "gold": "#F59E0B",
        "bg": "#0F172A",
        "surface": "#1E293B",
        "text": "#F8FAFC",
        "muted": "#94A3B8",
        "line": "#334155",
        "hover_bg": "#263348",
        "bar_track": "#334155",
        "good": "#4ADE80",
        "bad": "#F87171",
        "warn": "#FBBF24",
        "warn_text": "#FDE68A",
        "spark_fill": "rgba(52, 211, 153, 0.14)",
        "is_dark": True,
    },
}

if "theme_choice" not in st.session_state:
    st.session_state["theme_choice"] = "Navy"

t = THEMES[st.session_state["theme_choice"]]

INK = t["ink"]
GOLD = t["gold"]
GOOD = t["good"]
BAD = t["bad"]
WARN = t["warn"]
TEXT = t["text"]
MUTED = t["muted"]

CAT_COLORS = {
    "Salary": GOOD,
    "Food": WARN,
    "Travel": "#2E7FB8",
    "Shopping": "#B4538A",
    "Education": INK,
    "Bills": "#6B7385",
    "Health": "#3AA6A0",
    "Other": "#9AA0AA",
}
PALETTE = list(CAT_COLORS.values())

INCOME_CATEGORIES = ["Salary", "Other"]
EXPENSE_CATEGORIES = ["Food", "Travel", "Shopping", "Education", "Bills", "Health", "Other"]
ALL_CATEGORIES = ["Salary"] + EXPENSE_CATEGORIES

NAV = [
    "Dashboard",
    "Add Transaction",
    "Transaction History",
    "Manage Transactions",
    "Financial Analytics",
    "Budget Management",
    "Export Reports",
]

DARK_WIDGET_CSS = (
    f"""
    [data-baseweb="input"], [data-baseweb="select"] > div, [data-baseweb="base-input"], textarea {{
      background-color: {t['bg']} !important;
      color: {t['text']} !important;
      border-color: {t['line']} !important;
    }}
    [data-baseweb="input"] input, [data-baseweb="base-input"] input, textarea {{
      color: {t['text']} !important;
    }}
    [data-baseweb="popover"] > div, [role="listbox"] {{
      background-color: {t['surface']} !important;
      color: {t['text']} !important;
      border: 1px solid {t['line']} !important;
    }}
    [role="option"]:hover {{
      background-color: {t['hover_bg']} !important;
    }}
    .stButton > button, .stDownloadButton > button {{
      background-color: {t['surface']};
      color: {t['text']};
    }}
    [data-testid="stTabs"] [role="tab"] {{
      color: {t['muted']};
    }}
    [data-testid="stTabs"] [role="tab"][aria-selected="true"] {{
      color: {t['ink']};
    }}
    [data-testid="stExpander"] {{
      background-color: {t['surface']};
      border: 1px solid {t['line']};
      border-radius: 8px;
    }}
    """
    if t["is_dark"]
    else ""
)

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500..800&family=Hanken+Grotesk:wght@400;500;600;700&display=swap');

:root {{
  --ink: {t['ink']}; --gold: {t['gold']}; --bg: {t['bg']}; --surface: {t['surface']};
  --text: {t['text']}; --muted: {t['muted']}; --line: {t['line']};
  --good: {t['good']}; --bad: {t['bad']}; --warn: {t['warn']};
  --hover-bg: {t['hover_bg']}; --bar-track: {t['bar_track']};
}}

html, body, .stApp, .stApp p, .stApp label, .stApp button, .stApp input,
.stApp textarea, [data-baseweb="select"] div, [data-testid="stMarkdownContainer"] {{
  font-family: 'Hanken Grotesk', system-ui, -apple-system, sans-serif;
}}
.stApp h1, .stApp h2, .stApp h3, .page-head h1, .sec-title, .brand-name,
.cell-value, .side-bal .v {{
  font-family: 'Bricolage Grotesque', 'Hanken Grotesk', sans-serif;
}}
.stApp {{ background: var(--bg); color: var(--text); }}
#MainMenu, footer {{ visibility: hidden; }}
header[data-testid="stHeader"] {{ background: transparent; }}
.block-container {{ padding-top: 1.5rem; padding-bottom: 4rem; max-width: 1180px; }}
*:focus-visible {{ outline: 2px solid var(--gold) !important; outline-offset: 2px; }}

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] {{ background: var(--surface); border-right: 1px solid var(--line); }}
[data-testid="stSidebar"] > div:first-child {{ padding-top: .8rem; }}

/* Brand */
.brand {{
  border-left: 3px solid var(--gold);
  padding: .15rem 0 .15rem .85rem;
  margin: .4rem .4rem 1.6rem;
}}
.brand-name {{
  color: var(--ink);
  font-size: 1.5rem;
  font-weight: 700;
  line-height: 1.1;
  letter-spacing: -.02em;
}}
.brand-sub {{
  color: var(--muted);
  font-size: .86rem;
  line-height: 1.45;
  margin-top: .5rem;
  max-width: 24ch;
}}

/* Navigation */
[data-testid="stSidebar"] [role="radiogroup"] {{ gap: .15rem; }}
[data-testid="stSidebar"] [role="radiogroup"] label {{
  width: 100%; padding: .6rem .85rem; border-radius: 6px; cursor: pointer;
  transition: background .15s ease; }}
[data-testid="stSidebar"] [role="radiogroup"] label > div:first-child {{ display: none !important; }}
[data-testid="stSidebar"] [role="radiogroup"] label p {{
  color: var(--muted); font-weight: 500; font-size: .95rem; margin: 0; }}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {{ background: var(--hover-bg); }}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {{
  background: var(--hover-bg) !important; box-shadow: inset 3px 0 0 var(--gold) !important; }}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p {{
  color: var(--ink); font-weight: 700; }}

/* Current balance */
.side-bal {{ margin-top: 1.6rem; padding: 1rem .4rem 0; border-top: 1px solid var(--line); }}
.side-bal .l {{ color: var(--muted); font-size: .8rem; }}
.side-bal .v {{ color: var(--ink); font-weight: 700; font-size: 1.35rem; margin-top: 2px;
  font-variant-numeric: tabular-nums; }}

/* ---------- Top-right theme picker & page header ---------- */
.st-key-top_theme [data-testid="stSelectbox"] {{ max-width: 150px; margin-left: auto; }}
.st-key-top_theme [data-baseweb="select"] > div {{ min-height: 2rem; }}
.st-key-top_theme [data-testid="stSelectbox"] svg {{ width: .9rem; height: .9rem; }}

.page-head {{ margin-bottom: 1.5rem; }}
.page-head h1 {{ font-size: 2.1rem; font-weight: 700; letter-spacing: -.025em;
  margin: 0; padding: 0; color: var(--ink); line-height: 1.15; }}
.page-head p {{ color: var(--muted); margin: .35rem 0 0; font-size: 1rem; max-width: 60ch; }}
.sec {{ border-top: 2px solid var(--ink); padding-top: .75rem; margin-bottom: .6rem; }}
.sec-title {{ font-size: 1.1rem; font-weight: 700; margin: 0; color: var(--text); letter-spacing: -.01em; }}
.sec-sub {{ color: var(--muted); font-size: .86rem; margin: .1rem 0 0; }}
.muted {{ color: var(--muted); }}

/* ---------- Figure band ---------- */
.band {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  background: var(--surface); border: 1px solid var(--line); border-radius: 10px; overflow: hidden;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04); }}
.band.dash {{ grid-template-columns: repeat(5, 1fr); }}
.cell {{ padding: 1rem 1.2rem; border-left: 1px solid var(--line); transition: background .15s ease; }}
.cell:hover {{ background: var(--hover-bg); }}
.cell:first-child {{ border-left: none; }}
.cell-label {{ color: var(--muted); font-size: .85rem; font-weight: 500; }}
.cell-value {{ font-size: 1.5rem; font-weight: 700; margin-top: .2rem; color: var(--text);
  font-variant-numeric: tabular-nums; letter-spacing: -.015em; }}
.cell-hint {{ color: var(--muted); font-size: .8rem; margin-top: .25rem; }}
.cell.good .cell-value {{ color: var(--good); }}
.cell.bad .cell-value {{ color: var(--bad); }}
@media (max-width: 900px) {{
  .band.dash {{ grid-template-columns: 1fr 1fr; }}
}}
@media (max-width: 640px) {{
  .cell {{ border-left: none; border-top: 1px solid var(--line); }}
  .cell:first-child {{ border-top: none; }}
}}

/* ---------- Ledger ---------- */
.ledger .lhead, .ledger .lrow {{ display: grid; align-items: center; gap: .8rem;
  grid-template-columns: 5.8rem 1fr 6.6rem 6.6rem 7.2rem; }}
.ledger .lhead {{ color: var(--muted); font-size: .8rem; font-weight: 600; padding: .35rem 0 .5rem;
  border-bottom: 1px solid var(--line); }}
.ledger .lrow {{ padding: .7rem .35rem; border-bottom: 1px solid var(--line); border-radius: 4px;
  transition: background .12s ease; }}
.ledger .lrow:hover {{ background: var(--hover-bg); }}
.ledger .lrow:last-child {{ border-bottom: none; }}
.ld {{ color: var(--muted); font-size: .84rem; font-variant-numeric: tabular-nums; }}
.lt {{ font-weight: 600; font-size: .95rem; color: var(--text); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.lmain {{ min-width: 0; }}
.ls {{ color: var(--muted); font-size: .8rem; display: flex; align-items: center; gap: .4rem; margin-top: 1px; }}
.ls i, .brow-name i {{ display: inline-block; width: 9px; height: 9px; border-radius: 2px; flex-shrink: 0; }}
.num {{ text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; font-size: .93rem; }}
.num.in {{ color: var(--good); font-weight: 600; }}
.num.out {{ color: var(--bad); font-weight: 600; }}
.num.bal {{ color: var(--text); font-weight: 600; }}
.c-amt {{ display: none; }}
.ledger.compact .lhead {{ display: none; }}
.ledger.compact .lrow {{ grid-template-columns: 5.2rem 1fr auto; }}
.ledger.compact .c-in, .ledger.compact .c-out, .ledger.compact .c-bal {{ display: none; }}
.ledger.compact .c-amt {{ display: block; }}
@media (max-width: 720px) {{
  .ledger .lhead {{ display: none; }}
  .ledger .lrow {{ grid-template-columns: 4.6rem 1fr auto; }}
  .ledger .c-in, .ledger .c-out, .ledger .c-bal {{ display: none; }}
  .ledger .c-amt {{ display: block; }}
}}

/* ---------- Budgets ---------- */
.brow {{ padding: .7rem 0; border-bottom: 1px solid var(--line); }}
.brow:last-child {{ border-bottom: none; }}
.brow-head, .brow-foot {{ display: flex; justify-content: space-between; align-items: center; gap: .6rem; }}
.brow-name {{ font-weight: 600; color: var(--text); display: flex; align-items: center; gap: .5rem; }}
.bar {{ height: 6px; background: var(--bar-track); border-radius: 999px; overflow: hidden; margin-top: .5rem; }}
.fill {{ height: 100%; border-radius: 999px; }}
.fill.ok {{ background: var(--good); }}
.fill.warn {{ background: var(--warn); }}
.fill.over {{ background: var(--bad); }}
.brow-status {{ font-size: .82rem; font-weight: 700; }}
.brow-status.ok {{ color: var(--good); }}
.brow-status.warn {{ color: {t['warn_text']}; }}
.brow-status.over {{ color: var(--bad); }}
.brow-foot {{ margin-top: .5rem; color: var(--muted); font-size: .85rem; font-variant-numeric: tabular-nums; }}

/* ---------- Insights and empty states ---------- */
.insight {{ border-left: 3px solid var(--gold); background: var(--surface); color: var(--text);
  border-radius: 0 8px 8px 0; padding: .85rem 1.1rem; margin-bottom: .6rem; line-height: 1.55; max-width: 75ch;
  box-shadow: 0 1px 2px rgba(0,0,0,0.03); }}
.empty {{ border: 1.5px dashed var(--line); border-radius: 10px; padding: 2.2rem 1.5rem; text-align: left;
  background: var(--surface); margin-bottom: .8rem; }}
.empty .t {{ font-weight: 700; font-size: 1.1rem; font-family: 'Bricolage Grotesque', sans-serif; color: var(--ink); }}
.empty .s {{ color: var(--muted); margin-top: .25rem; max-width: 55ch; }}

/* ---------- Forms and widgets ---------- */
[class*="st-key-card"] {{ background: var(--surface); border: 1px solid var(--line);
  border-radius: 10px; padding: 1.25rem 1.4rem; box-shadow: 0 1px 3px rgba(0, 0, 0, 0.03); }}
[data-testid="stWidgetLabel"] p {{ font-weight: 600; font-size: .88rem; color: var(--text); }}
[data-baseweb="input"], [data-baseweb="select"] > div, [data-baseweb="base-input"], textarea {{
  border-radius: 8px !important; }}
[data-testid="stForm"] {{ border: none; padding: 0; }}
.stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {{
  border-radius: 8px; font-weight: 600; padding: .55rem 1.2rem; border: 1px solid var(--line); }}
button[kind="primary"], button[data-testid="stBaseButton-primary"],
button[data-testid="stBaseButton-primaryFormSubmit"] {{
  background: var(--ink) !important; color: {t['btn_text']} !important; border: none !important; }}
button[kind="primary"]:hover, button[data-testid="stBaseButton-primary"]:hover,
button[data-testid="stBaseButton-primaryFormSubmit"]:hover {{
  background: {t['ink_hover']} !important; color: {t['btn_text']} !important; }}
.st-key-delete_btn button {{ background: var(--bad) !important; color: #fff !important; border: none !important; }}
.st-key-delete_btn button:hover {{ opacity: 0.9; }}
[data-testid="stTabs"] [role="tab"] {{ font-weight: 600; }}
[data-testid="stDataFrame"] {{ border-radius: 8px; overflow: hidden; border: 1px solid var(--line); }}

{DARK_WIDGET_CSS}

@media (prefers-reduced-motion: reduce) {{ * {{ transition: none !important; }} }}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ------------------------------------------------------------------
# HELPERS
# ------------------------------------------------------------------
esc = html.escape


def inr(amount):
    """Format a number in Indian grouping, e.g. ₹1,25,000.00"""
    amount = float(amount or 0)
    sign = "-" if amount < 0 else ""
    whole, frac = f"{abs(amount):.2f}".split(".")
    if len(whole) > 3:
        head, tail = whole[:-3], whole[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        whole = ",".join(parts + [tail])
    return f"{sign}₹{whole}.{frac}"


def page_header(title, caption):
    with st.container(key="top_theme"):
        _, theme_col = st.columns([8, 1])
        with theme_col:
            st.selectbox(
                "Theme",
                list(THEMES.keys()),
                key="theme_choice",
                label_visibility="collapsed",
            )
    st.markdown(
        f'<div class="page-head"><h1>{title}</h1><p>{caption}</p></div>',
        unsafe_allow_html=True,
    )


def section(title, subtitle=""):
    sub = f'<p class="sec-sub">{subtitle}</p>' if subtitle else ""
    st.markdown(
        f'<div class="sec"><p class="sec-title">{title}</p>{sub}</div>',
        unsafe_allow_html=True,
    )


def band(items, cls=""):
    """One strip of figures. items: (label, value, hint, tone); tone is good, bad or ''."""
    cells = []
    for label, value, *rest in items:
        hint = rest[0] if len(rest) > 0 else ""
        tone = rest[1] if len(rest) > 1 else ""
        hint_html = f'<div class="cell-hint">{hint}</div>' if hint else ""
        cells.append(
            f'<div class="cell {tone}"><div class="cell-label">{label}</div>'
            f'<div class="cell-value">{value}</div>{hint_html}</div>'
        )
    return f'<div class="band {cls}">{"".join(cells)}</div>'


def empty_state(title, subtitle):
    st.markdown(
        f'<div class="empty"><div class="t">{title}</div><div class="s">{subtitle}</div></div>',
        unsafe_allow_html=True,
    )


def card(key):
    return st.container(key=f"card_{key}")


def flash(message):
    st.session_state["_flash"] = message


def go_to(page):
    st.session_state["nav"] = page


def pick(label, options, key):
    """Segmented control where available, horizontal radio otherwise."""
    if hasattr(st, "segmented_control"):
        choice = st.segmented_control(
            label, options, default=options[0], key=key, label_visibility="collapsed"
        )
        return choice or options[0]
    return st.radio(label, options, horizontal=True, key=key, label_visibility="collapsed")


def prepare(raw):
    """Clean copy for display and calculations. Modules still get the raw df."""
    v = raw.copy()
    v["Date"] = pd.to_datetime(v["Date"], errors="coerce")
    v["Amount"] = pd.to_numeric(v["Amount"], errors="coerce").fillna(0.0)
    v["Description"] = v["Description"].fillna("").astype(str)
    return v.sort_values(["Date", "ID"], ascending=False).reset_index(drop=True)


def with_balance(v):
    """Add a running balance, then return rows newest first."""
    asc = v.sort_values(["Date", "ID"], na_position="first").copy()
    signed = asc["Amount"].where(asc["Type"] == "Income", -asc["Amount"])
    asc["Balance"] = signed.cumsum()
    return asc.sort_values(["Date", "ID"], ascending=False, na_position="last").reset_index(drop=True)


def ledger(rows, limit=None, compact=False):
    """Passbook-style rows: Date, Details, Money in, Money out, Balance."""
    if rows.empty:
        return '<p class="muted">Nothing here yet.</p>'
    shown = rows if limit is None else rows.head(limit)
    has_balance = "Balance" in shown.columns
    out = []
    if not compact:
        out.append(
            '<div class="lhead"><span>Date</span><span>Details</span>'
            '<span class="num">Money in</span><span class="num">Money out</span>'
            '<span class="num">Balance</span></div>'
        )
    for _, r in shown.iterrows():
        cat = str(r["Category"])
        color = CAT_COLORS.get(cat, MUTED)
        title = esc(r["Description"].strip() or cat)
        when = r["Date"].strftime("%d %b %Y") if pd.notna(r["Date"]) else "No date"
        is_income = r["Type"] == "Income"
        money = inr(r["Amount"])
        c_in = f"+{money}" if is_income else ""
        c_out = "" if is_income else money
        bal = inr(r["Balance"]) if has_balance else ""
        out.append(
            f'<div class="lrow"><div class="ld">{when}</div>'
            f'<div class="lmain"><div class="lt">{title}</div>'
            f'<div class="ls"><i style="background:{color}"></i>{esc(cat)}</div></div>'
            f'<div class="num in c-in">{c_in}</div><div class="num out c-out">{c_out}</div>'
            f'<div class="num bal c-bal">{bal}</div>'
            f'<div class="num c-amt {"in" if is_income else "out"}">{"+" if is_income else "-"}{money}</div></div>'
        )
    cls = "ledger compact" if compact else "ledger"
    return f'<div class="{cls}">{"".join(out)}</div>'


def balance_sparkline(stmt_df):
    """Interactive area sparkline showing running balance progression."""
    ordered = stmt_df.dropna(subset=["Date"]).sort_values(["Date", "ID"]).copy()
    if len(ordered) < 2:
        return None
    ordered["FormattedBal"] = ordered["Balance"].apply(inr)
    ordered["Label"] = ordered["Description"].replace("", pd.NA).fillna(ordered["Category"])

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=ordered["Date"],
            y=ordered["Balance"],
            mode="lines+markers",
            line=dict(color=INK, width=2.5, shape="spline"),
            marker=dict(size=6, color=GOLD, line=dict(color=t["surface"], width=1.5)),
            fill="tozeroy",
            fillcolor=t["spark_fill"],
            customdata=ordered[["FormattedBal", "Label"]],
            hovertemplate="<b>%{x|%d %b %Y}</b><br>%{customdata[1]}<br>Balance: <b>%{customdata[0]}</b><extra></extra>",
        )
    )
    fig.update_layout(
        font=dict(family="Hanken Grotesk, sans-serif", color=TEXT),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=5, r=5, t=10, b=5),
        height=240,
        showlegend=False,
        hovermode="x unified",
        hoverlabel=dict(
            bgcolor=t["surface"],
            bordercolor=INK,
            font_family="Hanken Grotesk, sans-serif",
            font_color=TEXT,
        ),
    )
    fig.update_xaxes(showgrid=False, tickformat="%d %b", tickfont=dict(size=11, color=MUTED))
    fig.update_yaxes(gridcolor=t["line"], zeroline=False, tickprefix="₹", tickfont=dict(size=11, color=MUTED))
    return fig


def style_fig(fig, height=420, time_series=False):
    """Apply active theme styling and enhanced interactivity to analytics charts."""
    fig.update_layout(
        font=dict(family="Hanken Grotesk, sans-serif", color=TEXT),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=35, b=10),
        height=height,
        colorway=PALETTE,
        hovermode="x unified" if time_series else "closest",
        legend=dict(orientation="h", y=-0.18, font=dict(color=TEXT)),
        hoverlabel=dict(
            bgcolor=t["surface"],
            bordercolor=INK,
            font_family="Hanken Grotesk, sans-serif",
            font_color=TEXT,
        ),
    )
    fig.update_xaxes(gridcolor=t["line"], zeroline=False, tickfont=dict(color=MUTED), title_font=dict(color=TEXT))
    fig.update_yaxes(gridcolor=t["line"], zeroline=False, tickfont=dict(color=MUTED), title_font=dict(color=TEXT))

    if time_series:
        fig.update_xaxes(
            rangeselector=dict(
                buttons=[
                    dict(count=1, label="1M", step="month", stepmode="backward"),
                    dict(count=3, label="3M", step="month", stepmode="backward"),
                    dict(count=6, label="6M", step="month", stepmode="backward"),
                    dict(step="all", label="All"),
                ],
                bgcolor=t["surface"],
                activecolor=INK,
                bordercolor=t["line"],
                borderwidth=1,
                font=dict(color=TEXT, size=11),
            ),
            rangeslider=dict(visible=True, thickness=0.06, bgcolor=t["hover_bg"]),
        )
    return fig


# ------------------------------------------------------------------
# DATA
# ------------------------------------------------------------------
def load_data():
    records = get_transactions()
    columns = ["ID", "Date", "Type", "Category", "Amount", "Description"]
    return pd.DataFrame(records, columns=columns)


df = load_data()
view = prepare(df)
statement = with_balance(view) if not view.empty else view

income_total = view.loc[view["Type"] == "Income", "Amount"].sum()
expense_total = view.loc[view["Type"] == "Expense", "Amount"].sum()
balance_total = income_total - expense_total

# ------------------------------------------------------------------
# SIDEBAR
# ------------------------------------------------------------------
with st.sidebar:
    st.markdown(
        '<div class="brand">'
        '<div class="brand-name">Smart Expense Tracker</div>'
        '<div class="brand-sub">Know where every rupee went.</div>'
        '</div>',
        unsafe_allow_html=True,
    )
    menu = st.radio("Navigation", NAV, key="nav", label_visibility="collapsed")
    st.markdown(
        f'<div class="side-bal"><div class="l">Current balance</div>'
        f'<div class="v">{inr(balance_total)}</div></div>',
        unsafe_allow_html=True,
    )

_msg = st.session_state.pop("_flash", None)
if _msg:
    st.toast(_msg, icon="✅")


# ------------------------------------------------------------------
# DASHBOARD
# ------------------------------------------------------------------
if menu == "Dashboard":
    page_header("Overview", "Your balance, recent activity and where the money went.")

    if view.empty:
        empty_state(
            "No transactions yet",
            "Record your first income or expense and your statement will start building here.",
        )
        st.button("Add a transaction", type="primary", on_click=go_to, args=("Add Transaction",))
    else:
        expenses_df = view[view["Type"] == "Expense"]
        now = pd.Timestamp.today()
        prev = now.replace(day=1) - pd.Timedelta(days=1)

        this_month = expenses_df[
            (expenses_df["Date"].dt.year == now.year) & (expenses_df["Date"].dt.month == now.month)
        ]["Amount"].sum()
        last_month = expenses_df[
            (expenses_df["Date"].dt.year == prev.year) & (expenses_df["Date"].dt.month == prev.month)
        ]["Amount"].sum()

        if last_month > 0:
            change = (this_month - last_month) / last_month * 100
            month_hint = f"{abs(change):.0f}% {'more' if change > 0 else 'less'} than last month"
        else:
            month_hint = "Nothing spent last month"

        savings_rate = (balance_total / income_total * 100) if income_total > 0 else None

        st.markdown(
            band(
                [
                    ("Balance", inr(balance_total), "Money in minus money out"),
                    ("Money in", inr(income_total), "", "good"),
                    ("Money out", inr(expense_total), "", "bad"),
                    ("Spent this month", inr(this_month), month_hint),
                    (
                        "Savings rate",
                        f"{savings_rate:.0f}%" if savings_rate is not None else "N/A",
                        "Share of income you keep" if savings_rate is not None else "Add income to see this",
                    ),
                ],
                cls="dash",
            ),
            unsafe_allow_html=True,
        )

        st.write("")
        left, right = st.columns([1.85, 1.05], gap="large")

        with left:
            section("Recent activity", "Latest 8 entries, with your running balance")
            st.markdown(ledger(statement, limit=8), unsafe_allow_html=True)

        with right:
            section("Balance trajectory", "Running balance over time")
            spark = balance_sparkline(statement)
            if spark is not None:
                st.plotly_chart(
                    spark,
                    use_container_width=True,
                    config={"displayModeBar": False},
                )
            else:
                st.caption("Add at least two dated transactions to view your balance trend.")


# ------------------------------------------------------------------
# ADD TRANSACTION
# ------------------------------------------------------------------
elif menu == "Add Transaction":
    page_header("Add transaction", "Record money in or money out in a few seconds.")

    left, right = st.columns([1.4, 1], gap="large")

    with left:
        with card("add"):
            transaction_type = pick("Type", ["Expense", "Income"], key="add_type")
            categories = INCOME_CATEGORIES if transaction_type == "Income" else EXPENSE_CATEGORIES

            with st.form("add_form", clear_on_submit=True):
                f1, f2 = st.columns(2)
                transaction_date = f1.date_input("Date", value=date.today(), format="DD/MM/YYYY")
                amount = f2.number_input("Amount (₹)", min_value=0.0, step=100.0, format="%.2f")

                category = st.selectbox("Category", categories, key=f"add_cat_{transaction_type}")
                description = st.text_input(
                    "Description", placeholder="e.g. Lunch with friends (optional)"
                )

                submitted = st.form_submit_button(
                    "Save transaction", type="primary", use_container_width=True
                )

                if submitted:
                    if amount <= 0:
                        st.error("Enter an amount greater than ₹0.")
                    else:
                        add_transaction(
                            str(transaction_date),
                            transaction_type,
                            category,
                            amount,
                            description,
                        )
                        flash(f"Transaction saved: {inr(amount)} under {category}.")
                        st.rerun()

    with right:
        section("Latest entries", "What you added most recently")
        st.markdown(ledger(view, limit=6, compact=True), unsafe_allow_html=True)


# ------------------------------------------------------------------
# TRANSACTION HISTORY
# ------------------------------------------------------------------
elif menu == "Transaction History":
    page_header("Transaction history", "Search, filter and download everything you have recorded.")

    if view.empty:
        empty_state("No transactions yet", "Add a transaction and it will show up here.")
        st.button("Add a transaction", type="primary", on_click=go_to, args=("Add Transaction",))
    else:
        f1, f2, f3 = st.columns([2, 1, 1.6])
        query = f1.text_input("Search", placeholder="Search by description or category")
        type_filter = f2.selectbox("Type", ["All", "Income", "Expense"])
        cat_filter = f3.multiselect("Category", sorted(view["Category"].unique()))

        valid_dates = view["Date"].dropna()
        min_d = valid_dates.min().date() if not valid_dates.empty else date.today()
        max_d = valid_dates.max().date() if not valid_dates.empty else date.today()
        date_range = st.date_input(
            "Date range", value=(min_d, max_d), min_value=min_d, max_value=max_d,
            format="DD/MM/YYYY",
        )

        filtered = view.copy()
        if query:
            q = query.lower()
            filtered = filtered[
                filtered["Description"].str.lower().str.contains(q, regex=False)
                | filtered["Category"].str.lower().str.contains(q, regex=False)
            ]
        if type_filter != "All":
            filtered = filtered[filtered["Type"] == type_filter]
        if cat_filter:
            filtered = filtered[filtered["Category"].isin(cat_filter)]
        if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
            start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
            filtered = filtered[(filtered["Date"] >= start) & (filtered["Date"] <= end)]

        f_income = filtered.loc[filtered["Type"] == "Income", "Amount"].sum()
        f_expense = filtered.loc[filtered["Type"] == "Expense", "Amount"].sum()

        st.markdown(
            band(
                [
                    ("Transactions shown", f"{len(filtered):,}"),
                    ("Money in", inr(f_income), "", "good"),
                    ("Money out", inr(f_expense), "", "bad"),
                ]
            ),
            unsafe_allow_html=True,
        )

        st.write("")
        if filtered.empty:
            empty_state("No matches", "Try a different search or widen the filters.")
        else:
            st.dataframe(
                filtered,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "ID": st.column_config.NumberColumn("ID", width="small"),
                    "Date": st.column_config.DateColumn("Date", format="DD MMM YYYY"),
                    "Amount": st.column_config.NumberColumn("Amount", format="₹%.2f"),
                },
            )

            export = filtered.copy()
            export["Date"] = export["Date"].dt.strftime("%Y-%m-%d")
            st.download_button(
                "Download CSV",
                export.to_csv(index=False).encode("utf-8"),
                "expense_report.csv",
                "text/csv",
                type="primary",
            )


# ------------------------------------------------------------------
# MANAGE TRANSACTIONS
# ------------------------------------------------------------------
elif menu == "Manage Transactions":
    page_header("Manage transactions", "Edit or delete an entry.")

    if view.empty:
        empty_state("No transactions yet", "Add a transaction first, then come back to edit it.")
        st.button("Add a transaction", type="primary", on_click=go_to, args=("Add Transaction",))
    else:
        lookup = {
            int(r["ID"]): (
                f"#{int(r['ID'])}  {r['Date']:%d %b %Y}  {r['Category']}  {inr(r['Amount'])}"
                if pd.notna(r["Date"])
                else f"#{int(r['ID'])}  {r['Category']}  {inr(r['Amount'])}"
            )
            for _, r in view.iterrows()
        }

        transaction_id = st.selectbox(
            "Choose a transaction",
            list(lookup.keys()),
            format_func=lambda i: lookup[i],
        )
        selected = view[view["ID"] == transaction_id].iloc[0]

        with card("edit"):
            section("Edit details")
            with st.form("edit_form"):
                e1, e2 = st.columns(2)
                new_date = e1.date_input(
                    "Date",
                    value=selected["Date"].date() if pd.notna(selected["Date"]) else date.today(),
                    format="DD/MM/YYYY",
                )
                new_type = e2.selectbox(
                    "Type",
                    ["Income", "Expense"],
                    index=["Income", "Expense"].index(selected["Type"]),
                )

                cat_options = list(ALL_CATEGORIES)
                if selected["Category"] not in cat_options:
                    cat_options.append(selected["Category"])

                e3, e4 = st.columns(2)
                new_category = e3.selectbox(
                    "Category", cat_options, index=cat_options.index(selected["Category"])
                )
                new_amount = e4.number_input(
                    "Amount (₹)", min_value=0.01, value=max(float(selected["Amount"]), 0.01), step=100.0
                )
                new_description = st.text_input("Description", value=selected["Description"])

                if st.form_submit_button("Update transaction", type="primary"):
                    update_transaction(
                        int(transaction_id),
                        str(new_date),
                        new_type,
                        new_category,
                        new_amount,
                        new_description,
                    )
                    flash("Transaction updated.")
                    st.rerun()

        st.write("")
        with st.expander("Delete this transaction"):
            st.caption("This removes the entry permanently.")
            confirm = st.checkbox("Yes, delete this transaction")
            with st.container(key="delete_btn"):
                if st.button("Delete transaction", disabled=not confirm):
                    delete_transaction(int(transaction_id))
                    flash("Transaction deleted.")
                    st.rerun()


# ------------------------------------------------------------------
# FINANCIAL ANALYTICS
# ------------------------------------------------------------------
elif menu == "Financial Analytics":
    page_header("Financial analytics", "Understand your spending habits.")

    if df.empty:
        empty_state("Nothing to analyse yet", "Add a few transactions to unlock charts and insights.")
        st.button("Add a transaction", type="primary", on_click=go_to, args=("Add Transaction",))
    else:
        st.markdown(
            band(
                [
                    ("Money in", inr(income_total), "", "good"),
                    ("Money out", inr(expense_total), "", "bad"),
                    ("Net balance", inr(balance_total), "", "good" if balance_total >= 0 else "bad"),
                ]
            ),
            unsafe_allow_html=True,
        )
        st.write("")

        tab1, tab2, tab3, tab4 = st.tabs(
            ["Expense split", "Monthly comparison", "Spending trend", "Insights"]
        )

        with tab1:
            fig1 = category_analysis(df)
            if fig1:
                st.plotly_chart(style_fig(fig1, 440), use_container_width=True)
            else:
                st.info("No expense records available.")

        with tab2:
            fig2 = monthly_analysis(df)
            if fig2:
                fig2.update_layout(barmode="group", bargap=0.22)
                st.plotly_chart(style_fig(fig2, 440), use_container_width=True)
            else:
                st.info("Not enough data for a monthly comparison yet.")

        with tab3:
            fig3 = spending_trend(df)
            if fig3:
                st.plotly_chart(
                    style_fig(fig3, 460, time_series=True),
                    use_container_width=True,
                )
            else:
                st.info("Not enough data to show a trend yet.")

        with tab4:
            insights = generate_insights(df)
            if not insights:
                st.info("Insights will appear once you have more transactions.")
            for text in insights:
                safe = esc(str(text))
                safe = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", safe)
                st.markdown(f'<div class="insight">{safe}</div>', unsafe_allow_html=True)


# ------------------------------------------------------------------
# BUDGET MANAGEMENT
# ------------------------------------------------------------------
elif menu == "Budget Management":
    page_header("Budget management", "Set monthly limits and see how much of each is left.")

    this_period = pd.Timestamp.today().to_period("M")
    month_options = [str(p) for p in pd.period_range(this_period - 6, this_period + 3, freq="M")]
    month = st.selectbox(
        "Budget month",
        month_options,
        index=month_options.index(str(this_period)),
        format_func=lambda m: pd.Period(m).strftime("%B %Y"),
    )

    left, right = st.columns([1, 1.7], gap="large")

    with left:
        with card("budget_form"):
            section("Set a budget", "Saving again for the same category updates it")
            with st.form("budget_form"):
                category = st.selectbox("Category", EXPENSE_CATEGORIES)
                amount = st.number_input("Monthly budget (₹)", min_value=0.0, step=500.0, format="%.2f")

                if st.form_submit_button("Save budget", type="primary", use_container_width=True):
                    if amount <= 0:
                        st.error("Enter a budget greater than ₹0.")
                    else:
                        set_budget(month, category, amount)
                        flash(f"Budget saved for {category}.")
                        st.rerun()

    with right:
        summary = get_budget_summary(month, df)

        if summary.empty:
            empty_state(
                "No budgets for this month",
                "Pick a category on the left and set a limit to start tracking.",
            )
        else:
            total_budget = float(summary["amount"].sum())
            total_spent = float(summary["spent"].sum())
            total_left = total_budget - total_spent

            st.markdown(
                band(
                    [
                        ("Total budget", inr(total_budget)),
                        ("Spent", inr(total_spent)),
                        (
                            "Left" if total_left >= 0 else "Over by",
                            inr(abs(total_left)),
                            "",
                            "good" if total_left >= 0 else "bad",
                        ),
                    ]
                ),
                unsafe_allow_html=True,
            )
            st.write("")
            section(pd.Period(month).strftime("%B %Y"), "Spending against each limit")

            rows_html = []
            for _, row in summary.iterrows():
                pct = float(row["percentage"]) if pd.notna(row["percentage"]) else 0.0
                remaining = float(row["remaining"])

                if pct >= 100:
                    status, label = "over", "Over budget"
                elif pct >= 80:
                    status, label = "warn", "Close to limit"
                else:
                    status, label = "ok", "On track"

                left_text = (
                    f"Over by {inr(abs(remaining))}" if remaining < 0 else f"{inr(remaining)} left"
                )
                cat = str(row["category"])
                color = CAT_COLORS.get(cat, MUTED)

                rows_html.append(
                    f'<div class="brow"><div class="brow-head">'
                    f'<span class="brow-name"><i style="background:{color}"></i>{esc(cat)}</span>'
                    f'<span class="brow-status {status}">{label}</span></div>'
                    f'<div class="bar"><div class="fill {status}" style="width:{min(pct, 100):.0f}%"></div></div>'
                    f'<div class="brow-foot"><span>{inr(row["spent"])} of {inr(row["amount"])}</span>'
                    f'<span>{left_text}</span></div></div>'
                )
            st.markdown("".join(rows_html), unsafe_allow_html=True)


# ------------------------------------------------------------------
# EXPORT REPORTS
# ------------------------------------------------------------------
elif menu == "Export Reports":
    page_header("Export reports", "Download your financial report as an Excel file.")

    if view.empty:
        empty_state("Nothing to export yet", "Add some transactions and your report will be ready here.")
        st.button("Add a transaction", type="primary", on_click=go_to, args=("Add Transaction",))
    else:
        st.markdown(
            band(
                [
                    ("Transactions", f"{len(view):,}"),
                    ("Money in", inr(income_total), "", "good"),
                    ("Money out", inr(expense_total), "", "bad"),
                ]
            ),
            unsafe_allow_html=True,
        )
        st.write("")

        with card("export"):
            section("Excel report", "Includes all transactions")
            if st.button("Generate Excel report", type="primary"):
                with st.spinner("Building your report..."):
                    file_path = generate_excel_report(df)
                    with open(file_path, "rb") as file:
                        st.session_state["excel_data"] = file.read()

            if "excel_data" in st.session_state:
                st.success("Your report is ready.")
                st.download_button(
                    label="Download Excel report",
                    data=st.session_state["excel_data"],
                    file_name="Smart_Expense_Report.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )

        st.write("")
        with st.expander("Preview data"):
            st.dataframe(
                view,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Date": st.column_config.DateColumn("Date", format="DD MMM YYYY"),
                    "Amount": st.column_config.NumberColumn("Amount", format="₹%.2f"),
                },
            )

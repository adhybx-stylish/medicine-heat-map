import base64
import calendar

import pandas as pd
import plotly.express as px
import streamlit as st

from heat import EA_DEFAULT, ageing_factor, mkt

st.set_page_config(page_title="Medicine Heat Map of India", page_icon="🌡️", layout="wide")

MONTHS = list(calendar.month_abbr)[1:]
FULL_MONTHS = list(calendar.month_name)[1:]
INK, MUTED, HEAT, COOL, CREAM = "#1C1B19", "#6B675E", "#B23A21", "#2F5D7C", "#F1ECE2"

ISOTHERMS = base64.b64encode(open("isotherms.svg", "rb").read()).decode()

st.html("""<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,500&display=swap');
:root { --ink:#1C1B19; --muted:#6B675E; --rule:#DDD7CA; --heat:#B23A21; --cool:#2F5D7C; }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stApp"] {
  background:
    radial-gradient(ellipse 55% 45% at 92% 0%, rgba(178,58,33,.10), transparent 70%),
    radial-gradient(ellipse 45% 40% at 0% 100%, rgba(47,93,124,.08), transparent 70%),
    #F6F3EC;
}
[data-testid="stApp"]::before {
  content: ""; position: fixed; inset: -60px; pointer-events: none; z-index: 0;
  background: url("data:image/svg+xml;base64,ISO") center / cover no-repeat;
  animation: drift 40s ease-in-out infinite alternate;
}
@keyframes drift { from { transform: translate(0, 0) scale(1); } to { transform: translate(-30px, 20px) scale(1.04); } }
[data-testid="stAppViewContainer"], [data-testid="stMain"] { background: transparent; position: relative; z-index: 1; }
[data-testid="stMainBlockContainer"] { max-width: 1120px; padding-top: 3rem; }

@keyframes rise { from { opacity: 0; transform: translateY(12px); } to { opacity: 1; transform: none; } }
@keyframes fill { from { transform: scaleX(0); } to { transform: scaleX(1); } }

.hero { animation: rise .8s cubic-bezier(.2,.7,.1,1) both; }
.eyebrow { font-family: 'IBM Plex Mono', monospace; font-size: .72rem; letter-spacing: .16em;
           text-transform: uppercase; color: var(--muted); }
.title { font-family: 'Newsreader', Georgia, serif; font-weight: 500; color: var(--ink);
         font-size: clamp(2.5rem, 5.5vw, 4rem); line-height: 1.02; letter-spacing: -.02em; margin: .7rem 0 1rem; }
.title em { color: var(--heat); font-style: italic; }
.lede { font-size: 1.08rem; line-height: 1.6; color: #3A3833; max-width: 46rem; }
.byline { font-family: 'IBM Plex Mono', monospace; font-size: .76rem; color: var(--muted); margin-top: 1rem; }
.thermo { height: 3px; background: var(--rule); margin: 1.8rem 0 .6rem; border-radius: 2px; overflow: hidden; }
.thermo span { display: block; height: 100%; transform-origin: left;
               background: linear-gradient(90deg, var(--cool), #D9CFBF 50%, var(--heat));
               animation: fill 1.8s cubic-bezier(.2,.7,.1,1) .3s both; }

.stats { display: grid; grid-template-columns: repeat(4, 1fr);
         border-top: 1px solid var(--rule); border-bottom: 1px solid var(--rule); margin: .6rem 0 1.4rem; }
.stat { padding: 1.1rem 1.3rem; border-left: 1px solid var(--rule); animation: rise .7s ease both; }
.stat:first-child { border-left: 0; padding-left: 0; }
.stat:nth-child(2) { animation-delay: .08s; } .stat:nth-child(3) { animation-delay: .16s; }
.stat:nth-child(4) { animation-delay: .24s; }
.stat .v { font-family: 'Newsreader', Georgia, serif; font-size: 2.2rem; line-height: 1; color: var(--ink); }
.stat .v small { font-size: 1rem; color: var(--muted); margin-left: .15rem; }
.stat.hot .v { color: var(--heat); }
.stat .l { font-size: .8rem; line-height: 1.4; color: var(--muted); margin-top: .5rem; }

.note { border-left: 2px solid var(--heat); background: #EFE9DD; padding: .6rem 1rem;
        border-radius: 0 4px 4px 0; font-size: .86rem; color: #4A463E; margin: .4rem 0 1rem; }
.sec { display: flex; align-items: baseline; gap: .8rem; margin: 1.8rem 0 .2rem; animation: rise .6s ease both; }
.sec .n { font-family: 'IBM Plex Mono', monospace; font-size: .75rem; color: var(--heat); }
.sec .h { font-family: 'Newsreader', Georgia, serif; font-size: 1.6rem; color: var(--ink); }
.sec-sub { font-size: .9rem; color: var(--muted); margin-bottom: .4rem; }

[data-testid="stPlotlyChart"], [data-testid="stDataFrame"] { animation: rise .8s ease .12s both; }
[data-testid="stTabs"] [role="tab"] p { font-size: .95rem; }
[data-testid="stTabs"] [role="tab"] { transition: color .2s ease; }

.footer { font-family: 'IBM Plex Mono', monospace; font-size: .72rem; color: var(--muted);
          border-top: 1px solid var(--rule); padding-top: 1rem; margin-top: 3.5rem; }
.footer a { color: var(--muted); }

@media (max-width: 760px) {
  .stats { grid-template-columns: repeat(2, 1fr); }
  .stat:nth-child(3) { border-left: 0; padding-left: 0; }
}
@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }
</style>""".replace("ISO", ISOTHERMS))


def html(s):
    st.markdown(s, unsafe_allow_html=True)


def section(n, title, sub=""):
    html(f'<div class="sec"><span class="n">{n}</span><span class="h">{title}</span></div>'
         + (f'<div class="sec-sub">{sub}</div>' if sub else ""))


def stats(items):
    cells = "".join(f'<div class="stat{" hot" if hot else ""}"><div class="v">{v}</div>'
                    f'<div class="l">{label}</div></div>' for v, label, hot in items)
    html(f'<div class="stats">{cells}</div>')


def style(fig, height):
    fig.update_layout(
        height=height, margin=dict(l=90, r=10, t=36, b=10),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="IBM Plex Sans, sans-serif", size=12, color="#3A3833"),
        hoverlabel=dict(bgcolor=INK, font=dict(family="IBM Plex Mono, monospace", color="#F6F3EC")),
        coloraxis_colorbar=dict(thickness=8, outlinewidth=0, len=.6,
                                tickfont=dict(family="IBM Plex Mono, monospace", size=10)))
    fig.update_xaxes(showgrid=False, ticks="", side="top")
    fig.update_yaxes(showgrid=False, ticks="", title=None, automargin=True)
    fig.update_xaxes(title=None, automargin=True)
    return fig


def plot(fig):
    st.plotly_chart(fig, width="stretch", theme=None, config={"displayModeBar": False})


@st.cache_data
def load():
    d = pd.read_csv("city_temps.csv.gz", parse_dates=["time"])
    d["month"] = d.time.dt.month
    return d


@st.cache_data
def summarise(ea, limit):
    d = load()
    by_city = d.groupby("city").temp_c
    monthly = d.groupby(["city", "month"]).temp_c.apply(lambda s: mkt(s, ea)).unstack()
    yearly = by_city.apply(lambda s: mkt(s, ea)).sort_values(ascending=False)
    hours = by_city.apply(lambda s: int((s > limit).sum()))
    ageing = by_city.apply(lambda s: ageing_factor(s, limit, ea))
    return monthly.loc[yearly.index], yearly, hours, ageing


data = load()
n_cities = data.city.nunique()

# ---------- Header ----------
html(f"""<div class="hero">
<div class="eyebrow">Physical Pharmaceutics &nbsp;·&nbsp; Data project &nbsp;·&nbsp; 2025 weather</div>
<div class="title">Medicine <em>Heat</em> Map of India</div>
<div class="lede">Most medicine strips say “Store below 25 °C” or “below 30 °C”. This project checks how often
the air in {n_cities} Indian cities crossed that line in 2025, hour by hour, and what it means for how fast medicines age.</div>
<div class="byline">Aditya Shivansh &nbsp;·&nbsp; B.Pharm, BIT Mesra</div>
<div class="thermo"><span></span></div>
</div>""")

c1, c2 = st.columns([1, 2], gap="large")
limit = c1.radio("Label limit", [30, 25], format_func=lambda x: f"Below {x} °C", horizontal=True)
ea = c2.slider("Activation energy of the drug (kJ/mol)", 50.0, 125.0, EA_DEFAULT, 0.001,
               help="83.144 is the customary value used for MKT. Real drugs differ.")

monthly, yearly, hours, ageing = summarise(ea, limit)
order = yearly.index
(hot_city, hot_month), hot_val = monthly.stack().idxmax(), monthly.stack().max()
over_cities = int((monthly > limit).any(axis=1).sum())

stats([
    (f"{len(data):,}", "hourly temperature readings analysed", False),
    (f"{over_cities}<small>/{n_cities}</small>", f"cities with at least one month above {limit} °C", True),
    (f"{hot_val:.1f}<small>°C</small>", f"hottest monthly MKT: {hot_city}, {FULL_MONTHS[hot_month - 1]}", True),
    (f"{hours.max():,}", f"hours above {limit} °C in {hours.idxmax()}", False),
])

html('<div class="note">These are <b>outdoor shade</b> temperatures, not the inside of any shop or home. '
     'Crossing a label limit does not prove a medicine has failed. Student project, not medical advice.</div>')

tab_all, tab_city, tab_room, tab_how = st.tabs(["Across India", "One city", "Your own readings", "Method"])

# ---------- Across India ----------
with tab_all:
    section("01", "Monthly mean kinetic temperature",
            f"Each square is one city in one month. Red means that month's MKT was above {limit} °C.")
    m = monthly.copy()
    m.columns = MONTHS
    fig = px.imshow(m.round(1), text_auto=".0f", aspect="auto", zmin=limit - 8, zmax=limit + 8,
                    color_continuous_scale=[[0, COOL], [0.5, CREAM], [1, HEAT]], labels={"color": "°C"})
    fig.update_traces(xgap=3, ygap=2, textfont=dict(family="IBM Plex Mono, monospace", size=10.5),
                      hovertemplate="<b>%{y}</b> · %{x}<br>MKT %{z:.1f} °C<extra></extra>")
    plot(style(fig, 60 + 27 * len(m)))

    section("02", "City ranking", "Sorted by yearly MKT, the single steady temperature with the same ageing effect.")
    table = pd.DataFrame({
        "City": order,
        "Yearly MKT": yearly.round(1).values,
        "Hours above": hours[order].values,
        "Months above": (monthly > limit).sum(axis=1)[order].values,
        "Ageing speed": ageing[order].values,
    })
    st.dataframe(table, hide_index=True, width="stretch", height=(len(table) + 1) * 35 + 3, column_config={
        "Yearly MKT": st.column_config.NumberColumn("Yearly MKT (°C)", format="%.1f"),
        "Hours above": st.column_config.ProgressColumn(f"Hours above {limit} °C", min_value=0,
                                                       max_value=8760, format="%d"),
        "Months above": st.column_config.NumberColumn(f"Months with MKT above {limit} °C"),
        "Ageing speed": st.column_config.NumberColumn(f"Ageing vs constant {limit} °C", format="%.2f×",
                                                      help=f"1.00× means the same as sitting at exactly {limit} °C"),
    })

# ---------- One city ----------
with tab_city:
    cities = sorted(data.city.unique())
    city = st.selectbox("City", cities, index=cities.index("Ranchi"))
    g = data[data.city == city]
    over = g.temp_c > limit
    best = monthly.loc[city]
    stats([
        (f"{yearly[city]:.1f}<small>°C</small>", "yearly mean kinetic temperature", yearly[city] > limit),
        (f"{over.sum():,}", f"hours above {limit} °C ({over.mean():.0%} of the year)", over.mean() > .1),
        (f"{ageing[city]:.2f}<small>×</small>", f"ageing speed vs a constant {limit} °C", ageing[city] > 1),
        (f"{best.max():.1f}<small>°C</small>", f"hottest month: {FULL_MONTHS[best.idxmax() - 1]}", best.max() > limit),
    ])

    section("03", "When in the day does it cross the limit?",
            f"Share of days in each month when that hour was above {limit} °C.")
    share = over.groupby([g.time.dt.hour, g.month]).mean().unstack() * 100
    share.columns = MONTHS
    fig = px.imshow(share, aspect="auto", zmin=0, zmax=100, labels={"color": "% days"},
                    color_continuous_scale=[[0, CREAM], [1, HEAT]])
    fig.update_traces(xgap=2, ygap=1, hovertemplate="%{x}, %{y}:00<br>%{z:.0f}% of days above<extra></extra>")
    fig = style(fig, 520)
    fig.update_yaxes(title=dict(text="Hour of day", font=dict(color=MUTED)), dtick=3, ticksuffix=":00")
    plot(fig)

# ---------- Your own readings ----------
with tab_room:
    section("04", "Measure your own shelf",
            "Put a cheap digital thermometer where medicines are kept, note it at regular times, "
            "save a CSV with columns time and temp_c, and upload it.")
    st.download_button("Download a blank template", "time,temp_c\n2026-12-12 08:00,\n2026-12-12 20:00,\n",
                       "readings_template.csv", "text/csv")
    up = st.file_uploader("Your readings", type="csv")
    if up:
        try:
            r = pd.read_csv(up)
            r["time"] = pd.to_datetime(r["time"], format="mixed")
            r["temp_c"] = pd.to_numeric(r["temp_c"])
            r = r.dropna(subset=["time", "temp_c"]).sort_values("time")
            if r.empty:
                raise ValueError("no complete rows")
        except Exception as e:
            st.error(f"Could not read the file ({e}). It needs the columns time and temp_c.")
        else:
            stats([
                (f"{mkt(r.temp_c, ea):.1f}<small>°C</small>", "MKT of your readings", mkt(r.temp_c, ea) > limit),
                (f"{(r.temp_c > limit).sum()}<small>/{len(r)}</small>", f"readings above {limit} °C", False),
                (f"{ageing_factor(r.temp_c, limit, ea):.2f}<small>×</small>", "ageing speed", False),
                (f"{r.temp_c.max():.1f}<small>°C</small>", "highest reading", r.temp_c.max() > limit),
            ])
            fig = px.line(r, x="time", y="temp_c", markers=True, labels={"time": "", "temp_c": "°C"})
            fig.update_traces(line=dict(color=HEAT, width=2), marker=dict(size=6))
            fig.add_hline(y=limit, line_dash="dot", line_color=MUTED,
                          annotation_text=f"label limit {limit} °C", annotation_font_color=MUTED)
            fig = style(fig, 380)
            fig.update_layout(margin=dict(l=50, r=10, t=10, b=30))
            fig.update_xaxes(side="bottom")
            fig.update_yaxes(showgrid=True, gridcolor="#E6E0D4")
            plot(fig)
            st.caption("Take readings at equal intervals, otherwise the MKT is biased.")

# ---------- Method ----------
with tab_how:
    section("05", "Mean kinetic temperature",
            "The single steady temperature that would cause the same degradation as the real, changing one. "
            "Hot hours count for more than cool ones.")
    st.latex(r"T_{MKT}=\frac{E_a/R}{-\ln\left(\frac{1}{n}\sum_{i=1}^{n}e^{-E_a/RT_i}\right)}")
    section("06", "Ageing speed", "The average Arrhenius rate divided by the rate at the label limit.")
    st.latex(r"\frac{1}{n}\sum_{i=1}^{n}e^{-\frac{E_a}{R}\left(\frac{1}{T_i}-\frac{1}{T_{label}}\right)}")
    section("07", "Limits of this study")
    st.markdown("""
- Outdoor air at 2 m from a weather model, not a thermometer inside a pharmacy.
- One year (2025), one point per city.
- Assumes degradation follows Arrhenius with one activation energy. Humidity and light are ignored.
""")

html('<div class="footer">Weather data: <a href="https://open-meteo.com/">Open-Meteo</a> (CC BY 4.0) '
     '&nbsp;·&nbsp; Built with Python, pandas, Plotly and Streamlit &nbsp;·&nbsp; Not medical advice</div>')

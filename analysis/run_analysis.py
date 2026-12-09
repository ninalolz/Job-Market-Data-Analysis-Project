"""Reads the MySQL tables with SQL, shapes the results with pandas, draws charts + a one-page dashboard with matplotlib.

  python analysis/run_analysis.py                       # Egypt, Data Analyst
  SCOPE=Worldwide python analysis/run_analysis.py
  ROLE="Data Scientist" python analysis/run_analysis.py
"""
import os, re, sys
import matplotlib
if os.environ.get("HEADLESS"): matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np
import pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import db

SCOPE = os.environ.get("SCOPE", "Egypt")
ROLE = os.environ.get("ROLE", "Data Analyst")
OUT = os.path.join(ROOT, "images"); os.makedirs(OUT, exist_ok=True)
BLUE, TEAL, ORANGE, DARK, GREY = "#2F6FED", "#16A6A6", "#F5A623", "#1B2A41", "#8A94A6"
money = FuncFormatter(lambda x, _: f"${x/1000:.0f}K")
con, kind = db.connect()

# ---------- load named queries from the .sql file ----------
def load_queries():
    text_ = open(os.path.join(ROOT, "sql", "03_analysis_queries.sql")).read()
    parts = re.split(r"^-- name:\s*(\w+)\s*$", text_, flags=re.M)
    return {parts[i]: parts[i + 1].strip().rstrip(";") for i in range(1, len(parts), 2)}
Q = load_queries()

def run(name):
    sql = Q[name].replace("'Egypt'", "'" + SCOPE.replace("'", "''") + "'") \
                 .replace("'Data Analyst'", "'" + ROLE.replace("'", "''") + "'")
    return db.read_sql(sql, con, kind)

def short(x, n=22):
    x = str(x)
    return x if len(x) <= n else x[:n - 1] + '…'

def empty(ax, msg="Not enough data"):
    ax.text(.5, .5, msg, ha="center", va="center", color=GREY, transform=ax.transAxes); ax.set_axis_off()

def style(ax, title):
    ax.set_title(title, loc="left", fontsize=11, fontweight="bold", color=DARK)
    for s in ("top", "right"): ax.spines[s].set_visible(False)

# ---------- one function per chart (each draws on a given axis) ----------
def c_jobs_per_title(ax, d):
    style(ax, f"Postings per role ({SCOPE})")
    if d.empty: return empty(ax)
    d = d.head(8).iloc[::-1]; ax.barh(d["title_short"].map(short), d["postings"], color=BLUE)
    for y, v in enumerate(d["postings"]): ax.text(v, y, f" {v:,}", va="center", fontsize=8)

def c_companies(ax, d):
    style(ax, "Top hiring companies")
    if d.empty: return empty(ax)
    d = d.iloc[::-1]; ax.barh(d["company_name"].map(short), d["postings"], color=TEAL)

def c_skill_demand(ax, d):
    style(ax, f"Top skills: {ROLE}")
    if d.empty: return empty(ax)
    d = d.head(8).iloc[::-1]; ax.barh(d["skill_name"], d["pct"], color=BLUE)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:.0f}%"))

def c_trend(ax, d):
    style(ax, f"Skill share by month: {ROLE} (3-mo avg)")
    if d.empty: return empty(ax)
    piv = d.pivot(index="month", columns="skill_name", values="pct").rolling(3, min_periods=1).mean()
    for col in piv.columns: ax.plot(piv.index, piv[col], marker="o", ms=3, label=col)
    ax.legend(fontsize=7, frameon=False, ncol=2); ax.set_xlabel("Month")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:.0f}%"))

def c_salary_role(ax, d):
    style(ax, "Median salary by role")
    if d.empty: return empty(ax, "Too few salary postings\n(try SCOPE=Worldwide)")
    d = d.iloc[::-1]; ax.barh(d["title_short"].map(short), d["median_salary"], color=ORANGE)
    ax.xaxis.set_major_formatter(money)
    for y, (v, n) in enumerate(zip(d["median_salary"], d["salary_n"])): ax.text(v, y, f" n={n}", va="center", fontsize=7, color=GREY)

def c_optimal(ax, d):
    style(ax, f"Demand vs pay: {ROLE}")
    if d.empty: return empty(ax, "No skill passes the thresholds\n(salary n>=3, demand>3%)")
    techs = d["technology"].fillna("other").unique(); cmap = {t: plt.cm.tab10(i % 10) for i, t in enumerate(techs)}
    for t in techs:
        s = d[d["technology"].fillna("other") == t]
        ax.scatter(s["pct"], s["median_salary"], s=40 + 8 * s["salary_n"], color=cmap[t], alpha=.8, label=t)
    for r in d.itertuples(): ax.annotate(r.skill_name, (r.pct, r.median_salary), fontsize=7, xytext=(3, 3), textcoords="offset points")
    ax.yaxis.set_major_formatter(money); ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:.0f}%"))
    ax.set_xlabel("% of postings"); ax.legend(fontsize=7, frameon=False)

def c_country(ax, d):
    style(ax, f"Median {ROLE} salary by country")
    if d.empty: return empty(ax, "Load the full dataset (--country all)\nto compare countries")
    d = d.head(12).iloc[::-1]
    ax.barh(d["country"].map(short), d["median_salary"], color=[ORANGE if c == "Egypt" else BLUE for c in d["country"]])
    ax.xaxis.set_major_formatter(money)

# ---------- run everything ----------
k = run("kpis").iloc[0]; med = run("median_salary_overall").iloc[0]
data = dict(title=run("jobs_per_title"), comp=run("top_companies"), skills=run("skill_demand"), trend=run("monthly_trend"),
            sal=run("salary_by_role"), opt=run("optimal_skills"), ctry=run("salary_by_country"), loc=run("top_locations"),
            byrole=run("skill_by_role"))
print(f"{SCOPE}: {int(k.postings):,} postings | {int(k.with_salary):,} with salary")
for name, d in data.items(): print(f"  {name}: {len(d)} rows")

def save_single(fn, d, name, size=(7, 4.5)):
    fig, ax = plt.subplots(figsize=size); fn(ax, d); fig.tight_layout()
    fig.savefig(os.path.join(OUT, f"{SCOPE}_{name}.png"), dpi=130); plt.close(fig)
for fn, key, name in [(c_jobs_per_title, "title", "jobs_per_title"), (c_companies, "comp", "companies"), (c_skill_demand, "skills", "skill_demand"),
                      (c_trend, "trend", "trend"), (c_salary_role, "sal", "salary_by_role"), (c_optimal, "opt", "optimal_skills"),
                      (c_country, "ctry", "salary_by_country")]:
    save_single(fn, data[key], name)

# ---------- the dashboard page ----------
fig = plt.figure(figsize=(18, 11), facecolor="#F4F6FA")
fig.text(.03, .955, f"Data Jobs Market Dashboard  |  {SCOPE}  |  {ROLE}", fontsize=22, fontweight="bold", color=DARK)
fig.text(.03, .925, "Source: lukebarousse/data_jobs (Google job postings, 2023)  ·  MySQL → pandas → matplotlib", fontsize=10, color=GREY)
gs_top = fig.add_gridspec(1, 6, left=.04, right=.975, top=.895, bottom=.79, wspace=.12)
gs = fig.add_gridspec(2, 6, left=.09, right=.975, top=.735, bottom=.07, hspace=.42, wspace=1.05)
cov = 100 * k.with_salary / k.postings if k.postings else 0
tiles = [("Postings", f"{int(k.postings):,}"), ("Companies", f"{int(k.companies):,}"),
         ("Median salary", f"${med.median_salary:,.0f}" if pd.notna(med.median_salary) else "n/a"),
         ("With salary", f"{cov:.0f}%  (n={int(k.with_salary)})"), ("Remote offered", f"{k.remote_pct:.0f}%"),
         ("No degree mentioned", f"{k.no_degree_pct:.0f}%")]
for i, (lab, val) in enumerate(tiles):
    ax = fig.add_subplot(gs_top[0, i]); ax.set_axis_off()
    ax.add_patch(plt.Rectangle((0, 0), 1, 1, transform=ax.transAxes, color="white", ec="#DDE3EE", lw=1.2))
    ax.text(.5, .62, val, ha="center", va="center", fontsize=17, fontweight="bold", color=BLUE, transform=ax.transAxes)
    ax.text(.5, .22, lab, ha="center", va="center", fontsize=10, color=GREY, transform=ax.transAxes)
panels = [(c_jobs_per_title, "title", (0, slice(0, 2))), (c_skill_demand, "skills", (0, slice(2, 4))), (c_trend, "trend", (0, slice(4, 6))),
          (c_companies, "comp", (1, slice(0, 2))), (c_salary_role, "sal", (1, slice(2, 4))), (c_optimal, "opt", (1, slice(4, 6)))]
for fn, key, (r, cs) in panels:
    ax = fig.add_subplot(gs[r, cs]); ax.set_facecolor("white"); fn(ax, data[key])
if cov < 15 or k.with_salary < 30:
    fig.text(.03, .02, f"Note: only {int(k.with_salary)} postings in this scope list a salary. Treat salary charts as indicative.", fontsize=9, color="#B25E00")
path = os.path.join(OUT, f"{SCOPE}_dashboard.png"); fig.savefig(path, dpi=130); plt.close(fig)
print("Dashboard saved:", path)
if not os.environ.get("HEADLESS"):
    from IPython.display import Image, display  # shows inline when run in a notebook
    try: display(Image(path))
    except Exception: pass

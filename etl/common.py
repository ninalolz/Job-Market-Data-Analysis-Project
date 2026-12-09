"""Shared loader + helpers. Change SCOPE to switch the whole project."""
import ast, os, sys
import numpy as np
import pandas as pd
import matplotlib
if os.environ.get("HEADLESS"): matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

# ---------------- CONFIG ----------------
SCOPE = os.environ.get("SCOPE", "Egypt")   # "Egypt" or "Worldwide"
ROLE = "Data Analyst"
USE_DEMO = bool(os.environ.get("DEMO"))    # fake data, only to test the code offline
IMG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "images")
# ----------------------------------------

def _demo_data(n=30000, seed=0):
    """Synthetic data with the SAME columns as lukebarousse/data_jobs. NOT real."""
    r = np.random.default_rng(seed)
    titles = ["Data Analyst","Data Scientist","Data Engineer","Senior Data Engineer",
              "Senior Data Scientist","Business Analyst","Software Engineer","Machine Learning Engineer"]
    countries = ["United States","India","Egypt","United Kingdom","Germany","Saudi Arabia"]
    skills = {"programming":["python","sql","r"],"databases":["oracle","mysql","sql server"],
              "analyst_tools":["excel","tableau","power bi"],"cloud":["aws","azure"]}
    flat = [s for v in skills.values() for s in v]
    tech = repr(skills)
    rows = []
    for _ in range(n):
        c = str(r.choice(countries, p=[.3,.2,.12,.14,.14,.10]))
        k = r.integers(0,6)
        js = [str(s) for s in r.choice(flat, size=k, replace=False)] if k else None
        sal = r.normal(90000 if c=="United States" else 25000, 20000) if r.random()<(.25 if c=="United States" else .07) else np.nan
        rows.append(dict(job_title_short=str(r.choice(titles, p=[.3,.18,.15,.07,.05,.1,.1,.05])),
            job_title="x", job_location=f"City{r.integers(0,8)}, {c}", job_via="via x",
            job_schedule_type="Full-time", job_work_from_home=bool(r.random()<.1),
            search_location=c, job_posted_date=pd.Timestamp("2023-01-01")+pd.Timedelta(days=int(r.integers(0,365))),
            job_no_degree_mention=bool(r.random()<.4), job_health_insurance=bool(r.random()<.2),
            job_country=c, salary_rate="year", salary_year_avg=abs(sal) if sal==sal else np.nan,
            salary_hour_avg=np.nan, company_name=f"Company{r.integers(0,60)}",
            job_skills=repr(js) if js else None, job_type_skills=tech if js else None))
    return pd.DataFrame(rows)

def load_data():
    """Load + clean the full dataset (worldwide). Filter with scope() afterwards."""
    if USE_DEMO:
        df = _demo_data()
    else:
        from datasets import load_dataset          # pip install datasets
        df = load_dataset("lukebarousse/data_jobs")["train"].to_pandas()
    df["job_posted_date"] = pd.to_datetime(df["job_posted_date"])
    df["job_skills"] = df["job_skills"].apply(lambda x: ast.literal_eval(x) if pd.notna(x) else x)
    return df

def scope(df):
    """Egypt-only or worldwide, depending on SCOPE."""
    return df if SCOPE == "Worldwide" else df[df["job_country"] == "Egypt"].copy()

def money(x, pos=None): return f"${int(x/1000)}K"

def save(name):
    os.makedirs(IMG_DIR, exist_ok=True)
    plt.tight_layout()
    plt.savefig(os.path.join(IMG_DIR, f"{SCOPE}_{name}.png"), dpi=130)
    if not os.environ.get("HEADLESS"): plt.show()
    plt.close()

sns.set_theme(style="ticks")

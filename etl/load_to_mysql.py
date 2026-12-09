"""ETL: Hugging Face dataset -> pandas clean/normalise -> MySQL tables (+ optional CSVs for Power BI).

Examples:
  python etl/load_to_mysql.py --country Egypt            # small + fast (Egypt only)
  python etl/load_to_mysql.py --country all              # everything (needs time + disk)
  python etl/load_to_mysql.py --country all --csv-dir powerbi/data
"""
import argparse, ast, os, re, sys
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import db
from common import load_data          # real data (or DEMO=1 fake data for offline tests)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def build_tables(df, keep_all_benchmark=True):
    df = df.reset_index(drop=True).copy()
    df["job_id"] = df.index + 1
    # companies
    names = df["company_name"].dropna().drop_duplicates().sort_values().str.slice(0, 255).drop_duplicates().reset_index(drop=True)
    companies = pd.DataFrame({"company_id": names.index + 1, "company_name": names})
    cmap = dict(zip(companies["company_name"], companies["company_id"]))
    # skill -> technology (first category wins)
    tech = {}
    for row in df["job_type_skills"].dropna().drop_duplicates():
        for cat, lst in ast.literal_eval(row).items():
            for s in lst: tech.setdefault(s, cat)
    exploded = df[["job_id", "job_skills"]].explode("job_skills").dropna(subset=["job_skills"])
    skill_names = sorted(exploded["job_skills"].unique())
    skills = pd.DataFrame({"skill_id": range(1, len(skill_names) + 1), "skill_name": skill_names})
    skills["technology"] = skills["skill_name"].map(tech)
    smap = dict(zip(skills["skill_name"], skills["skill_id"]))
    job_skills = pd.DataFrame({"job_id": exploded["job_id"].values,
                               "skill_id": exploded["job_skills"].map(smap).values}).drop_duplicates()
    b = lambda c: df[c].fillna(False).astype(int)
    jobs = pd.DataFrame({
        "job_id": df["job_id"], "title_short": df["job_title_short"], "title": df["job_title"].str.slice(0, 500),
        "location": df["job_location"].str.slice(0, 255), "country": df["job_country"], "via": df["job_via"].str.slice(0, 255),
        "schedule_type": df["job_schedule_type"], "work_from_home": b("job_work_from_home"),
        "posted_date": df["job_posted_date"].dt.date, "posted_month": df["job_posted_date"].dt.month,
        "no_degree": b("job_no_degree_mention"), "health_insurance": b("job_health_insurance"),
        "salary_year_avg": df["salary_year_avg"],
        "company_id": df["company_name"].str.slice(0, 255).map(cmap).astype("Int64"),
    })
    return {"companies": companies, "skills": skills, "jobs": jobs, "job_skills": job_skills}

def schema_statements():
    sql = open(os.path.join(ROOT, "sql", "01_schema.sql")).read()
    sql = re.sub(r"--.*", "", sql)
    stmts = [s.strip() for s in sql.split(";") if s.strip()]
    return [s for s in stmts if not s.upper().startswith(("CREATE DATABASE", "USE "))]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--country", default="all", help="'Egypt', another country, or 'all'")
    ap.add_argument("--csv-dir", default=None, help="also write the tables as CSV here (for Power BI)")
    a = ap.parse_args()

    df = load_data()
    if a.country != "all":
        df = df[df["job_country"] == a.country]
    print(f"Loaded {len(df):,} postings (scope: {a.country})")
    t = build_tables(df)

    if a.csv_dir:
        os.makedirs(a.csv_dir, exist_ok=True)
        for name, d in t.items(): d.to_csv(os.path.join(a.csv_dir, f"{name}.csv"), index=False)
        flat = t["job_skills"].merge(t["skills"], on="skill_id").merge(t["jobs"][["job_id", "salary_year_avg"]], on="job_id")
        flat[["job_id", "skill_name", "technology", "salary_year_avg"]].to_csv(os.path.join(a.csv_dir, "vw_job_skills.csv"), index=False)
        print("CSV files written to", a.csv_dir)

    con, kind = db.connect()
    if kind == "mysql":
        db.execute_many(schema_statements(), con, kind)       # creates tables with keys/indexes
        mode = "append"
    else:
        mode = "replace"                                        # sqlite test mode
    for name in ["companies", "skills", "jobs", "job_skills"]:  # parents before children
        t[name].to_sql(name, con, if_exists=mode, index=False, chunksize=10000)
        print(f"  {name}: {len(t[name]):,} rows")
    if kind == "mysql":
        views = re.sub(r"--.*", "", open(os.path.join(ROOT, "sql", "02_views.sql")).read())
        db.execute_many([s.strip() for s in views.split(";") if s.strip()], con, kind)
        print("  view vw_job_skills created")
    print("Done.")

if __name__ == "__main__":
    main()

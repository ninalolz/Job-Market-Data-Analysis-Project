# Power BI guide: building the dashboard

Power BI Desktop runs on **Windows only**. Mac users need a Windows VM or Power BI's web service. It can't be built on a phone.
I could not open Power BI in my environment, so I haven't produced a `.pbix` file. Follow these steps to build it, and check
every number against the Python dashboard (`images/*_dashboard.png`) and the SQL results.

## 1. Get the data in (pick ONE)
**A. From MySQL (what a MySQL + Power BI course teaches)**
1. Load the database with `python etl/load_to_mysql.py --country Egypt` (or `all`).
2. In Power BI Desktop: **Home > Get data > MySQL database**. Power BI asks you to install the MySQL connector (Connector/NET) the first time.
3. Server `localhost`, database `job_market`. Choose **Import** mode. Select `jobs`, `companies` and the view `vw_job_skills`. Click **Load**.

**B. From CSV (no MySQL needed)**
1. Run `python etl/load_to_mysql.py --country Egypt --csv-dir powerbi/data` (it also fills MySQL; use SQLite mode if you have no MySQL, see README).
2. **Get data > Text/CSV**, load `jobs.csv`, `companies.csv`, `vw_job_skills.csv`.

## 2. Model (Model view)
- `companies[company_id]` **1 → \*** `jobs[company_id]` (single direction)
- `jobs[job_id]` **1 → \*** `vw_job_skills[job_id]` (single direction)

This is a star/snowflake shape: `jobs` is the fact table, `companies` a dimension, and `vw_job_skills` the many-to-many bridge already flattened.
Set data types: `salary_year_avg` Decimal, `posted_date` Date, flags (`work_from_home`, `no_degree`, `health_insurance`) Whole number.

## 3. Power Query clean-up (Transform data)
- Replace null `title_short`/`country` text if any appear; keep `salary_year_avg` nulls (they are meaningful: "no salary listed").
- Add a column `Month Name` = `Date.MonthName([posted_date])` and sort it by `posted_month` (Column tools > Sort by column).

## 4. Measures
Paste everything from `measures.dax` (Modeling > New measure).

## 5. Pages and visuals
Use a dark navy canvas (View > Themes) or a white one; keep one accent colour (blue) and one highlight colour (orange).

**Page 1: Overview**
- Slicers (from `jobs`): `country`, `title_short`, `posted_month`. Default country = Egypt.
- Cards: Total Postings, Companies, Median Salary, Salary Coverage %, Remote %, No Degree %.
- Bar chart: `title_short` × Total Postings. Bar chart: `companies[company_name]` × Total Postings (Top N = 10 filter).
- Bar chart: `jobs[location]` × Total Postings (Top N = 10). Donut or 100% bars for Remote / No degree / Insurance.

**Page 2: Skills**
- Bar chart: `vw_job_skills[skill_name]` × Skill Demand % (Top N = 10).
- Matrix/heatmap: rows `skill_name`, columns `jobs[title_short]`, values Skill Demand % (conditional formatting > Background colour).
- Line chart: X `jobs[posted_month]`, Y Skill Demand %, Legend `skill_name` (Top N = 5 by Skill Demand %).

**Page 3: Salary**
- Box-like view: bar of Salary Median by Role (min 3) by `title_short`, plus a table with Jobs With Salary.
- Bar: `skill_name` × Skill Median Salary (min 3), Top N = 10.
- Text box warning when coverage is low: "Salary is listed in only X% of postings".

**Page 4: Optimal skills**
- Scatter: X Skill Demand %, Y Skill Median Salary (min 3), Details `skill_name`, Legend `vw_job_skills[technology]`, Size Skill Salary Samples.
- Visual filter: Skill Demand % > 3% (Egypt) or > 5% (worldwide).

## 6. Make it feel like a product
- Page navigation buttons (Insert > Buttons > Navigator > Page navigator).
- Sync the slicers across pages (View > Sync slicers).
- Bookmarks for "Egypt" and "Worldwide" views (needs `--country all` data loaded).
- Tooltips: add `Skill Salary Samples` to the skill visuals so viewers see sample sizes.

## 7. Check your work
Compare these between Power BI and Python for the same filters. They should match:
Total Postings, Jobs With Salary, Median Salary, and the top-3 skills with their Skill Demand %.
If they differ, check the slicers come from `jobs` (not `vw_job_skills`) and the relationship directions above.

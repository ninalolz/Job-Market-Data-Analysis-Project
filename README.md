# Data Jobs Market Analysis (Egypt and Worldwide)

This is my data analysis project about the data jobs market. I used **MySQL, pandas, matplotlib and Power BI**.
I looked at jobs like Data Analyst, Data Scientist and Data Engineer. I focused on **Egypt** and I also compared it with the **whole world**.

## The data
- Dataset: [lukebarousse/data_jobs](https://huggingface.co/datasets/lukebarousse/data_jobs) on Hugging Face.
- It has real job postings from Google, from **2023**.
- It has **785,741 job postings** from many countries. **2,932** of them are from Egypt.
- Each job has the title, country, company, skills, and sometimes the salary.

## What I wanted to know
1. Which data jobs are most common in Egypt?
2. Which companies hire the most?
3. Which skills do Data Analyst jobs ask for?
4. How do skills change during the year?
5. How much do these jobs pay?
6. Which skills are good to learn (many jobs and good pay)?

## Tools I used
| Tool | What I used it for |
|---|---|
| Python (pandas) | clean the data and load it into the database |
| MySQL / SQL | store the data in tables and write the analysis queries |
| matplotlib | make the charts and the dashboard picture |
| Power BI | make an interactive dashboard (see the guide in `powerbi/`) |
| Jupyter / Colab | run the project |

## How the project works
```
Hugging Face dataset -> pandas (clean + split into tables) -> database (MySQL or SQLite)
                                                                |-> SQL queries -> pandas -> matplotlib charts
                                                                |-> Power BI dashboard
```
The database has 4 tables:
- `jobs` - one row for each job posting (785,741 rows)
- `companies` - the company names (139,982 rows)
- `skills` - the skill names (252 rows)
- `job_skills` - connects each job to its skills (3,594,898 rows)

I made a separate `job_skills` table because one job can have many skills, and one skill can be in many jobs.

## My results
### Dashboard for Egypt
![Egypt dashboard](images/Egypt_dashboard.png)

### Main findings for Egypt
- **Data Analyst** (529), **Data Scientist** (512) and **Data Engineer** (494) are the most common jobs.
- Most jobs are in **Cairo** (about 1,225 postings). Giza, New Cairo and Alexandria come after it.
- **Vodafone** posted the most jobs (114). Dell Technologies, Careem and Talent Pal are also near the top.
- Top skills for Data Analyst in Egypt: **SQL (38%)**, **Excel (32%)**, **Python (30%)**, **Tableau (24%)** and **Power BI (23%)**.
- Only **5%** of the Egypt jobs offer remote work, and **30%** do not mention a degree.

### Egypt compared with the world (Data Analyst)
| Skill | Egypt | Worldwide |
|---|---|---|
| SQL | 37.6% | 47.1% |
| Excel | 31.6% | 34.1% |
| Python | 29.7% | 29.2% |
| Tableau | 24.0% | 23.7% |
| Power BI | 23.4% | 20.1% |

So the top skills are almost the same in Egypt and the world. SQL is the number one skill in both. Power BI is a little more common in Egypt.

### About salary (please read)
Salary is **not reliable for Egypt**. Only **20 of 2,932** Egypt postings (less than 1%) have a salary.
For some roles there are only 3 or 4 salaries, so the numbers can change a lot. I do not trust them, so I do not make conclusions from them.
The worldwide salary data is much bigger (22,003 postings with a salary), so it is better for pay results.

Worldwide, the median salary is about **$115,000** per year. The highest paid roles are Senior Data Scientist and Senior Data Engineer.

Worldwide dashboard: `images/Worldwide_dashboard.png`

## Power BI
I wrote the DAX measures in `powerbi/measures.dax` and the steps in `powerbi/POWERBI_GUIDE.md`.

*(Add a screenshot of my Power BI dashboard here.)*

## How to run it
1. Install the packages:
   ```
   pip install -r requirements.txt
   ```
2. Choose the database. For MySQL:
   ```
   export DB_URL="mysql+pymysql://root:YOUR_PASSWORD@localhost:3306/job_market?charset=utf8mb4"
   ```
   If you do not have MySQL, use SQLite:
   ```
   export DB_URL="sqlite:///job_market.db"
   ```
3. Load the data (Egypt only is fast, `all` is slow because the data is big):
   ```
   python etl/load_to_mysql.py --country Egypt
   ```
4. Run the analysis and make the charts:
   ```
   python analysis/run_analysis.py
   SCOPE=Worldwide python analysis/run_analysis.py
   ```
   The pictures are saved in the `images/` folder.

You can also open `run_in_jupyter.ipynb` and run the cells one by one (works in Google Colab too).

## Project files
```
sql/        schema, view and the analysis queries
etl/        python code that cleans and loads the data
analysis/   python code that runs the queries and makes the charts
powerbi/    DAX measures and the Power BI guide
images/     charts and dashboards
db.py       helper to connect to the database
```

## Limits of this project
- The data is only from **2023**, so I cannot see changes over many years.
- Most postings do not show a salary, and Egypt has very few.
- The data comes from Google job search, so jobs that are not posted online are missing.
- Salaries are in USD per year. They may be estimates, not real pay.
- I found only the number of jobs asking for a skill. This does not prove the skill is really more important.

## What I learned
- How to design database tables and connect them with keys.
- How to write SQL with `JOIN`, `GROUP BY` and window functions (I used them to find the median).
- How to use pandas and matplotlib to make charts from SQL results.
- That a small sample (like Egypt salaries) can give very misleading numbers.

## Credits
Dataset by Luke Barousse. Project made for my data analysis course.

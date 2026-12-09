-- Analysis queries (MySQL 8 compatible; also run on SQLite for testing).
-- Defaults: scope = 'Egypt' and role = 'Data Analyst'.
-- To change scope in MySQL Workbench: Find/Replace 'Egypt' with 'Worldwide' (or any country name).
-- The pattern ('Egypt' = 'Worldwide' OR j.country = 'Egypt') means "no country filter" when scope is Worldwide.
-- Median is computed with ROW_NUMBER/COUNT window functions because MySQL has no MEDIAN().
-- Each block starts with "-- name: <id>" so Python can pick it up.

-- name: kpis
SELECT COUNT(*) AS postings,
       COUNT(DISTINCT j.company_id) AS companies,
       SUM(CASE WHEN j.salary_year_avg IS NOT NULL THEN 1 ELSE 0 END) AS with_salary,
       ROUND(100.0 * AVG(j.work_from_home), 1)   AS remote_pct,
       ROUND(100.0 * AVG(j.no_degree), 1)        AS no_degree_pct,
       ROUND(100.0 * AVG(j.health_insurance), 1) AS insurance_pct
FROM jobs j
WHERE ('Egypt' = 'Worldwide' OR j.country = 'Egypt');

-- name: median_salary_overall
WITH ranked AS (
    SELECT j.salary_year_avg AS sal,
           ROW_NUMBER() OVER (ORDER BY j.salary_year_avg) AS rn,
           COUNT(*) OVER () AS cnt
    FROM jobs j
    WHERE ('Egypt' = 'Worldwide' OR j.country = 'Egypt') AND j.salary_year_avg IS NOT NULL
)
SELECT ROUND(AVG(sal), 0) AS median_salary, MAX(cnt) AS n
FROM ranked
WHERE rn >= cnt / 2.0 AND rn <= cnt / 2.0 + 1;

-- name: jobs_per_title
SELECT j.title_short, COUNT(*) AS postings
FROM jobs j
WHERE ('Egypt' = 'Worldwide' OR j.country = 'Egypt')
GROUP BY j.title_short
ORDER BY postings DESC;

-- name: top_companies
SELECT c.company_name, COUNT(*) AS postings
FROM jobs j
JOIN companies c ON c.company_id = j.company_id
WHERE ('Egypt' = 'Worldwide' OR j.country = 'Egypt')
GROUP BY c.company_name
ORDER BY postings DESC
LIMIT 10;

-- name: top_locations
SELECT CASE WHEN 'Egypt' = 'Worldwide' THEN j.country ELSE j.location END AS place,
       COUNT(*) AS postings
FROM jobs j
WHERE ('Egypt' = 'Worldwide' OR j.country = 'Egypt')
GROUP BY CASE WHEN 'Egypt' = 'Worldwide' THEN j.country ELSE j.location END
ORDER BY postings DESC
LIMIT 10;

-- name: skill_demand
SELECT s.skill_name, s.technology, COUNT(*) AS skill_count,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM jobs j2
                                 WHERE ('Egypt' = 'Worldwide' OR j2.country = 'Egypt')
                                   AND j2.title_short = 'Data Analyst'), 1) AS pct
FROM jobs j
JOIN job_skills js ON js.job_id = j.job_id
JOIN skills s ON s.skill_id = js.skill_id
WHERE ('Egypt' = 'Worldwide' OR j.country = 'Egypt') AND j.title_short = 'Data Analyst'
GROUP BY s.skill_name, s.technology
ORDER BY skill_count DESC
LIMIT 10;

-- name: skill_by_role
WITH scoped AS (
    SELECT * FROM jobs j WHERE ('Egypt' = 'Worldwide' OR j.country = 'Egypt')
),
top_roles AS (
    SELECT title_short, COUNT(*) AS total FROM scoped GROUP BY title_short ORDER BY total DESC LIMIT 3
),
top_skills AS (
    SELECT js.skill_id FROM scoped j JOIN job_skills js ON js.job_id = j.job_id
    GROUP BY js.skill_id ORDER BY COUNT(*) DESC LIMIT 8
)
SELECT r.title_short, s.skill_name, ROUND(100.0 * COUNT(*) / r.total, 1) AS pct
FROM scoped j
JOIN top_roles r  ON r.title_short = j.title_short
JOIN job_skills js ON js.job_id = j.job_id
JOIN top_skills ts ON ts.skill_id = js.skill_id
JOIN skills s ON s.skill_id = js.skill_id
GROUP BY r.title_short, r.total, s.skill_name
ORDER BY r.title_short, pct DESC;

-- name: monthly_trend
WITH role_jobs AS (
    SELECT * FROM jobs j
    WHERE ('Egypt' = 'Worldwide' OR j.country = 'Egypt') AND j.title_short = 'Data Analyst'
),
monthly AS (
    SELECT posted_month, COUNT(*) AS jobs FROM role_jobs GROUP BY posted_month
),
top_skills AS (
    SELECT js.skill_id FROM role_jobs j JOIN job_skills js ON js.job_id = j.job_id
    GROUP BY js.skill_id ORDER BY COUNT(*) DESC LIMIT 5
)
SELECT j.posted_month AS month, s.skill_name, ROUND(100.0 * COUNT(*) / m.jobs, 1) AS pct
FROM role_jobs j
JOIN monthly m ON m.posted_month = j.posted_month
JOIN job_skills js ON js.job_id = j.job_id
JOIN top_skills ts ON ts.skill_id = js.skill_id
JOIN skills s ON s.skill_id = js.skill_id
GROUP BY j.posted_month, m.jobs, s.skill_name
ORDER BY month, s.skill_name;

-- name: salary_by_role
WITH ranked AS (
    SELECT j.title_short, j.salary_year_avg AS sal,
           ROW_NUMBER() OVER (PARTITION BY j.title_short ORDER BY j.salary_year_avg) AS rn,
           COUNT(*) OVER (PARTITION BY j.title_short) AS cnt
    FROM jobs j
    WHERE ('Egypt' = 'Worldwide' OR j.country = 'Egypt') AND j.salary_year_avg IS NOT NULL
)
SELECT title_short, MAX(cnt) AS salary_n, ROUND(AVG(sal), 0) AS median_salary
FROM ranked
WHERE rn >= cnt / 2.0 AND rn <= cnt / 2.0 + 1
GROUP BY title_short
HAVING MAX(cnt) >= 3
ORDER BY median_salary DESC;

-- name: salary_by_country
WITH ranked AS (
    SELECT j.country, j.salary_year_avg AS sal,
           ROW_NUMBER() OVER (PARTITION BY j.country ORDER BY j.salary_year_avg) AS rn,
           COUNT(*) OVER (PARTITION BY j.country) AS cnt
    FROM jobs j
    WHERE j.title_short = 'Data Analyst' AND j.salary_year_avg IS NOT NULL
)
SELECT country, MAX(cnt) AS salary_n, ROUND(AVG(sal), 0) AS median_salary
FROM ranked
WHERE rn >= cnt / 2.0 AND rn <= cnt / 2.0 + 1
GROUP BY country
HAVING MAX(cnt) >= 10 OR country = 'Egypt'
ORDER BY median_salary DESC;

-- name: optimal_skills
WITH ranked AS (
    SELECT s.skill_id, s.skill_name, s.technology, j.salary_year_avg AS sal,
           ROW_NUMBER() OVER (PARTITION BY s.skill_id ORDER BY j.salary_year_avg) AS rn,
           COUNT(*) OVER (PARTITION BY s.skill_id) AS cnt
    FROM jobs j
    JOIN job_skills js ON js.job_id = j.job_id
    JOIN skills s ON s.skill_id = js.skill_id
    WHERE ('Egypt' = 'Worldwide' OR j.country = 'Egypt') AND j.title_short = 'Data Analyst'
      AND j.salary_year_avg IS NOT NULL
),
med AS (
    SELECT skill_name, technology, MAX(cnt) AS salary_n, AVG(sal) AS median_salary
    FROM ranked
    WHERE rn >= cnt / 2.0 AND rn <= cnt / 2.0 + 1
    GROUP BY skill_name, technology
),
demand AS (
    SELECT s.skill_name,
           100.0 * COUNT(*) / (SELECT COUNT(*) FROM jobs j2
                               WHERE ('Egypt' = 'Worldwide' OR j2.country = 'Egypt')
                                 AND j2.title_short = 'Data Analyst') AS pct
    FROM jobs j
    JOIN job_skills js ON js.job_id = j.job_id
    JOIN skills s ON s.skill_id = js.skill_id
    WHERE ('Egypt' = 'Worldwide' OR j.country = 'Egypt') AND j.title_short = 'Data Analyst'
    GROUP BY s.skill_name
)
SELECT m.skill_name, m.technology, m.salary_n, ROUND(m.median_salary, 0) AS median_salary, ROUND(d.pct, 1) AS pct
FROM med m
JOIN demand d ON d.skill_name = m.skill_name
WHERE m.salary_n >= 3 AND d.pct > 3
ORDER BY m.median_salary DESC;

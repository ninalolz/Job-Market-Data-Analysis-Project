-- MySQL only. Flat view that Power BI uses for skill visuals (one row per job-skill pair).
CREATE OR REPLACE VIEW vw_job_skills AS
SELECT js.job_id, s.skill_name, s.technology, j.salary_year_avg
FROM job_skills js
JOIN skills s ON s.skill_id = js.skill_id
JOIN jobs   j ON j.job_id   = js.job_id;

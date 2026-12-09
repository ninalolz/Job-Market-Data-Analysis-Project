-- MySQL 8 schema. Normalised (star-like) model of the data_jobs dataset.
CREATE DATABASE IF NOT EXISTS job_market CHARACTER SET utf8mb4;
USE job_market;

DROP TABLE IF EXISTS job_skills;
DROP TABLE IF EXISTS jobs;
DROP TABLE IF EXISTS skills;
DROP TABLE IF EXISTS companies;

CREATE TABLE companies (
    company_id   INT PRIMARY KEY,
    company_name VARCHAR(255) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE skills (
    skill_id    INT PRIMARY KEY,
    skill_name  VARCHAR(100) NOT NULL,
    technology  VARCHAR(100)
) ENGINE=InnoDB;

CREATE TABLE jobs (
    job_id          INT PRIMARY KEY,
    title_short     VARCHAR(100),
    title           VARCHAR(500),
    location        VARCHAR(255),
    country         VARCHAR(100),
    via             VARCHAR(255),
    schedule_type   VARCHAR(100),
    work_from_home  TINYINT,
    posted_date     DATE,
    posted_month    TINYINT,
    no_degree       TINYINT,
    health_insurance TINYINT,
    salary_year_avg DOUBLE NULL,
    company_id      INT NULL,
    INDEX idx_country (country),
    INDEX idx_title (title_short),
    INDEX idx_company (company_id),
    FOREIGN KEY (company_id) REFERENCES companies(company_id)
) ENGINE=InnoDB;

-- Bridge table: one row per (job, skill). Resolves the many-to-many relationship.
CREATE TABLE job_skills (
    job_id   INT NOT NULL,
    skill_id INT NOT NULL,
    PRIMARY KEY (job_id, skill_id),
    INDEX idx_skill (skill_id),
    FOREIGN KEY (job_id)   REFERENCES jobs(job_id),
    FOREIGN KEY (skill_id) REFERENCES skills(skill_id)
) ENGINE=InnoDB;

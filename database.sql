CREATE DATABASE IF NOT EXISTS job_email_db;

USE job_email_db;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(100) UNIQUE,
    password VARCHAR(255)
);

CREATE TABLE IF NOT EXISTS recruiters (
    id INT AUTO_INCREMENT PRIMARY KEY,
    recruiter_name VARCHAR(100),
    recruiter_email VARCHAR(100),
    organization VARCHAR(100),
    job_role VARCHAR(100)
);
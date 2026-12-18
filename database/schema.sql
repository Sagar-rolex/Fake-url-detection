CREATE DATABASE IF NOT EXISTS urlshield;

USE urlshield;

CREATE TABLE IF NOT EXISTS urlshield_users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    display_name VARCHAR(100) NOT NULL,
    email VARCHAR(254) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    failed_login_attempts INT NOT NULL DEFAULT 0,
    locked_until DATETIME NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS scan_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NULL,
    url TEXT NOT NULL,
    rule_prediction VARCHAR(50) NOT NULL,
    risk_score INT NOT NULL,
    risk_level VARCHAR(20),
    ml_prediction VARCHAR(50) NOT NULL,
    ml_confidence DECIMAL(5,2),
    final_result VARCHAR(50),
    agreement BOOLEAN NOT NULL,
    scanned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_scan_history_user (user_id, id),
    CONSTRAINT fk_scan_history_user FOREIGN KEY (user_id) REFERENCES urlshield_users(id)
);

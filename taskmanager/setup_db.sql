-- Run this in MySQL before starting the app
CREATE DATABASE IF NOT EXISTS taskmanager_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'taskuser'@'localhost' IDENTIFIED BY 'taskpassword';
GRANT ALL PRIVILEGES ON taskmanager_db.* TO 'taskuser'@'localhost';
FLUSH PRIVILEGES;

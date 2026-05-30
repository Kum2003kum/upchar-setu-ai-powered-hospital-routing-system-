CREATE DATABASE hospital_balancer;
USE hospital_balancer;

-- 1. Hospitals ki list save karne ke liye
CREATE TABLE hospitals (
    hospital_id INT AUTO_INCREMENT PRIMARY KEY, -- Har hospital ka unique roll number
    name VARCHAR(255) NOT NULL,                 -- Hospital ka naam
    facility_type VARCHAR(100) NOT NULL,        -- CHC, PHC, ya bada hospital
    latitude DECIMAL(10, 8) NOT NULL,           -- Location track karne ke liye GPS Lat
    longitude DECIMAL(11, 8) NOT NULL           -- GPS Long
);

-- 2. Live beds aur ventilators track karne ke liye
CREATE TABLE inventory (
    inventory_id INT AUTO_INCREMENT PRIMARY KEY,
    hospital_id INT NOT NULL,                   -- Kis hospital ki baat ho rahi hai?
    resource_type VARCHAR(50) NOT NULL,         -- 'ICU_BED' ya 'VENTILATOR'
    total_capacity INT NOT NULL,                -- Kul kitne beds hain?
    current_available INT NOT NULL,             -- Abhi kitne khali hain?
    FOREIGN KEY (hospital_id) REFERENCES hospitals(hospital_id) ON DELETE CASCADE
);

-- 3. Patients ka aana-jaana record karne ke liye (ML isi se seekhega)
CREATE TABLE patient_logs (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    hospital_id INT NOT NULL,
    admission_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP, -- Kab admit hua
    discharge_date TIMESTAMP NULL DEFAULT NULL,         -- Kab discharge hua (shuru me khali rahega)
    disease_category VARCHAR(100) NOT NULL,             -- Bimari ka naam (Dengue, Malaria etc.)
    FOREIGN KEY (hospital_id) REFERENCES hospitals(hospital_id) ON DELETE CASCADE
);

-- 4. ML model ki predictions ko store karne ke liye
CREATE TABLE prediction_logs (
    prediction_id INT AUTO_INCREMENT PRIMARY KEY,
    hospital_id INT NOT NULL,
    forecast_date DATE NOT NULL,                        -- Kis tarikh ka prediction hai?
    predicted_load_percentage DECIMAL(5, 2) NOT NULL,   -- Kitne % hospital bhrne ke chance hain?
    alert_triggered BOOLEAN DEFAULT FALSE,              -- Agar > 90% hai toh TRUE ho jayega
    FOREIGN KEY (hospital_id) REFERENCES hospitals(hospital_id) ON DELETE CASCADE
);

SHOW TABLES;
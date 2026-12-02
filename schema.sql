-- MySQL schema for Lab 9 / Lab 10 (Residential Property Rental)
CREATE DATABASE IF NOT EXISTS rental_db;
USE rental_db;

CREATE TABLE IF NOT EXISTS rental_property (
    property_id INT PRIMARY KEY,
    locality    VARCHAR(100),
    city        VARCHAR(50),
    area        INT,
    bhk         INT,
    bathrooms   INT,
    furnishing  VARCHAR(20),
    rent        INT
);

-- Sample records (optional: the app can also add them with the "Load sample records" button)
INSERT INTO rental_property VALUES
    (201, 'Soami Nagar South', 'New Delhi', 2700, 3, 3, 'Semi-Furnished', 200000),
    (202, 'Hadapsar',          'Pune',       650, 1, 1, 'Unfurnished',    11000),
    (203, 'Indira Nagar',      'Bangalore', 2000, 4, 3, 'Semi-Furnished', 80000),
    (204, 'Mohan Nagar',       'Nagpur',     400, 1, 1, 'Unfurnished',    10000),
    (205, 'Powai',             'Mumbai',     490, 1, 1, 'Semi-Furnished', 40000);

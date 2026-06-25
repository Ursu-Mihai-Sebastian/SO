CREATE DATABASE IF NOT EXISTS smart_recipe_db;
USE smart_recipe_db;

-- 1. Tabel pentru Retete Favorite
CREATE TABLE retete_favorite (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_themealdb VARCHAR(50) NOT NULL, -- ID-ul retetei din API
    titlu VARCHAR(255),
    data_salvarii TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
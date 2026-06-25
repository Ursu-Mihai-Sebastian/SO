# Smart Recipe Finder
A desktop app that finds recipes based on your ingredients, with AI-powered sorting and nutrition info.

## Features

Ingredient-based recipe search using TheMealDB API
AI category classifier (Naive Bayes) that sorts results by predicted dish type
Nutritional info (fats & carbohydrates) fetched from API Ninjas
Save/remove favourite recipes stored in a local MySQL database
Romanian/English language toggle with automatic translation
Multithreaded UI — no freezing during API calls
Recipe detail view with image, ingredients, and instructions

## Tech Stack
<img width="742" height="277" alt="image" src="https://github.com/user-attachments/assets/41a0dc27-c2b2-4ca2-a483-85a4c565c8e2" />

## Project Structure:

Core_proiect/ — rm.py (RecipeManager/DB ops), nc.py (NutritionCalculator), ai_classifier.py

API_proiect/ — r_fetcher.py (TheMealDB fetcher + translator)

UI_proiect/ — ss.py (SearchScreen), rd.py (RecipeDetailsWindow)

BD_proiect/ — db_connect.py, script.sql

Utile/ — config.py, errors.py

## Setup & Installation

Clone the repo

Install dependencies: pip install -r requirements.txt

Set up MySQL — run script.sql to create the database and table

Configure credentials — in config.py, set your MySQL password and API Ninja key

Run: python main.py

## How the AI Classifier Works

The classifier is trained on a small labeled dataset of ingredient strings mapped to categories (Dessert, Chicken, Beef, etc.). It uses CountVectorizer to turn ingredient text into feature vectors and MultinomialNB to predict the most likely category. Results are then sorted so the predicted category appears first, with a confidence threshold of 40% below which the prediction is ignored.

## Known Limitations

Calorie and protein data locked behind API Ninjas free tier

AI training set is small (~25 examples) — accuracy improves with more data

No user accounts; favourites are local to one machine's DB



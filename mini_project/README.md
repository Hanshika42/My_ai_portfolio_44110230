# Weekly Meal Planner & Grocery List Generator

## Project Overview

The Weekly Meal Planner is an AI-powered application that generates personalised seven-day meal plans based on dietary preferences, daily calorie limits, and the number of servings.

It uses Python, Pandas, Streamlit, and the Groq API to generate meal plans, validate recipe selections, calculate nutritional totals, and prepare grocery lists.

## Features

- Generate a complete 7-day meal plan.
- Choose between Veg, Non-veg, and Vegan diets.
- Set a daily calorie limit.
- Select the number of servings.
- Generate breakfast, lunch, and dinner recommendations.
- Validate AI-generated meal plans using Python.
- Calculate daily calorie totals.
- Generate grocery lists with quantities adjusted for servings.
- Download the grocery list as a CSV file.
- Display preparation tips.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application logic |
| Streamlit | User interface |
| Pandas | Dataset processing and calculations |
| Groq API | AI-powered meal plan generation |
| openai/gpt-oss-20b | Language model |

## Project Structure

```text
Weekly-meal-planner/
│
├── app.py
├── generate_data.py
├── requirements.txt
├── test-log.md
├── .env.example
├── README.md
│
├── data/
│   └── recipes.csv
│
└── prompts/
    └── prompts.md
```

## Dataset

The application uses `recipes.csv`, containing recipe information such as:

- Recipe ID and recipe name
- Meal type
- Dietary category
- Calories per serving
- Ingredients
- Preparation time

The dataset is stored in the `data` directory.

## AI Workflow

1. The user selects a dietary preference, calorie limit, and serving count.
2. The application filters recipes according to the selected diet.
3. The Groq API generates a seven-day meal plan in JSON format.
4. Python validates recipe IDs, meal types, dietary categories, and calorie limits.
5. Invalid plans are rejected and the application attempts to generate a corrected plan.
6. Pandas calculates calorie totals and combines grocery ingredients.
7. The application displays the weekly plan and downloadable grocery list.

## Calorie and Serving Calculation

Daily calorie totals are calculated using the CSV's per-serving calorie values.

The number of servings affects grocery quantities, not the per-person daily calorie total.

## Validation and Testing

The application includes validation checks for:

- Missing or invalid CSV columns and values
- Duplicate recipe IDs
- Invalid meal types and dietary categories
- Recipe IDs not present in the dataset
- Meal type and dietary mismatches
- Daily calorie limits
- Consecutive-day recipe repetition

Testing scenarios and results are documented in `test-log.md`.

## Prompt Engineering

The prompts used for AI meal plan generation and validation are documented in:

`prompts/prompts.md`

The prompt was improved to clarify that calorie calculations must use per-serving values and must not be multiplied by the number of servings.

## Responsible AI Considerations

- The application provides general meal-planning suggestions, not medical or professional dietary advice.
- Users should check ingredients and allergens before preparing meals.
- AI-generated recommendations are validated using Python.
- API keys must be stored securely and must not be committed to GitHub.

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Weekly-meal-planner
```

### 2. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 3. Configure the Groq API key

Create a `.env` file or configure Streamlit secrets with your Groq API key.

For Streamlit secrets, use:

```toml
GROQ_API_KEY = "your_groq_api_key"
```

Never upload your actual API key to GitHub.

### 4. Run the application

```bash
python -m streamlit run app.py
```

## Future Enhancements

- User accounts and saved meal plans
- More detailed nutritional analysis
- Recipe search and filtering
- Improved ingredient and allergen validation
- Meal plan export as PDF

## Project Status

Developed as part of the TIME Generative AI project.

**Developer:** Hanshika Singh

## Live Application

The Weekly Meal Planner is deployed and accessible online.

**[Launch Weekly Meal Planner](https://myaiportfolio44110230-jnyksvjhes2djogyimfggq.streamlit.app/)**

**Project Repository:** [View Source Code](./mini_project/)

**Technologies:** Python | Streamlit | Pandas | Groq API

**Key Features**
- AI-powered 7-day meal planning.
- Vegetarian, non-vegetarian and vegan preferences.
- Daily calorie calculations and validation.
- Automated grocery list generation.
- Grocery list download.

**Developer:** Hanshika Singh

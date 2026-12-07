# AI Prompts - Weekly Meal Planner & Grocery List

## 1. System Prompt

You are a weekly meal planning assistant. Return valid JSON only.

## 2. Weekly Meal Plan Generation Prompt

Create a weekly meal plan for 7 days.

**USER PREFERENCES:**
- Diet: {diet}
- Daily calorie limit per person: {calorie_limit}
- Number of servings: {servings}

**AVAILABLE RECIPES:**
{recipes}

**REQUIREMENTS:**
1. Include exactly 7 days, Monday to Sunday.
2. Include Breakfast, Lunch and Dinner every day.
3. Use only the recipe IDs provided.
4. Follow the selected diet strictly.
5. Match each recipe to its correct meal type.
6. Keep daily calories within the calorie limit.
7. Do not repeat a recipe on consecutive days.
8. Calories are per serving.
9. Return valid JSON only.
10. Do not include markdown or explanations.

**REQUIRED JSON STRUCTURE:**

```json
{
  "weekly_plan": [
    {
      "day": "Monday",
      "meals": {
        "Breakfast": "B001",
        "Lunch": "L001",
        "Dinner": "D001"
      }
    }
  ],
  "prep_ahead_tips": [
    "Prepare ingredients in advance."
  ]
}
```

## 3. Validation Correction Prompt

Your previous response failed validation.

Correct these errors:
{previous_errors}

Generate a completely corrected meal plan.

## 4. Model Configuration

- Provider: Groq API
- Model: openai/gpt-oss-20b
- Output format: JSON
- Temperature: 0.3

## 5. AI Validation

The generated meal plan is validated using Python before displaying results.

The application checks:
- Exactly seven days are included.
- All three meals are present each day.
- Every recipe ID exists in the dataset.
- Recipes match the selected diet.
- Recipes match their correct meal types.
- No recipe repeats on consecutive days.
- Daily calories remain within the selected limit.

Invalid plans are sent back to the AI for correction, with a maximum of three generation attempts.
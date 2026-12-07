import html
import json
import re

import pandas as pd
import streamlit as st
from groq import Groq


# ============================================================
# 1. PAGE CONFIGURATION AND THEME
# ============================================================

st.set_page_config(
    page_title="MealMate | Weekly Meal Planner",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="collapsed",
)

MODEL_NAME = "openai/gpt-oss-20b"

REQUIRED_COLUMNS = [
    "recipe_id",
    "recipe_name",
    "meal_type",
    "diet",
    "calories",
    "ingredients",
    "prep_minutes",
]

DAYS = [
    "Monday", "Tuesday", "Wednesday", "Thursday",
    "Friday", "Saturday", "Sunday",
]
MEALS = ["Breakfast", "Lunch", "Dinner"]

DIET_MAPPING = {
    "Veg": ["vegetarian", "veg"],
    "Non-veg": ["non-vegetarian", "non veg", "non-veg"],
    "Vegan": ["vegan"],
}

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@600;700&display=swap');

    :root {
        --green: #23483B;
        --green-dark: #18372D;
        --sage: #E8F0E8;
        --cream: #FAF8F2;
        --ink: #25332D;
        --muted: #718078;
        --line: #E5EAE4;
    }

    .stApp {
        background: var(--cream);
        color: var(--ink);
        font-family: 'DM Sans', sans-serif;
    }

    [data-testid="stHeader"] {
        background: rgba(250, 248, 242, 0.92);
    }

    .block-container {
        max-width: 1180px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    h1, h2, h3, p, label, div {
        font-family: 'DM Sans', sans-serif;
    }

    .hero {
        background: linear-gradient(120deg, #18372D 0%, #315B49 100%);
        border-radius: 22px;
        padding: 2.1rem 2.2rem;
        color: white;
        margin-bottom: 1.5rem;
        box-shadow: 0 12px 30px rgba(27, 59, 46, 0.12);
    }

    .hero-kicker {
        color: #C8DDC9;
        font-size: 0.76rem;
        font-weight: 700;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        margin-bottom: 0.55rem;
    }

    .hero-title {
        color: #FFFFFF;
        font-family: 'Playfair Display', Georgia, serif;
        font-size: clamp(2rem, 4vw, 3.15rem);
        line-height: 1.12;
        font-weight: 700;
        margin: 0;
    }

    .hero-subtitle {
        color: #E1EAE2;
        font-size: 1rem;
        margin-top: 0.8rem;
        max-width: 650px;
    }

    .section-eyebrow {
        color: #718078;
        font-size: 0.72rem;
        font-weight: 800;
        letter-spacing: 0.13em;
        text-transform: uppercase;
        margin-bottom: 0.25rem;
    }

    .section-title {
        color: #20392F;
        font-family: 'Playfair Display', Georgia, serif;
        font-size: 1.65rem;
        font-weight: 700;
        margin: 0 0 0.8rem 0;
    }

    .soft-card {
        background: #FFFFFF;
        border: 1px solid var(--line);
        border-radius: 16px;
        padding: 1.1rem 1.2rem;
        box-shadow: 0 4px 16px rgba(35, 72, 59, 0.035);
    }

    .metric-label {
        color: #718078;
        font-size: 0.76rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
    }

    .metric-value {
        color: #23483B;
        font-size: 1.55rem;
        font-weight: 800;
        margin-top: 0.2rem;
    }

    .meal-card {
        background: #FFFFFF;
        border: 1px solid var(--line);
        border-radius: 14px;
        padding: 0.95rem 1rem;
        margin-bottom: 0.65rem;
    }

    .meal-type {
        color: #718078;
        text-transform: uppercase;
        letter-spacing: 0.09em;
        font-size: 0.68rem;
        font-weight: 800;
        margin-bottom: 0.25rem;
    }

    .meal-name {
        color: #25332D;
        font-size: 1rem;
        font-weight: 700;
    }

    .meal-meta {
        color: #718078;
        font-size: 0.8rem;
        margin-top: 0.25rem;
    }

    .day-heading {
        color: #23483B;
        font-weight: 800;
        font-size: 1.05rem;
    }

    .tip-card {
        background: #EDF4EC;
        border: 1px solid #DCE9DB;
        border-radius: 12px;
        padding: 0.85rem 1rem;
        color: #345642;
        margin-bottom: 0.55rem;
    }

    .small-note {
        color: #718078;
        font-size: 0.82rem;
    }

    div.stButton > button[kind="primary"] {
        background: #23483B;
        border: 1px solid #23483B;
        color: white;
        border-radius: 10px;
        min-height: 2.8rem;
        font-weight: 700;
        padding: 0.55rem 1.3rem;
    }

    div.stButton > button[kind="primary"]:hover {
        background: #18372D;
        border-color: #18372D;
        color: white;
    }

    div[data-testid="stFileUploader"] {
        background: #FFFFFF;
        border: 1px dashed #B9CBB9;
        border-radius: 12px;
        padding: 0.45rem;
    }

    div[data-testid="stExpander"] {
        background: #FFFFFF;
        border: 1px solid var(--line);
        border-radius: 12px;
    }

    div[data-testid="stTabs"] button {
        font-weight: 700;
    }

    [data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid var(--line);
        border-radius: 14px;
        padding: 0.9rem 1rem;
    }

    @media (max-width: 700px) {
        .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
        }
        .hero {
            padding: 1.5rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# 2. HELPER FUNCTIONS
# ============================================================

def get_groq_client():
    """Read the Groq key from Streamlit secrets."""
    try:
        api_key = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        api_key = ""

    if not api_key:
        return None

    try:
        return Groq(api_key=api_key)
    except Exception:
        return None


def normalise_text(value):
    return str(value).strip().lower()


def validate_dataset(uploaded_df):
    """Validate the uploaded recipe dataset and return a clean copy."""
    if uploaded_df is None:
        return None, "Please upload your recipes.csv file."

    df = uploaded_df.copy()
    missing_columns = [col for col in REQUIRED_COLUMNS if col not in df.columns]

    if missing_columns:
        return None, f"Missing required columns: {', '.join(missing_columns)}"

    if df.empty:
        return None, "The uploaded CSV is empty."

    for col in ["recipe_id", "recipe_name", "meal_type", "diet", "ingredients"]:
        if df[col].isna().any():
            return None, f"Some rows have missing values in '{col}'."

    df["recipe_id"] = df["recipe_id"].astype(str).str.strip()
    df["recipe_name"] = df["recipe_name"].astype(str).str.strip()
    df["meal_type"] = df["meal_type"].astype(str).str.strip().str.lower()
    df["diet"] = df["diet"].astype(str).str.strip().str.lower()
    df["ingredients"] = df["ingredients"].astype(str).str.strip()

    if (df["recipe_id"] == "").any():
        return None, "Some recipes have blank recipe IDs."

    if (df["recipe_name"] == "").any():
        return None, "Some recipes have blank recipe names."

    if (df["ingredients"] == "").any():
        return None, "Some recipes have blank ingredients."

    if df["recipe_id"].duplicated().any():
        duplicates = df.loc[df["recipe_id"].duplicated(), "recipe_id"].tolist()
        return None, f"Duplicate recipe IDs found: {duplicates[:5]}"

    valid_meals = {"breakfast", "lunch", "dinner"}
    invalid_meals = sorted(set(df["meal_type"]) - valid_meals)
    if invalid_meals:
        return None, f"Invalid meal types found: {', '.join(invalid_meals)}"

    valid_diets = {
        "veg", "vegetarian", "non-veg", "non veg",
        "non-vegetarian", "vegan",
    }
    invalid_diets = sorted(set(df["diet"]) - valid_diets)
    if invalid_diets:
        return None, f"Unrecognised diet labels found: {', '.join(invalid_diets)}"

    df["calories"] = pd.to_numeric(df["calories"], errors="coerce")
    if df["calories"].isna().any():
        return None, "Invalid or missing calorie values found in the CSV."

    if (df["calories"] <= 0).any():
        return None, "Calories must be greater than zero."

    df["prep_minutes"] = pd.to_numeric(df["prep_minutes"], errors="coerce")
    if df["prep_minutes"].isna().any() or (df["prep_minutes"] < 0).any():
        return None, "Preparation times must be valid non-negative numbers."

    return df, None


def generate_meal_plan(df, diet, calorie_limit, servings, client, previous_errors=None):
    """Ask Groq for a 7-day plan using only IDs from the uploaded CSV."""
    if client is None:
        return None, "Groq API is not configured. Add GROQ_API_KEY to Streamlit secrets."

    allowed_diets = DIET_MAPPING[diet]
    filtered_df = df[df["diet"].isin(allowed_diets)]

    if filtered_df.empty:
        return None, f"No recipes found for the selected diet: {diet}."

    # Confirm the dataset has options for all three meal categories.
    available_meals = set(filtered_df["meal_type"])
    missing_meals = {"breakfast", "lunch", "dinner"} - available_meals
    if missing_meals:
        return None, (
            "The selected diet does not have recipes for: "
            + ", ".join(sorted(missing_meals))
        )

    recipes = filtered_df[
        ["recipe_id", "recipe_name", "meal_type", "diet", "calories", "prep_minutes"]
    ].to_dict(orient="records")

    correction_message = ""
    if previous_errors:
        correction_message = (
            "\nYour previous response failed validation. Correct these errors:\n"
            + json.dumps(previous_errors)
            + "\nReturn a completely corrected JSON meal plan."
        )

    prompt = f"""
Create a weekly meal plan for exactly 7 days, Monday to Sunday.

USER PREFERENCES:
Diet: {diet}
Daily calorie limit per person: {calorie_limit} kcal
Number of servings: {servings}

AVAILABLE RECIPES:
{json.dumps(recipes)}

REQUIREMENTS:
1. Include exactly 7 days, Monday through Sunday, in that order.
2. Include exactly Breakfast, Lunch and Dinner for every day.
3. Use only recipe_id values from AVAILABLE RECIPES.
4. Every recipe must match the selected diet.
5. Every recipe must match its correct meal_type.
6. Calculate each day's calories by adding the per-serving calories of its three recipes.
7. Each day's per-person total must be at or below {calorie_limit} kcal.
8. Never multiply the calorie total by the number of servings.
9. Do not use the same recipe on consecutive days.
10. Return valid JSON only, without markdown fences or explanations.

Return this exact JSON structure:
{{
  "weekly_plan": [
    {{
      "day": "Monday",
      "meals": {{
        "Breakfast": "RECIPE_ID",
        "Lunch": "RECIPE_ID",
        "Dinner": "RECIPE_ID"
      }}
    }}
  ],
  "prep_ahead_tips": [
    "Prepare ingredients in advance."
  ]
}}
{correction_message}
"""

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a careful weekly meal planning assistant. "
                        "Use only supplied recipe IDs and return valid JSON only."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )

        result = response.choices[0].message.content.strip()
        result = re.sub(
            r"^```(?:json)?\s*|\s*```$",
            "",
            result,
            flags=re.IGNORECASE,
        )
        return json.loads(result), None

    except json.JSONDecodeError:
        return None, "The AI returned invalid JSON. Please try generating the plan again."
    except Exception as exc:
        return None, f"Groq API error: {exc}"


def validate_meal_plan(plan, df, diet, calorie_limit):
    """Validate plan structure, recipe IDs, diet, meal types and calories."""
    errors = []

    if not isinstance(plan, dict):
        return ["The AI response must be a JSON object."]

    weekly_plan = plan.get("weekly_plan")
    if not isinstance(weekly_plan, list):
        return ["Missing or invalid weekly_plan."]
    if len(weekly_plan) != 7:
        return ["The plan must contain exactly 7 days."]

    recipe_lookup = df.set_index("recipe_id").to_dict(orient="index")
    allowed_diets = DIET_MAPPING[diet]
    previous_day_recipes = set()

    for index, day_data in enumerate(weekly_plan):
        expected_day = DAYS[index]

        if not isinstance(day_data, dict):
            errors.append(f"Invalid day structure for {expected_day}.")
            continue

        if day_data.get("day") != expected_day:
            errors.append(f"Expected {expected_day} at position {index + 1}.")

        meal_data = day_data.get("meals")
        if not isinstance(meal_data, dict):
            errors.append(f"Invalid meal structure on {expected_day}.")
            continue

        if set(meal_data.keys()) != set(MEALS):
            errors.append(
                f"{expected_day} must contain exactly Breakfast, Lunch and Dinner."
            )
            continue

        current_day_recipes = set()
        daily_calories = 0
        day_is_valid = True

        for meal in MEALS:
            recipe_id = str(meal_data[meal]).strip()

            if recipe_id not in recipe_lookup:
                errors.append(f"Invalid recipe ID {recipe_id} on {expected_day}.")
                day_is_valid = False
                continue

            recipe = recipe_lookup[recipe_id]
            recipe_diet = normalise_text(recipe["diet"])
            recipe_meal = normalise_text(recipe["meal_type"])

            if recipe_diet not in allowed_diets:
                errors.append(f"Diet mismatch for {recipe_id} on {expected_day}.")
                day_is_valid = False

            if recipe_meal != meal.lower():
                errors.append(f"Incorrect meal type for {recipe_id} on {expected_day}.")
                day_is_valid = False

            daily_calories += float(recipe["calories"])
            current_day_recipes.add(recipe_id)

        if current_day_recipes.intersection(previous_day_recipes):
            errors.append(f"Recipe repeated on consecutive days: {expected_day}.")

        previous_day_recipes = current_day_recipes

        if day_is_valid and daily_calories > calorie_limit:
            errors.append(
                f"{expected_day} exceeds the calorie limit. "
                f"Total: {daily_calories:.0f} kcal."
            )

    return errors


def build_grocery_list(plan, df, servings):
    """Combine matching ingredients and scale quantities by servings."""
    recipe_lookup = df.set_index("recipe_id").to_dict(orient="index")
    grocery_items = []

    for day_data in plan["weekly_plan"]:
        for recipe_id in day_data["meals"].values():
            recipe = recipe_lookup[str(recipe_id).strip()]
            ingredients_text = str(recipe["ingredients"])

            for ingredient in ingredients_text.split(";"):
                parts = ingredient.strip().split(":")
                if len(parts) != 3:
                    continue

                name, quantity, unit = parts
                try:
                    scaled_quantity = float(quantity.strip()) * servings
                except (TypeError, ValueError):
                    continue

                if not name.strip() or not unit.strip():
                    continue

                grocery_items.append(
                    {
                        "Ingredient": name.strip().replace("_", " ").title(),
                        "Quantity": scaled_quantity,
                        "Unit": unit.strip().lower(),
                    }
                )

    if not grocery_items:
        return pd.DataFrame(columns=["Ingredient", "Quantity", "Unit"])

    grocery_df = pd.DataFrame(grocery_items)
    grocery_df = (
        grocery_df.groupby(["Ingredient", "Unit"], as_index=False)["Quantity"]
        .sum()
        .sort_values("Ingredient")
    )
    grocery_df["Quantity"] = grocery_df["Quantity"].round(2)
    return grocery_df


def safe_html(value):
    return html.escape(str(value))


# ============================================================
# 3. HERO HEADER
# ============================================================

st.markdown(
    """
    <div class="hero">
        <div class="hero-kicker">AI-powered weekly food planning</div>
        <h1 class="hero-title">Your week, thoughtfully planned.</h1>
        <div class="hero-subtitle">
            Personalised meals, clear calorie targets and one combined grocery list.
            Spend less time planning and more time enjoying your food.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# 4. USER PREFERENCES
# ============================================================

st.markdown(
    '<div class="section-eyebrow">01 / Start with your preferences</div>'
    '<div class="section-title">Build your weekly plan</div>',
    unsafe_allow_html=True,
)

pref_col1, pref_col2, pref_col3 = st.columns([1.2, 1, 1])

with pref_col1:
    diet_preference = st.selectbox(
        "Diet preference",
        ["Veg", "Non-veg", "Vegan"],
        help="Choose the dietary category used to filter the recipe dataset.",
    )

with pref_col2:
    daily_calorie_limit = st.number_input(
        "Daily calorie limit per person",
        min_value=500,
        max_value=5000,
        value=2000,
        step=100,
        help="The total of breakfast, lunch and dinner per person.",
    )

with pref_col3:
    servings = st.number_input(
        "Number of servings",
        min_value=1,
        max_value=10,
        value=1,
        step=1,
        help="Grocery quantities are multiplied by this number.",
    )

st.caption(
    "Calorie totals are calculated per person. Servings scale grocery quantities only."
)


# ============================================================
# 5. RECIPE DATASET UPLOAD AND VALIDATION
# ============================================================

st.markdown(
    '<div class="section-eyebrow">02 / Your recipe collection</div>'
    '<div class="section-title">Upload your recipe dataset</div>',
    unsafe_allow_html=True,
)

uploaded_file = st.file_uploader(
    "Choose your recipes.csv file",
    type=["csv"],
    help="The CSV must contain all seven required recipe columns.",
)

df = None
dataset_error = None

if uploaded_file is not None:
    try:
        raw_df = pd.read_csv(uploaded_file, dtype={"recipe_id": str})
        df, dataset_error = validate_dataset(raw_df)
    except Exception as exc:
        dataset_error = f"Could not read the CSV file: {exc}"

if uploaded_file is None:
    st.info("Upload your recipes.csv file to continue.")
elif dataset_error:
    st.error(dataset_error)
else:
    st.success(f"Recipe dataset loaded successfully: {len(df)} recipes.")

    with st.expander("Preview recipe dataset"):
        st.dataframe(df, use_container_width=True, hide_index=True)

    with st.expander("Dataset summary"):
        summary_col1, summary_col2, summary_col3 = st.columns(3)
        summary_col1.metric("Total recipes", len(df))
        summary_col2.metric("Meal categories", df["meal_type"].nunique())
        summary_col3.metric("Diet categories", df["diet"].nunique())


# ============================================================
# 6. GENERATE THE WEEKLY MEAL PLAN
# ============================================================

st.markdown("---")
st.markdown(
    '<div class="section-eyebrow">03 / Let the planner work</div>'
    '<div class="section-title">Generate your weekly meal plan</div>',
    unsafe_allow_html=True,
)

generate_col, help_col = st.columns([1, 2])

with generate_col:
    generate_clicked = st.button(
        "✨  Generate my meal plan",
        type="primary",
        use_container_width=True,
        disabled=(df is None or dataset_error is not None),
    )

with help_col:
    st.markdown(
        '<div class="small-note" style="padding-top:0.65rem;">'
        "The AI selects recipes from your uploaded dataset. Python checks "
        "the recipe IDs, meal types, diet labels and daily calorie limits."
        "</div>",
        unsafe_allow_html=True,
    )

if generate_clicked:
    st.session_state.pop("meal_plan_response", None)
    st.session_state.pop("meal_plan_settings", None)

    groq_client = get_groq_client()

    if groq_client is None:
        st.error(
            "Groq API key not found. Add GROQ_API_KEY to your local "
            ".streamlit/secrets.toml file or Streamlit Cloud Secrets."
        )
    else:
        previous_errors = None
        validated_plan = None
        final_errors = None
        api_error = None

        progress_bar = st.progress(0)
        status_text = st.empty()

        for attempt in range(3):
            status_text.info(f"Generating and validating your plan: attempt {attempt + 1} of 3...")
            progress_bar.progress((attempt + 1) / 3)

            plan, api_error = generate_meal_plan(
                df=df,
                diet=diet_preference,
                calorie_limit=daily_calorie_limit,
                servings=servings,
                client=groq_client,
                previous_errors=previous_errors,
            )

            if plan is None:
                break

            final_errors = validate_meal_plan(
                plan=plan,
                df=df,
                diet=diet_preference,
                calorie_limit=daily_calorie_limit,
            )

            if not final_errors:
                validated_plan = plan
                break

            previous_errors = final_errors

        progress_bar.empty()
        status_text.empty()

        if validated_plan is not None:
            st.session_state["meal_plan_response"] = validated_plan
            st.session_state["meal_plan_settings"] = {
                "diet": diet_preference,
                "calorie_limit": int(daily_calorie_limit),
                "servings": int(servings),
            }
            st.success("Your meal plan was generated and passed Python validation.")
        elif api_error:
            st.error(api_error)
        else:
            st.error("A valid meal plan could not be generated after 3 attempts.")
            for error in final_errors or []:
                st.write(f"• {error}")


# ============================================================
# 7. DISPLAY THE GENERATED PLAN
# ============================================================

if "meal_plan_response" in st.session_state:
    plan = st.session_state["meal_plan_response"]
    saved_settings = st.session_state.get("meal_plan_settings", {})
    plan_diet = saved_settings.get("diet", diet_preference)
    plan_calorie_limit = saved_settings.get("calorie_limit", int(daily_calorie_limit))
    plan_servings = saved_settings.get("servings", int(servings))

    # If the uploaded file is no longer present, ask the user to upload it again.
    if df is None:
        st.warning("Please upload the recipe CSV again to display the saved plan.")
    else:
        recipe_lookup = df.set_index("recipe_id").to_dict(orient="index")
        display_rows = []
        calorie_rows = []
        total_weekly_calories = 0
        unique_recipe_ids = set()

        for day_data in plan["weekly_plan"]:
            daily_calories = 0
            row = {"Day": day_data["day"]}

            for meal in MEALS:
                recipe_id = str(day_data["meals"][meal]).strip()
                recipe = recipe_lookup[recipe_id]
                row[meal] = recipe["recipe_name"]
                daily_calories += float(recipe["calories"])
                unique_recipe_ids.add(recipe_id)

            row["Daily Calories"] = daily_calories
            total_weekly_calories += daily_calories
            display_rows.append(row)
            calorie_rows.append(
                {"Day": day_data["day"], "Calories": daily_calories}
            )

        average_calories = total_weekly_calories / 7

        st.markdown("---")
        st.markdown(
            '<div class="section-eyebrow">04 / Your personalised results</div>'
            '<div class="section-title">Your week at a glance</div>',
            unsafe_allow_html=True,
        )

        metric1, metric2, metric3, metric4 = st.columns(4)
        metric1.metric("Meals planned", "21")
        metric2.metric("Days covered", "7")
        metric3.metric("Average daily calories", f"{average_calories:,.0f} kcal")
        metric4.metric("Unique recipes", len(unique_recipe_ids))

        st.markdown(
            f'<div class="small-note">Diet: <b>{safe_html(plan_diet)}</b>'
            f' &nbsp; · &nbsp; Daily limit: <b>{plan_calorie_limit:,} kcal per person</b>'
            f' &nbsp; · &nbsp; Servings: <b>{plan_servings}</b></div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="section-title" style="margin-top:1.5rem;">'
            "The weekly menu</div>",
            unsafe_allow_html=True,
        )

        # Day-by-day cards make the plan easier to scan than a very wide table.
        for day_data in plan["weekly_plan"]:
            day_name = day_data["day"]
            daily_calories = next(
                item["Calories"] for item in calorie_rows if item["Day"] == day_name
            )
            with st.expander(
                f"{day_name}  ·  {daily_calories:,.0f} kcal",
                expanded=(day_name == "Monday"),
            ):
                meal_columns = st.columns(3)

                for meal_index, meal in enumerate(MEALS):
                    recipe_id = str(day_data["meals"][meal]).strip()
                    recipe = recipe_lookup[recipe_id]
                    with meal_columns[meal_index]:
                        st.markdown(
                            f"""
                            <div class="meal-card">
                                <div class="meal-type">{safe_html(meal)}</div>
                                <div class="meal-name">{safe_html(recipe['recipe_name'])}</div>
                                <div class="meal-meta">
                                    {float(recipe['calories']):.0f} kcal per serving
                                    &nbsp;·&nbsp;
                                    {float(recipe['prep_minutes']):.0f} min
                                </div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )

        st.markdown(
            '<div class="section-title" style="margin-top:1.5rem;">'
            "Daily calorie summary</div>",
            unsafe_allow_html=True,
        )

        calorie_df = pd.DataFrame(calorie_rows)
        chart_col, summary_col = st.columns([1.35, 1])

        with chart_col:
            chart_df = calorie_df.set_index("Day")
            st.bar_chart(chart_df, y="Calories", use_container_width=True)

        with summary_col:
            summary_display = calorie_df.copy()
            summary_display["Calories"] = summary_display["Calories"].map(
                lambda value: f"{value:,.0f} kcal"
            )
            summary_display["Limit"] = f"{plan_calorie_limit:,} kcal"
            summary_display["Status"] = calorie_df["Calories"].apply(
                lambda value: "Within limit" if value <= plan_calorie_limit else "Over limit"
            )
            st.dataframe(
                summary_display,
                use_container_width=True,
                hide_index=True,
            )

        # Preparation tips
        tips = plan.get("prep_ahead_tips", [])
        if isinstance(tips, list) and tips:
            st.markdown(
                '<div class="section-title" style="margin-top:1.5rem;">'
                "A little preparation goes a long way</div>",
                unsafe_allow_html=True,
            )
            tip_columns = st.columns(2)
            for index, tip in enumerate(tips):
                with tip_columns[index % 2]:
                    st.markdown(
                        f'<div class="tip-card">✓ &nbsp; {safe_html(tip)}</div>',
                        unsafe_allow_html=True,
                    )

        # Grocery list
        st.markdown("---")
        st.markdown(
            '<div class="section-eyebrow">05 / Take the plan shopping</div>'
            '<div class="section-title">Your combined grocery list</div>',
            unsafe_allow_html=True,
        )
        grocery_df = build_grocery_list(plan, df, plan_servings)

        if grocery_df.empty:
            st.warning(
                "No grocery items could be read. Check that ingredients use "
                "the format ingredient:quantity:unit, separated by semicolons."
            )
        else:
            grocery_left, grocery_right = st.columns([1.6, 1])

            with grocery_left:
                st.dataframe(
                    grocery_df,
                    use_container_width=True,
                    hide_index=True,
                )

            with grocery_right:
                st.markdown(
                    """
                    <div class="soft-card">
                        <div class="metric-label">Shopping list ready</div>
                        <div class="metric-value">✓</div>
                        <p class="small-note">
                            Ingredients from all 21 meals are combined.
                            Quantities are adjusted for your selected servings.
                        </p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                csv_data = grocery_df.to_csv(index=False).encode("utf-8")
                st.download_button(
                    label="⬇ Download grocery list (CSV)",
                    data=csv_data,
                    file_name="weekly_grocery_list.csv",
                    mime="text/csv",
                    use_container_width=True,
                )

        st.caption(
            "Calorie values are per person and use the CSV's per-serving values. "
            "Grocery quantities are scaled by the selected number of servings."
        )


# ============================================================
# 8. RESPONSIBLE AI NOTE
# ============================================================

st.markdown("---")
st.markdown(
    """
    <div class="small-note">
        <b>Responsible AI note:</b> This application provides general meal-planning
        suggestions and is not medical or professional dietary advice. Check
        ingredients and allergens before preparing meals. Vegan suitability is
        based on the diet labels in the uploaded dataset; ingredient-level
        allergen and dietary verification should be performed by the user.
    </div>
    """,
    unsafe_allow_html=True,
)

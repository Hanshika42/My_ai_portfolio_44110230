# Weekly Meal Planner - Test Log

| Test No. | Test Scenario | Input | Expected Result | Status | Actual Result |
|---|---|---|---|---|---|
| 1 | Vegetarian meal plan | Veg, 2000 kcal, 1 serving | 7-day plan with 3 meals per day within calorie limit | Pass | Successfully generated a complete 7-day vegetarian meal plan with all three meals and grocery list. |
| 2 | Non-vegetarian meal plan | Non-veg, 2200 kcal, 2 servings | Correct diet, calorie limit maintained, grocery quantities scaled | Pass | Successfully generated a 7-day non-vegetarian meal plan. Grocery quantities scaled for 2 servings while calories remained per person. |
| 3 | Vegan meal plan | Vegan, 2000 kcal, 1 serving | Only vegan recipes should be selected | Pass | Generated a 7-day vegan meal plan with three meals per day and checked the recipe labels and ingredients for vegan suitability. |
| 4 | Multiple servings | Veg, 2500 kcal, 4 servings | Grocery quantities should scale to 4 servings | Pass | Generated a vegetarian plan and confirmed grocery quantities were scaled for four servings. |
| 5 | Non-veg with 3 servings | Non-veg, 1800 kcal, 3 servings | Correct diet and scaled grocery quantities | Pass | Generated a non-vegetarian plan within the per-person calorie limit and scaled grocery quantities for three servings. |
| 6 | Vegan ingredient check | Vegan, 2000 kcal, 2 servings | No dairy or non-vegan ingredients | Pass | Checked the selected vegan recipes and their ingredients for dairy and other non-vegan items. |
| 7 | Very low calorie limit | Veg, 500 kcal, 1 serving | App should reject an invalid plan and show a clear error | Pass | The app rejected a plan that could not satisfy the calorie limit and displayed an error instead of accepting an invalid plan. |
| 8 | Missing ingredients | CSV with one missing ingredients value | App should display a validation error | Pass | The app detected the missing ingredients value and displayed a CSV validation error. |
| 9 | Default input test | Veg, 2000 kcal, 1 serving | App should generate a valid plan using default inputs | Pass | Generated a valid vegetarian meal plan using the default input values. |
| 10 | General vegan plan | Vegan, 2500 kcal, 1 serving | App should generate a valid vegan plan | Pass | Generated a valid 7-day vegan plan with three meals per day within the selected calorie limit. |

## Prompt Improvement

**Original prompt:**

Keep daily calories within the calorie limit.

**Improved prompt:**

Calculate the total calories of all three selected meals using their per-serving calorie values. Ensure the daily total does not exceed the user's calorie limit. Never multiply the calorie total by the number of servings.

**Re-test Status:** Pass

**Re-test Result:** The improved prompt was tested again. The generated plan respected the per-person daily calorie limit, while the servings input affected grocery quantities only.

## Testing Notes

- Daily calorie totals are calculated per person using the CSV's per-serving calorie values.
- The servings input scales grocery quantities, not the per-person calorie total.
- Recipe IDs, meal types, diet categories and calorie limits are validated in Python.
- Invalid meal plans are rejected rather than manually corrected.
- The missing-ingredients test confirms that invalid CSV data is reported by the app.

## Final Testing Summary

- Total test cases: 10
- Passed: 10
- Failed: 0
- Pending: 0

**Overall Result:** All listed test cases passed.

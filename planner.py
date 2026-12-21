"""Pure meal-planning logic: units, BMR, calorie split and basket selection.

No Streamlit and no network here, so every number the app shows is testable.
"""

import random

UNITS_CM_TO_IN = 0.393701
UNITS_KG_TO_LB = 2.20462
UNITS_LB_TO_KG = 1 / UNITS_KG_TO_LB
UNITS_IN_TO_CM = 2.54

# Share of the daily target given to each meal.
MEAL_SPLIT = {"breakfast": 1 / 2, "lunch": 1 / 3, "dinner": 1 / 6}


def imperial_to_metric(weight_lb, height_ft, height_in):
    """Return (weight_kg, height_cm) from pounds and feet + inches."""
    weight_kg = weight_lb * UNITS_LB_TO_KG
    height_cm = (height_ft * 12 + height_in) * UNITS_IN_TO_CM
    return weight_kg, height_cm


def calculate_bmr(weight, height, age, gender):
    """Mifflin-St Jeor basal metabolic rate in kcal/day (weight kg, height cm)."""
    base = 9.99 * weight + 6.25 * height - 4.92 * age
    return base + 5 if gender == "Male" else base - 161


def meal_targets(daily_calories):
    """Split a daily calorie target into breakfast, lunch and dinner targets."""
    return {meal: round(daily_calories * share, 2) for meal, share in MEAL_SPLIT.items()}


def all_ingredients(*food_tables):
    """Every ingredient name across the given food tables, sorted."""
    names = set()
    for table in food_tables:
        for foods in table.values():
            names.update(foods)
    return sorted(names)


def exclude_items(food_groups, excluded):
    """Copy of food_groups without the excluded ingredients (allergies, dislikes)."""
    excluded = set(excluded)
    return {
        group: {item: cals for item, cals in foods.items() if item not in excluded}
        for group, foods in food_groups.items()
    }


def knapsack(target_calories, food_groups):
    """0/1 knapsack: the ingredient set whose calories get closest to the target without going over.

    Returns (selected_items, total_calories).
    """
    target = int(target_calories)
    if target <= 0:
        return [], 0

    items = [(cals, item) for foods in food_groups.values() for item, cals in foods.items()]
    n = len(items)
    dp = [[0] * (target + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        cals = items[i - 1][0]
        for j in range(target + 1):
            dp[i][j] = dp[i - 1][j]
            if cals <= j:
                dp[i][j] = max(dp[i][j], dp[i - 1][j - cals] + cals)

    selected = []
    j = target
    for i in range(n, 0, -1):
        if dp[i][j] != dp[i - 1][j]:
            cals, item = items[i - 1]
            selected.append(item)
            j -= cals

    return selected, dp[n][target]


def random_greedy(target_calories, food_groups, rng=random):
    """Pick random ingredients until within 10 kcal of the target or nothing else fits."""
    calories = 0
    selected = []
    remaining = {item: cals for foods in food_groups.values() for item, cals in foods.items()}

    while remaining and abs(calories - target_calories) >= 10:
        item = rng.choice(sorted(remaining))
        cals = remaining.pop(item)
        if calories + cals <= target_calories:
            selected.append(item)
            calories += cals

    return selected, calories


def pretty(item):
    """'greek_yogurt' -> 'Greek yogurt'."""
    return item.replace("_", " ").capitalize()

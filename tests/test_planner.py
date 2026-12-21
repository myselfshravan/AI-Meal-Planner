import random

import pytest

from data import food_items_breakfast, food_items_dinner, food_items_lunch
from planner import (
    all_ingredients,
    calculate_bmr,
    exclude_items,
    imperial_to_metric,
    knapsack,
    meal_targets,
    pretty,
    random_greedy,
)


def calories_of(items, table):
    lookup = {item: cals for foods in table.values() for item, cals in foods.items()}
    return sum(lookup[i] for i in items)


def test_imperial_to_metric():
    kg, cm = imperial_to_metric(154, 5, 10)
    assert kg == pytest.approx(69.85, abs=0.01)
    assert cm == pytest.approx(177.8)


def test_bmr_mifflin_st_jeor():
    assert calculate_bmr(70, 175, 30, "Male") == pytest.approx(1650.45)
    assert calculate_bmr(70, 175, 30, "Female") == pytest.approx(1484.45)


def test_meal_targets_split_the_whole_day():
    targets = meal_targets(1800)
    assert targets == {"breakfast": 900.0, "lunch": 600.0, "dinner": 300.0}
    assert sum(targets.values()) == pytest.approx(1800)


@pytest.mark.parametrize("table", [food_items_breakfast, food_items_lunch, food_items_dinner])
@pytest.mark.parametrize("target", [150, 333, 600, 900])
def test_knapsack_never_exceeds_target_and_reports_true_total(table, target):
    items, total = knapsack(target, table)
    assert total <= target
    assert total == calories_of(items, table)
    assert len(items) == len(set(items))


def test_knapsack_is_optimal_on_a_small_case():
    groups = {"a": {"x": 5, "y": 4}, "b": {"z": 3}}
    items, total = knapsack(7, groups)
    assert total == 7
    assert sorted(items) == ["y", "z"]


def test_knapsack_handles_zero_and_negative_targets():
    assert knapsack(0, food_items_breakfast) == ([], 0)
    assert knapsack(-161, food_items_breakfast) == ([], 0)


def test_excluded_items_never_appear():
    banned = ["eggs", "milk", "cheese", "greek_yogurt", "nuts", "peanut_butter"]
    items, _ = knapsack(900, exclude_items(food_items_breakfast, banned))
    assert not set(items) & set(banned)


def test_random_greedy_terminates_when_nothing_fits():
    items, total = random_greedy(1, food_items_breakfast, rng=random.Random(0))
    assert total <= 1
    items, total = random_greedy(500, food_items_breakfast, rng=random.Random(0))
    assert total <= 500
    assert total == calories_of(items, food_items_breakfast)


def test_ingredient_list_and_pretty_names():
    names = all_ingredients(food_items_breakfast, food_items_lunch)
    assert names == sorted(set(names))
    assert "quinoa" in names
    assert pretty("greek_yogurt") == "Greek yogurt"

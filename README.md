# 🍴 AI Meal Planner

**Your body's numbers in, a full day of dishes out: exact calorie math picks the ingredients, Llama-3.3 70B turns them into meals you'd actually want to eat.**

[![CI](https://github.com/myselfshravan/AI-Meal-Planner/actions/workflows/ci.yml/badge.svg)](https://github.com/myselfshravan/AI-Meal-Planner/actions/workflows/ci.yml)
[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://ai-meal-planner.streamlit.app)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

### ▶ [Try it live](https://ai-meal-planner.streamlit.app)

![Meal planner input](https://github.com/myselfshravan/AI-Meal-Planner/assets/71520844/b33ba708-ded4-467d-8e0a-68f5e47e4b80)
![Calorie baskets](https://github.com/myselfshravan/AI-Meal-Planner/assets/71520844/5d1d86ed-d7f5-46a0-9dfe-42b2d43bae90)
![Generated dishes](https://github.com/myselfshravan/AI-Meal-Planner/assets/71520844/895511ea-7e07-4c6c-827b-2fa948f47623)

## What it does

1. You enter age, height, weight and gender, in **metric or imperial**.
2. It computes your daily calorie needs with the **Mifflin-St Jeor** equation.
3. It splits the day into breakfast, lunch and dinner targets.
4. For each meal, a **0/1 knapsack** picks the ingredient basket that gets closest to the target without going over, from 85 whole foods. Anything you mark as an allergy, restriction or dislike is left out.
5. **Llama-3.3 70B on Groq** turns each basket into a named dish with a short description and nutrition notes, in about a second.

## Why it's cool

- **The math is exact, the creativity is AI.** LLMs are bad at arithmetic and great at recipes. Here the calorie numbers come from dynamic programming, never from the model, and the model only does what it's good at.
- **Optimal, not random.** The knapsack is provably the best fit under your target for the given ingredients. No "about 600 kcal, probably".
- **Fast.** Groq inference means three dishes come back before you finish scrolling.
- **Tested end to end.** 24 tests cover the planner math and drive the real Streamlit app headlessly (metric, imperial, missing-key paths) on every push.

## How it works

```mermaid
flowchart LR
  U["You: age, height, weight,<br/>gender, foods to avoid"] --> B["Mifflin-St Jeor BMR"]
  B --> S["Split: breakfast ½ · lunch ⅓ · dinner ⅙"]
  S --> K["0/1 knapsack per meal<br/>(85 foods, exclusions removed)"]
  K --> T["Baskets + calorie totals"]
  T --> L["Llama-3.3 70B on Groq"]
  L --> D["Named dishes + descriptions<br/>+ nutrition notes"]
```

All the numbers live in [`planner.py`](planner.py): pure Python, no Streamlit, no network, fully unit-tested.
The UI is [`streamlit_meal_planner.py`](streamlit_meal_planner.py), the food table is [`data.py`](data.py) and the prompts are in [`prompts.py`](prompts.py).

## Quickstart

```bash
git clone https://github.com/myselfshravan/AI-Meal-Planner.git
cd AI-Meal-Planner
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Free key from https://console.groq.com — needed only for the dish-generation step
mkdir -p .streamlit && echo 'GROQ_API_KEY = "gsk_..."' > .streamlit/secrets.toml
# (or: export GROQ_API_KEY=gsk_...)

streamlit run streamlit_meal_planner.py
```

The calorie target and baskets work without a key. The app tells you if the key is missing when you ask for dishes.

### Run the tests

```bash
pip install -r requirements-dev.txt
pytest -q
```

## Tech stack

Python 3.11+ · Streamlit · pandas · Groq API (Llama-3.3 70B Versatile) · dynamic programming (0/1 knapsack) · pytest + Streamlit `AppTest` · GitHub Actions.

## Roadmap

- Macro targets (protein, carbs, fat) alongside calories
- Activity level (TDEE) on top of BMR
- Portion sizes and recipes with steps
- Diet presets (vegetarian, vegan, high-protein)

## License

[MIT](LICENSE)

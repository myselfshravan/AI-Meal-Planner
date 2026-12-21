import os

import pandas as pd
import requests
import streamlit as st

from data import food_items_breakfast, food_items_dinner, food_items_lunch
from planner import (
    all_ingredients,
    calculate_bmr,
    exclude_items,
    imperial_to_metric,
    knapsack,
    meal_targets,
    pretty,
)
from prompts import (
    negative_prompt,
    pre_breakfast,
    pre_dinner,
    pre_lunch,
    pre_prompt_b,
    pre_prompt_d,
    pre_prompt_l,
)

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "llama-3.3-70b-versatile"

MEALS = {
    "breakfast": ("Breakfast", food_items_breakfast, pre_prompt_b, pre_breakfast),
    "lunch": ("Lunch", food_items_lunch, pre_prompt_l, pre_lunch),
    "dinner": ("Dinner", food_items_dinner, pre_prompt_d, pre_dinner),
}


def get_api_key():
    """GROQ_API_KEY from .streamlit/secrets.toml, falling back to the environment."""
    try:
        key = st.secrets.get("GROQ_API_KEY")
    except Exception:  # no secrets.toml at all
        key = None
    return key or os.environ.get("GROQ_API_KEY")


def ask_llm(api_key, content):
    """One chat completion from Groq. Returns the text, or raises with a readable message."""
    response = requests.post(
        GROQ_API_URL,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json={"model": GROQ_MODEL, "messages": [{"role": "user", "content": content}]},
        timeout=60,
    )
    body = response.json()
    if response.ok and "choices" in body:
        return body["choices"][0]["message"]["content"]
    message = body.get("error", {}).get("message", response.text) if isinstance(body, dict) else response.text
    raise RuntimeError(f"Groq API error ({response.status_code}): {message}")


st.set_page_config(page_title="AI - Meal Planner", page_icon="🍴")

hide_streamlit_style = """
                    <style>
                    # MainMenu {visibility: hidden;}
                    footer {visibility: hidden;}
                    footer:after {
                    content:'Built by Shravan and Team';
                    visibility: visible;
                    display: block;
                    position: relative;
                    padding: 15px;
                    top: 2px;
                    }
                    #ai-meal-planner {
                      text-align: center; !important
                        }
                    </style>
                    """
st.markdown(hide_streamlit_style, unsafe_allow_html=True)

st.title("AI Meal Planner")
st.divider()

st.write(
    "This is an AI based meal planner that uses a person's information. The planner finds a meal plan "
    "that fits the user's calorie needs, then turns each basket into a dish."
)
st.markdown("*Powered by Llama-3.3 70B on Groq*")

st.divider()

st.write("Enter your information:")
name = st.text_input("Enter your name")
age = st.number_input("Enter your age", step=1)

unit_preference = st.radio("Preferred units:", ["Metric (kg, cm)", "Imperial (lb, ft + in)"])

if unit_preference == "Metric (kg, cm)":
    weight = st.number_input("Enter your weight (kg)")
    height = st.number_input("Enter your height (cm)")
else:
    weight_lb = st.number_input("Enter your weight (lb)")
    col1, col2 = st.columns(2)
    with col1:
        height_ft = st.number_input("Enter your height (ft)")
    with col2:
        height_in = st.number_input("Enter your height (in)")
    weight, height = imperial_to_metric(weight_lb, height_ft, height_in)

gender = st.radio("Choose your gender:", ["Male", "Female"])

ingredients = all_ingredients(food_items_breakfast, food_items_lunch, food_items_dinner)
excluded = st.multiselect(
    "Leave out (allergies, restrictions, dislikes):", ingredients, format_func=pretty
)

example_response = (
    f"This is just an example but use your creativity: You can start with, Hello {name}! I'm thrilled to be "
    "your meal planner for the day, and I've crafted a delightful and flavorful meal plan just for you. But fear "
    "not, this isn't your ordinary, run-of-the-mill meal plan. It's a culinary adventure designed to keep your "
    "taste buds excited while considering the calories you can intake. So, get ready!"
)

if not (age > 0 and weight > 0 and height > 0):
    st.info("Enter your age, weight and height to see your daily calorie needs.")
    st.stop()

bmr = calculate_bmr(weight, height, age, gender)
if bmr <= 0:
    st.warning("Those numbers don't give a valid calorie target. Please check your age, weight and height.")
    st.stop()

st.subheader(f"Your daily intake needs to have: {round(bmr, 2)} calories")

if "clicked" not in st.session_state:
    st.session_state.clicked = False


def click_button():
    st.session_state.clicked = True


if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

st.button("Create a Basket", on_click=click_button)
if st.session_state.clicked:
    targets = meal_targets(bmr)
    baskets = {
        meal: knapsack(targets[meal], exclude_items(table, excluded))
        for meal, (_, table, _, _) in MEALS.items()
    }

    st.header("Your Personalized Meal Plan")
    for col, (meal, (label, _, _, _)) in zip(st.columns(3), MEALS.items()):
        items, total = baskets[meal]
        with col:
            st.write(f"Calories for {label}: {targets[meal]}")
            st.dataframe(pd.DataFrame({label: [pretty(i) for i in items]}))
            st.write(f"Total Calories: {total}")

    if st.button("Generate Meal Plan"):
        api_key = get_api_key()
        if not api_key:
            st.error("Set GROQ_API_KEY in .streamlit/secrets.toml or your environment to generate dishes.")
            st.stop()

        for meal, (label, _, intro, sample) in MEALS.items():
            st.markdown("---")
            st.subheader(label)
            items, _ = baskets[meal]
            prompt = intro + str(items) + example_response + sample + negative_prompt
            with st.chat_message("assistant"):
                try:
                    full_response = ask_llm(api_key, prompt)
                except (requests.RequestException, RuntimeError, ValueError) as err:
                    st.error(str(err))
                    st.stop()
                st.write(full_response)
            st.session_state.messages.append({"role": "assistant", "content": full_response})
        st.write("Thank you for using our AI app! I hope you enjoyed it!")

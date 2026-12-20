# Launch post draft

## X / Twitter

LLMs can't count calories. So I don't let them. 🍴

AI Meal Planner:
→ your BMR from Mifflin-St Jeor
→ a knapsack algorithm picks the best ingredient basket for every meal
→ Llama-3.3 70B on Groq turns each basket into a real dish

Exact math, AI creativity. Free and open source:
https://ai-meal-planner.streamlit.app

## LinkedIn

**LLMs are terrible at counting calories. So my meal planner never asks them to.**

Most "AI meal planners" ask a chatbot for "a 600-calorie lunch" and hope the
numbers are right. They usually aren't.

**AI Meal Planner** splits the job in two:

🧮 **The math is exact.** It computes your daily needs with the Mifflin-St Jeor
equation, splits them across breakfast, lunch and dinner, and runs a 0/1
knapsack over 85 whole foods. You get the best basket that fits each target,
with your allergies and dislikes removed.

🤖 **The creativity is AI.** Llama-3.3 70B on Groq turns each basket into a named
dish with a description and nutrition notes, in about a second.

Metric or imperial, 24 automated tests that drive the real app headlessly,
MIT licensed.

Try it: https://ai-meal-planner.streamlit.app
Code: https://github.com/myselfshravan/AI-Meal-Planner

#AI #LLM #Python #Streamlit #Groq #Algorithms

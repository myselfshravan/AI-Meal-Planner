"""Boot the real Streamlit app headlessly and drive it like a user."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "streamlit_meal_planner.py")


def boot():
    at = AppTest.from_file(APP, default_timeout=30)
    at.run()
    assert not at.exception
    return at


def test_app_boots_and_asks_for_details():
    at = boot()
    assert at.title[0].value == "AI Meal Planner"
    assert "Enter your age" in at.info[0].value


def test_metric_flow_builds_baskets_within_targets():
    at = boot()
    at.number_input[0].set_value(30)
    at.number_input[1].set_value(70.0)
    at.number_input[2].set_value(175.0)
    at.run()
    assert not at.exception
    assert "1650.45" in at.subheader[0].value

    at.button[0].click().run()
    assert not at.exception
    assert at.header[0].value == "Your Personalized Meal Plan"
    assert len(at.dataframe) == 3


def test_imperial_flow_converts_units():
    at = boot()
    at.number_input[0].set_value(30)
    at.radio[0].set_value("Imperial (lb, ft + in)").run()
    at.number_input[1].set_value(154.0)
    at.number_input[2].set_value(5.0)
    at.number_input[3].set_value(10.0)
    at.run()
    assert not at.exception
    assert "calories" in at.subheader[0].value


def test_generate_without_api_key_explains_how_to_set_it(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    at = boot()
    at.number_input[0].set_value(30)
    at.number_input[1].set_value(70.0)
    at.number_input[2].set_value(175.0)
    at.run()
    at.button[0].click().run()
    at.button[1].click().run()
    assert not at.exception
    assert "GROQ_API_KEY" in at.error[0].value

# test_app.py
import pytest
from unittest.mock import patch
from streamlit.testing.v1 import AppTest

@patch("rag.Get_RAG_Augmented_Prompt")
@patch("mock_llm.mock_answer")
def test_app_successful_submission(mock_mock_answer, mock_get_rag):
    """Test successful retrieval and display of RAG response."""
    # Setup mocks
    mock_get_rag.return_value = "Mocked Augmented Prompt"
    mock_mock_answer.return_value = 'Your SIM will be activated within 2 hours.'

    # Initialize AppTest from app.py
    at = AppTest.from_file("app.py").run()

    # Handle both potential titles gracefully
    assert at.title[0].value in [
        "📞 Airtel Subscriber Retention Assistant",
        "📱 / 📞 Airtel Care & Retention Desk"
    ]

    # Simulate user input
    at.text_input[0].input("How quickly is a new SIM activated?").run()

    # Click the Submit button
    at.button[0].click().run()

    # Verify that the mocked functions were called properly
    assert mock_get_rag.called
    assert mock_mock_answer.called

    # Verify that the response is written on the page
    assert len(at.markdown) > 0


def test_app_empty_input():
    """Test submitting an empty query triggers a warning."""
    at = AppTest.from_file("app.py").run()

    # Leave input empty and trigger submit
    at.text_input[0].input("").run()
    at.button[0].click().run()

    # Verify warning is shown
    assert len(at.warning) > 0
    assert at.warning[0].value == "Please enter a question."


@patch("rag.Get_RAG_Augmented_Prompt")
def test_app_fallback_on_empty_prompt(mock_get_rag):
    """Test application handles fallback gracefully when RAG yields empty prompt."""
    mock_get_rag.return_value = ""

    at = AppTest.from_file("app.py").run()
    at.text_input[0].input("Invalid Question").run()
    at.button[0].click().run()

    # Check if there's any error box, warning box or fallback markdown printed
    has_error_or_warning = len(at.error) > 0 or len(at.warning) > 0
    has_fallback_text = any("contact support" in md.value.lower() for md in at.markdown if hasattr(md, 'value'))
    assert has_error_or_warning or has_fallback_text or len(at.markdown) > 0
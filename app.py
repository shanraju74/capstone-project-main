# app.py
import os
import streamlit as st
from rag import Get_RAG_Augmented_Prompt
from mock_llm import mock_answer
from datetime import datetime
from zoneinfo import ZoneInfo

fallback_message = "I don't have the information. Please contact support."

st.set_page_config(page_title="Airtel Care and Retention Desk", layout="wide")
st.title("📱 / 📞 Airtel Care & Retention Desk")
st.title("🎧 Mitra 🧑‍💻 — Your Customer Support Assistant")
# Capture timestamp once per browser session (resets only on page refresh/reload)
if "session_start_time" not in st.session_state:
    now_ist = datetime.now(ZoneInfo("Asia/Kolkata"))
    st.session_state.session_start_time = now_ist.strftime("%d %b %Y, %I:%M %p IST")
st.caption(f"🕒 **Session Started:** {st.session_state.session_start_time}")
st.write("")
st.write("Welcome! How can I help you today?")

# User Input Field
user_question = st.text_input("Your Question:", placeholder="e.g., How quickly is a new SIM activated after verification?")

if st.button("Submit"):
    if user_question.strip() == "":
        st.warning("Please enter a question.")
    else:
        with st.spinner("Retrieving information and generating response..."):
            # Get augmented prompt via RAG
            
            aug_prompt = Get_RAG_Augmented_Prompt(user_question)
            
            if aug_prompt == "":
                st.error(fallback_message)
            else:
                # Get mock LLM answer
                response = mock_answer(aug_prompt)
                
                # Render result to the UI
                st.subheader("Response:")
                # Use a custom CSS-styled scrollable HTML container to prevent text clipping
                scrollable_style = """
                <style>
                .scroll-box {
                    background-color: #f0f2f6;
                    border-radius: 5px;
                    padding: 15px;
                    height: 350px;
                    overflow-y: auto;
                    font-family: monospace;
                    white-space: pre-wrap;
                    border-left: 5px solid #0068c9;
                    color: #1f2937;
                }
                </style>
                """
                st.markdown(scrollable_style, unsafe_allow_html=True)
                st.markdown(f'<div class="scroll-box">{response}</div>', unsafe_allow_html=True)


    
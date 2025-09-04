import streamlit as st
import requests
import json
import os

# -----------------------------
# CONFIGURATION
# -----------------------------
# Set your IBM Watsonx / Granite API details
# Replace with your own credentials
IBM_API_KEY = os.getenv("IBM_API_KEY", "YOUR_IBM_API_KEY")
IBM_PROJECT_ID = os.getenv("IBM_PROJECT_ID", "YOUR_IBM_PROJECT_ID")
IBM_REGION = "us-south"  # Example region, adjust if different
IBM_MODEL = "granite-13b-chat-v2"  # Example Granite model

# IBM API endpoint (Watsonx.ai)
IBM_URL = f"https://{region}.ml.cloud.ibm.com/ml/v1/text/generation?version=2023-05-29"

# -----------------------------
# HELPER FUNCTION
# -----------------------------
def query_ibm_model(prompt, user_type="general"):
    """
    Send a prompt to IBM Granite via Watsonx API.
    """
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {IBM_API_KEY}",
    }

    payload = {
        "input": prompt,
        "project_id": IBM_PROJECT_ID,
        "parameters": {
            "decoding_method": "greedy",
            "max_new_tokens": 300,
            "min_new_tokens": 50,
        },
        "model_id": f"ibm/granite/{IBM_MODEL}"
    }

    try:
        response = requests.post(IBM_URL, headers=headers, json=payload)
        response.raise_for_status()
        result = response.json()
        # Extract text (structure may vary based on model version)
        return result.get("results", [{}])[0].get("generated_text", "No response.")
    except Exception as e:
        return f"⚠️ Error: {str(e)}"

# -----------------------------
# STREAMLIT WEB APP
# -----------------------------
st.set_page_config(page_title="Personal Finance Chatbot", page_icon="💰", layout="centered")

st.title("💰 Personal Finance Chatbot")
st.write("Intelligent guidance for **savings, taxes, and investments** using IBM Watson & Granite AI.")

# User profile selection
user_type = st.radio("Select your profile:", ["Student", "Professional", "General User"])

# User input
user_input = st.text_area("💬 Ask me anything about your finances:")

if st.button("Get Guidance"):
    if user_input.strip() == "":
        st.warning("Please enter a question.")
    else:
        # Customize tone based on demographic
        demographic_prompt = f"""
        You are a financial advisor chatbot.
        The user is a {user_type}.
        Provide guidance on savings, taxes, and investments in a way that suits a {user_type}.
        Question: {user_input}
        """
        with st.spinner("Thinking..."):
            response = query_ibm_model(demographic_prompt, user_type)
        st.subheader("🤖 Chatbot Response")
        st.write(response)

# Extra feature: AI-generated budget summary
st.markdown("---")
st.subheader("📊 Generate Budget Summary")
income = st.number_input("Enter your monthly income ($):", min_value=0)
expenses = st.number_input("Enter your monthly expenses ($):", min_value=0)

if st.button("Generate Summary"):
    summary_prompt = f"""
    Create a budget summary for a {user_type}.
    Monthly income: {income}
    Monthly expenses: {expenses}
    Provide spending insights and suggestions for better savings and investments.
    """
    with st.spinner("Generating budget summary..."):
        response = query_ibm_model(summary_prompt, user_type)
    st.subheader("📑 Budget Summary")
    st.write(response)

import os
from dotenv import load_dotenv
import streamlit as st
from openai import OpenAI

# -----------------------------
# Load environment variables
# -----------------------------
load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")

# -----------------------------
# Streamlit page settings
# -----------------------------
st.set_page_config(
    page_title="AI Coding Assistant",
    page_icon="💻",
    layout="wide"
)

st.title("💻 AI Coding Assistant")
st.write("Generate code, explain code, and debug code using AI.")

# -----------------------------
# Validate API key
# -----------------------------
if not api_key:
    st.error("OPENAI_API_KEY not found. Please add it to your .env file.")
    st.stop()

# Create OpenAI client
client = OpenAI(api_key=api_key)

# -----------------------------
# Sidebar options
# -----------------------------
st.sidebar.header("Settings")

task = st.sidebar.selectbox(
    "Choose task",
    ["Generate Code", "Explain Code", "Debug Code"]
)

language = st.sidebar.selectbox(
    "Programming Language",
    ["Python", "Java", "C", "C++", "JavaScript"]
)

model_name = st.sidebar.text_input("Model", value="gpt-4.1-mini")

temperature_note = st.sidebar.info(
    "You can change the task and language from here."
)

# -----------------------------
# Session state for history
# -----------------------------
if "history" not in st.session_state:
    st.session_state.history = []

# -----------------------------
# User input areas
# -----------------------------
st.subheader("Enter your request")

user_question = st.text_area(
    "Type your question",
    placeholder="Example: Write a Python program to check whether a number is prime."
)

code_input = st.text_area(
    "Paste code here (for Explain / Debug)",
    height=250,
    placeholder="Paste your code here..."
)

# -----------------------------
# Prompt builder
# -----------------------------
def build_prompt(task_name: str, lang: str, question: str, code: str) -> str:
    if task_name == "Generate Code":
        return f"""
You are an expert coding assistant.

Task:
Generate {lang} code for the user's request.

User request:
{question}

Instructions:
1. Write correct and clean {lang} code.
2. Add comments in the code.
3. After the code, provide a simple explanation.
4. Also provide sample input and sample output if relevant.
"""
    elif task_name == "Explain Code":
        return f"""
You are an expert coding tutor.

Task:
Explain the following {lang} code in simple student-friendly language.

Code:
{code}

Instructions:
1. Explain what the code does.
2. Explain it step by step.
3. Mention important syntax.
4. Mention the expected output if possible.
"""
    elif task_name == "Debug Code":
        return f"""
You are an expert debugging assistant.

Task:
Debug the following {lang} code.

Code:
{code}

User issue:
{question}

Instructions:
1. Find syntax errors and logical errors.
2. Give the corrected code.
3. Explain what was wrong.
4. Explain the fix step by step.
5. Mention expected output if possible.
"""
    return ""

# -----------------------------
# Call OpenAI API
# -----------------------------
def get_ai_response(prompt_text: str) -> str:
    try:
        response = client.responses.create(
            model=model_name,
            input=prompt_text
        )
        return response.output_text
    except Exception as e:
        return f"Error: {str(e)}"

# -----------------------------
# Button action
# -----------------------------
if st.button("Submit"):
    # Validation
    if task == "Generate Code" and not user_question.strip():
        st.warning("Please enter your question.")
    elif task in ["Explain Code", "Debug Code"] and not code_input.strip():
        st.warning("Please paste code.")
    else:
        prompt = build_prompt(task, language, user_question, code_input)

        with st.spinner("Generating response..."):
            result = get_ai_response(prompt)

        st.subheader("Result")
        st.write(result)

        # Save history
        st.session_state.history.append({
            "task": task,
            "language": language,
            "question": user_question,
            "code": code_input,
            "result": result
        })

# -----------------------------
# Show history
# -----------------------------
st.subheader("Previous Requests")

if st.session_state.history:
    for i, item in enumerate(reversed(st.session_state.history), start=1):
        with st.expander(f"{i}. {item['task']} - {item['language']}"):
            st.write(f"**Question:** {item['question']}")
            if item["code"]:
                st.code(item["code"], language=item["language"].lower())
            st.write("**Response:**")
            st.write(item["result"])
else:
    st.info("No history yet.")
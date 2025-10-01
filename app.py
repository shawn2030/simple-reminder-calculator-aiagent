"""
Author: Shounak Desai
Description: A simple ai agent capable of working as a calculator as well as 
setting reminders based on user prompt.
"""

import streamlit as st
import re
import time
from datetime import datetime, timedelta
from openai import OpenAI
from dotenv import load_dotenv
import os
import asyncio
load_dotenv()

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

st.set_page_config(page_title="AI Agent", layout="centered")
st.title("Simple AI Agent with Reminders & Calculator")

# Session state to store reminders
if "reminders" not in st.session_state:
    st.session_state.reminders = []
if "due_tasks" not in st.session_state:
    st.session_state.due_tasks = []

# Function to check if input is a calculator request
def calculator(expression):
    try:
        # Only allow digits and operators
        if not re.match(r"^[0-9+\-*/(). ]+$", expression):
            return "Invalid expression"
        result = eval(expression)
        return result
    except Exception as e:
        return f"Error is: {e}"
    

# Function to add reminder
def add_reminder(task, minutes_from_now):
    remind_time = datetime.now() + timedelta(minutes=minutes_from_now)
    st.session_state.reminders.append((task, remind_time))

    return f"Reminder set for {task} in {minutes_from_now} minutes."


#Function to check reminders
async def check_reminder():
    while True:
        now = datetime.now()
        due = []
        remaining = []
        for task, t in st.session_state.reminders:
            if t <= now:
                due.append(task)
            else:
                remaining.append((task, t))
        st.session_state.reminders = remaining
        if due:
            st.session_state.due_tasks.extend(due)
        await asyncio.sleep(5)  # check every 5s


# Main agent logic
def process_prompt(prompt):
    completion = client.chat.completions.create(
        model = "chatgpt-4o-latest",
        messages = [
            {"role":"system", "content": "You are a rule-based Ai agent, If user asks for math, extract expression. If reminder, extract task and time. Otherwise, answer normally."},
            {"role": "user", "content": prompt}
        ]
    )

    response = completion.choices[0].message.content

    if "calculate" in response.lower():
        expr = response.split("calc:")[-1].strip()
        return f"Result: {calculator(expr)}"
    elif "remind" in response.lower():
        try:
            task_match = re.search(r"reminder: (.+) at (\d+)", response, re.IGNORECASE)
            if task_match:
                task = task_match.group(1)
                minutes = int(task_match.group(2))
                return add_reminder(task, minutes)

        except:
            return "Couldn't set reminder, please try again."
    else:
        return response
    
# UI
user_input = st.text_input("💬 Enter your prompt:", "")

if st.button("Submit"):
    if user_input:
        output = process_prompt(user_input)
        st.write("### 🤖 Agent Response:")
        st.success(output)

# Run reminder checker each refresh
check_reminder()

# Show reminders due
if st.session_state.due_tasks:
    st.warning("🔔 Reminder due: " + ", ".join(st.session_state.due_tasks))





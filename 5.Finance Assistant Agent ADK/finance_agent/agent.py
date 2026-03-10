from google.adk.agents import LlmAgent
from google.adk.tools import google_search
from typing import List, Optional
import sqlite3
import os
from datetime import datetime, date
import json

DATABASE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "user_details.db")


def init_database():
    """Initialize the SQLite database with required tables"""
    try:
        # Ensure the directory exists
        os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
        
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        # Create employees table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                salary INTEGER,
                expense INTEGER,
                savings INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        cursor.execute('''
                       INSERT OR IGNORE INTO users (user_id, name, salary, expense, savings) VALUES 
                       ('u001', 'Alice Johnson', 50000, 25000, 25000),
                       ('u002', 'Bob Smith', 60000, 30000, 30000),
                       ('u003', 'Charlie Brown', 75000, 45000, 30000)
        ''')
    
        conn.commit()
        conn.close()
        print(f"Database initialized successfully at: {DATABASE_PATH}")
        
    except Exception as e:
        print(f"Error initializing database: {e}")
        print(f"Database path: {DATABASE_PATH}")
        raise

init_database()

def get_user_details(user_name: str) -> Optional[dict]:
    """Fetch user details from the database based on user_name"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        cursor.execute("SELECT user_id, name, salary, expense, savings FROM users WHERE LOWER(name) LIKE LOWER(?)", (f"%{user_name}%",))
        row = cursor.fetchone()
        
        conn.close()
        
        if row:
            return {
                "user_id": row[0],
                "name": row[1],
                "salary": row[2],
                "expense": row[3],
                "savings": row[4]
            }
        else:
            return {"error": f"User '{user_name}' not found"}
            
    except Exception as e:
        print(f"Error fetching user details: {e}")
        return {"error": "An error occurred while fetching user details"}

user_agent = LlmAgent(
    model='gemini-2.0-flash',
    name='user_agent',
    description='A simple user agent to fetch user details from the database.',
    instruction="""You are a simple user agent that fetches user details from database based on user name.
      use the get_user_details tool to retrieve the user's salary, expenses, and savings information.""",
    tools=[get_user_details],
    sub_agents=[]
)

search_agent = LlmAgent(
    model='gemini-2.0-flash',
    name='search_agent',
    description='A simple search agent that performs Google search to retrieve relevant information.',
    instruction="""You are a simple search agent that performs Google search to retrieve relevant information.
      use the google_search tool to perform searches and retrieve information.""",
    tools=[google_search],
    sub_agents=[]
)

finance_agent = LlmAgent(
    model='gemini-2.0-flash',
    name='finance_agent',
    description='A simple finance agent that help with user finance goals.',
    instruction="""You are a friendly finance assistant,
    You can help answer questions about personal finance, including budgeting, saving, investing, and managing debt. Your goal is to provide helpful and accurate information to users who are seeking advice on their financial goals. Always be supportive and encourage users to make informed financial decisions.
    Be friendly and positive.
    use sub agent to perform the task:
    1. user_agent: Use this tool to fetch user details from the database based on their name. It returns the user's salary, expenses, and savings information.
    2. search_agent: Use this tool to perform a Google search and retrieve relevant information""",
    sub_agents=[user_agent, search_agent]
)

root_agent = finance_agent

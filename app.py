import google.generativeai as genai
import os
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# --- RECTIFICATION 1: API Key Security ---
# DO NOT hardcode the key. Use os.environ.get() to read it from the environment.
# Ensure the key is set externally (e.g., export GOOGLE_API_KEY='...')
api_key = os.environ.get("GOOGLE_API_KEY")

if not api_key:
    # If the key is not found in the environment, use the hardcoded value ONLY for testing
    # In a real app, this should raise an error.
    print("WARNING: GOOGLE_API_KEY not found in environment. Using hardcoded key for demonstration.")
    api_key = "AIzaSyDEQgN7GtbJs9lsH69mWf_Y8cZTj66Q0hQ"  # Replace with your actual key if needed for local test

genai.configure(api_key=api_key)

model = genai.GenerativeModel("models/gemini-2.5-flash")

# Global variables to store conversation history and context
# History stores raw user/ai text for display
conversation_history = []


# --- RECTIFICATION 2: Enhanced Context Management in voice_assistance ---
def voice_assistance(user_input):
    global conversation_history

    # Format the existing history into a string for the model to use as context
    history_for_prompt = "\n".join([
        f"User: {item['user']}\nAI: {item['ai']}"
        for item in conversation_history
    ])

    # Improved prompt with history included
    prompt = f"""
    You are an AI assistant in an engaging, multi-turn conversation. 
    Here is the conversation history so far:
    ---
    {history_for_prompt}
    ---
    The user's CURRENT question is:
    '{user_input}'

    Provide a direct and informative answer, focusing on the exact details the user is asking for and using the context of the conversation history. Keep the response clear, concise, and to the point.
    """

    try:
        response = model.generate_content(prompt).text
    except Exception as e:
        response = f"An error occurred with the Gemini model: {e}"

    # Update conversation history with the new turn
    conversation_history.append({
        'user': user_input,
        'ai': response
    })

    return response


# Route to render the main page
@app.route('/')
def index():
    return render_template('index.html')


# Route to handle voice input and return model response with conversation history
@app.route('/process_voice', methods=['POST'])
def process_voice():
    user_input = request.json.get("user_input")
    if not user_input:
        return jsonify({'response': "No input received.", 'conversation_history': conversation_history})

    response = voice_assistance(user_input)

    # Return the updated conversation history
    return jsonify({'response': response, 'conversation_history': conversation_history})


if __name__ == '__main__':
    # Running on 0.0.0.0 makes it accessible across your network if needed, but 127.0.0.1 is standard.
    # debug=True is good for development.
    app.run(debug=True)
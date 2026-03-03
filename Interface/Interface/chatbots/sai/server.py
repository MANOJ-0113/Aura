from flask import Flask, render_template, request, jsonify, redirect, url_for, session
import random
import google.generativeai as genai
import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data.json")

with open(DATA_FILE, "r") as f:
    data = json.load(f)
    chatbot_name = list(data.keys())[0]
    API_Key = data[chatbot_name]
    

# Configure the API key for Google Generative AI
genai.configure(api_key=API_Key)

# Create a model instance for generative AI
model = genai.GenerativeModel("gemini-1.5-flash")


# Initialize Flask app
app = Flask(__name__)
app.secret_key = "supersecretkey"  # Required for session management

# Path to store user data
USER_FILE = "users.json"
PROFILE_FILE = "profile.json"

# Load existing users or create a new file if it doesn't exist
def load_users():
    if os.path.exists(USER_FILE):
        with open(USER_FILE, "r") as file:
            try:
                return json.load(file)
            except json.JSONDecodeError:
                return {}  # Return empty dictionary if file is corrupt
    return {}

# Save user data to users.json
def save_users(users):
    with open(USER_FILE, "w") as file:
        json.dump(users, file, indent=4)

# Load profile data
def load_profile():
    if os.path.exists(PROFILE_FILE):
        with open(PROFILE_FILE, "r") as file:
            try:
                return json.load(file)
            except json.JSONDecodeError:
                return {}
    return {}

# Save profile data
def save_profile(profile):
    with open(PROFILE_FILE, "w") as file:
        json.dump(profile, file, indent=4)

@app.route("/")
def home():
    return redirect(url_for("login"))

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.json.get("username", "").strip()
        password = request.json.get("password", "").strip()

        if not username or not password:
            return jsonify({"error": "Username and password are required"}), 400

        users = load_users()

        if username in users:
            return jsonify({"error": "Username already exists"}), 400

        users[username] = password
        save_users(users)

        return jsonify({"message": "Signup successful! Redirecting to login...", "redirect": "/login"}), 200

    return render_template("signup.html", chatbot_name=chatbot_name)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        users = load_users()

        if username in users and users[username] == password:
            session["username"] = username
            return redirect(url_for("dashboard"))
        else:
            return render_template("login.html", error="Invalid username or password!", chatbot_name=chatbot_name)

    return render_template("login.html", chatbot_name=chatbot_name)


@app.route("/dashboard")
def dashboard():
    if "username" not in session:
        return redirect(url_for("login"))
    return render_template("dashboard.html", username=session["username"])

@app.route("/logout")
def logout():
    session.pop("username", None)
    return redirect(url_for("login"))

@app.route("/profile")
def user_profile():
    profile_data = load_profile()
    return render_template("profile.html", user=profile_data)

@app.route("/editprofile", methods=["GET", "POST"])
def editprofile():
    if request.method == "POST":
        profile_data = {
            "name": request.form.get("name"),
            "email": request.form.get("email"),
            "phone": request.form.get("phone"),
            "address": request.form.get("address"),
            "birthday": request.form.get("birthday"),
            "occupation": request.form.get("occupation"),
        }
        save_profile(profile_data)
        return redirect(url_for("user_profile"))

    profile_data = load_profile()
    return render_template("editprofile.html", user=profile_data)

@app.route("/resetpassword", methods=["POST"])
def reset_password():
    username = request.json.get("username", "").strip()
    new_password = request.json.get("new_password", "").strip()

    users = load_users()
    if username not in users:
        return jsonify({"error": "Username does not exist!"}), 404

    users[username] = new_password
    save_users(users)

    return jsonify({"message": "Password reset successful!"}), 200

@app.route("/history")
def history():
    chat_sessions = session.get("chat_history", [])  # Retrieve chat history from session
    return render_template("history.html", chat_sessions=chat_sessions)

@app.route("/settings")
def settings():
    return render_template("setting.html")

@app.route("/chatbot")
def chatbot():
    return render_template("chat.html", chatbot_name=chatbot_name)

@app.route("/forgetpassword")
def forgetpassword():
    return render_template("forgetpassword.html")

@app.route("/ask", methods=["POST"])
def ask():
    user_input = request.json.get("question", "").strip().lower()

    if not user_input:
        return jsonify({"error": "No question provided"}), 400

    if "chat_history" not in session:
        session["chat_history"] = []
    
    if chatbot_name.lower() in user_input.lower():
        predefined_responses = [
        f"Yes, I am {chatbot_name.upper()}! How can I assist you?",
        f"Hello! {chatbot_name.upper()} is here to help.",
        f"You called me? How can I help?",
        f"{chatbot_name.upper()} at your service! What do you need?"
    ]
        response_text = random.choice(predefined_responses)
    else:
        try:
            response = model.generate_content(user_input)
            response_text = response.text
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    
    session["chat_history"].append({"user": user_input, "bot": response_text})
    session.modified = True

    return jsonify({"response": response_text})

if __name__ == "__main__":
    app.run(debug=True)

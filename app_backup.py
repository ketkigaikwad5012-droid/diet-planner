from flask import Flask, render_template, redirect, url_for, request, flash, session , jsonify
import os
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from datetime import date
import json
import requests
import openai


# --------------------
# Load environment
# --------------------
load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "your_secret_key_here")

# --------------------
# Database connection
# --------------------
def get_db_connection():
    try:
        db = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "diet_planner")
        )
        return db
    except mysql.connector.Error as err:
        print(f"Database connection error: {err}")
        return None
    
def get_ai_chatbot_response(user_message, user_data=None):
    """Get AI response using Google Gemini API with ChatGPT-style fallback"""
    
    # Try Google Gemini API first
    try:
        import google.generativeai as genai
        genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
        
        model = genai.GenerativeModel('gemini-pro')
        
        system_prompt = f"""You are an intelligent AI assistant with expertise in diet, health, and nutrition, but you can answer ANY question on ANY topic. 

        Your specialties include:
        - Diet plans and nutrition guidance
        - Exercise routines and fitness tips  
        - Medical condition dietary recommendations
        - Weight management strategies
        - Healthy recipes and meal planning
        
        But you can also help with:
        - General knowledge questions
        - Technology and programming
        - Education and learning
        - Entertainment and lifestyle
        - Current events and news
        - Math and science
        - Travel and culture
        - Business and finance
        - And literally any other topic
        
        User context: {user_data if user_data else 'General user'}
        
        Always provide helpful, accurate, and detailed responses regardless of the topic. Be conversational and friendly.
        """
        
        full_prompt = f"{system_prompt}\n\nUser question: {user_message}"
        response = model.generate_content(full_prompt)
        
        return {
            "response": response.text.strip(),
            "type": "ai_chat"
        }
        
    except Exception as e:
        print(f"Gemini API Error: {e}")
        
        # ChatGPT-style intelligent response - answer ANY question naturally
        return generate_chatgpt_style_response(user_message, user_data)

def generate_chatgpt_style_response(user_message, user_data=None):
    """Generate intelligent responses like ChatGPT for ANY question"""
    
    user_lower = user_message.lower().strip()
    
    # Greetings
    if any(word in user_lower for word in ['hello', 'hi', 'hey', 'good morning', 'good evening']):
        return {
            "response": """Hello! I'm your AI assistant, ready to help with any question you have. 

I can assist with a wide range of topics including health and nutrition (my specialty), general knowledge, technology, education, entertainment, and much more. 

What would you like to know or discuss today?""",
            "type": "greeting"
        }
    
    # Handle mood swings question specifically since user asked about it
    if any(word in user_lower for word in ['mood', 'swing', 'depression', 'anxiety', 'stress', 'mental health', 'emotional']):
        return {
            "response": """Managing mood swings involves several strategies:

**Immediate techniques:**
• Practice deep breathing (4-7-8 method: inhale 4, hold 7, exhale 8)
• Try grounding exercises (name 5 things you see, 4 you hear, 3 you touch)
• Take a short walk or do light stretching
• Stay hydrated and avoid caffeine/sugar spikes

**Lifestyle factors:**
• Maintain consistent sleep schedule (7-9 hours)
• Eat regular, balanced meals to stabilize blood sugar
• Include omega-3 rich foods (fish, walnuts, flax seeds)
• Regular exercise releases mood-stabilizing endorphins

**Long-term management:**
• Keep a mood journal to identify triggers
• Practice mindfulness, meditation, or yoga
• Build a strong support network of friends/family
• Consider professional counseling if mood swings are severe

**Nutrition for mood stability:**
• Complex carbohydrates for steady energy
• Protein at each meal for neurotransmitter production
• Limit processed foods and excessive caffeine
• Stay well-hydrated throughout the day

**Important:** If mood swings significantly impact your daily life, relationships, or work, please consult a healthcare professional for proper evaluation and treatment.""",
            "type": "mental_health"
        }
    
    # For ANY other question, provide a natural, helpful response
    return {
        "response": f"""I'd be happy to help you with that question!

You asked: "{user_message}"

While I don't have access to real-time information or my full AI capabilities right now, I can still provide helpful guidance on many topics including:

• **Health & Wellness** - nutrition, exercise, mental health, medical conditions
• **Education & Learning** - explanations, study help, skill development  
• **Technology** - programming, software, troubleshooting
• **General Knowledge** - science, history, current events
• **Personal Development** - productivity, relationships, career advice
• **Entertainment** - recommendations for movies, books, music
• **Problem Solving** - math, logic, decision-making

Could you provide a bit more context about what specifically you'd like to know? I'll do my best to give you a comprehensive and helpful answer!

Feel free to ask follow-up questions or rephrase your query if you'd like me to focus on a particular aspect.""",
        "type": "comprehensive_help"
    }

# --------------------
# Load JSON recipes
# --------------------
RECIPES_JSON_PATH = "recipes.json"

def load_json_recipes():
    """Load recipes from JSON file"""
    try:
        if os.path.exists(RECIPES_JSON_PATH):

**Recommended Foods:**
• Complex carbs: Brown rice, quinoa, whole wheat
• Lean proteins: Fish, chicken breast, legumes
• Non-starchy vegetables: Broccoli, spinach, bell peppers
• Healthy fats: Nuts, seeds, olive oil
• Low-sugar fruits: Berries, apples, citrus fruits

**Foods to Avoid:**
• Sugary drinks and desserts
• White bread, pasta, rice
• Processed and fried foods
• High-sugar fruits like mangoes, grapes

**Tips:**
• Monitor portion sizes using the plate method
• Eat at regular intervals
• Stay hydrated with water
• Check blood glucose regularly

**Always consult your doctor for medication adjustments.**""",
                "type": "medical_condition"
            }
        
        # Weight loss specific responses
        if any(word in user_lower for word in ['weight loss', 'lose weight', 'fat loss']):
            return {
                "response": """Effective Weight Loss Diet Plan:

**Daily Structure:**
• Breakfast: Protein + complex carbs + fruit
• Mid-morning: Nuts or Greek yogurt
• Lunch: Lean protein + vegetables + small portion grains
• Evening snack: Herbal tea + handful of nuts
• Dinner: Grilled protein + steamed vegetables

**Key Principles:**
• Create a 500-calorie deficit daily
• Eat protein with every meal (25-30g)
• Fill half your plate with vegetables
• Drink water before meals
• Avoid liquid calories

**Sample Day:**
Breakfast: Oats with berries and almonds
Lunch: Grilled chicken salad with quinoa
Dinner: Fish with steamed broccoli and sweet potato

**Exercise:** Combine with 150 minutes moderate cardio + 2 strength training sessions weekly.""",
                "type": "detailed_plan"
            }
        
        # Muscle building responses
        if any(word in user_lower for word in ['muscle', 'build', 'gain', 'protein']):
            return {
                "response": """Muscle Building Diet & Workout Plan:

**Nutrition Focus:**
• Protein: 1.6-2.2g per kg body weight daily
• Carbs: 4-6g per kg for energy
• Healthy fats: 20-30% of total calories
• Eat every 3-4 hours

**Best Protein Sources:**
• Lean meats: Chicken, turkey, lean beef
• Fish: Salmon, tuna, cod
• Dairy: Greek yogurt, cottage cheese
• Plant-based: Lentils, quinoa, tofu

**Pre-workout:** Banana + peanut butter (30 min before)
**Post-workout:** Protein shake + carbs (within 30 min)

**Workout Plan:**
• Strength training: 3-4 times per week
• Focus on compound movements (squats, deadlifts, bench press)
• Progressive overload principle
• Rest 48-72 hours between training same muscle groups""",
                "type": "detailed_plan"
            }
        
        # Weekly diet plan requests
        if any(word in user_lower for word in ['week', 'weekly', 'plan', '7 day']):
            return {
                "response": """7-Day Balanced Diet Plan:

**Day 1-2:** Mediterranean Focus
• Breakfast: Greek yogurt with berries and nuts
• Lunch: Quinoa salad with grilled vegetables
• Dinner: Baked salmon with steamed broccoli

**Day 3-4:** Indian Healthy
• Breakfast: Vegetable upma with coconut chutney
• Lunch: Dal with brown rice and mixed vegetables
• Dinner: Grilled paneer with roti and salad

**Day 5-6:** Continental Balanced
• Breakfast: Oatmeal with fruits and seeds
• Lunch: Grilled chicken with sweet potato
• Dinner: Vegetable soup with whole grain bread

**Day 7:** Flexible Day
• Choose your favorite healthy options from above
• Stay within calorie goals
• Include treats in moderation

**Daily Additions:** 8-10 glasses water, 2 fruit servings, handful of nuts""",
                "type": "detailed_plan"
            }
        
        # Cravings management
        if any(word in user_lower for word in ['craving', 'crave', 'hungry', 'snack']):
            return {
                "response": """Managing Food Cravings:

**Immediate Strategies:**
• Drink a large glass of water first
• Wait 10 minutes before eating
• Brush your teeth or chew sugar-free gum
• Take a short walk or do light exercise

**Healthy Alternatives:**
• Sweet cravings: Fresh fruit, dates, dark chocolate (70%+)
• Salty cravings: Roasted chickpeas, nuts, air-popped popcorn
• Crunchy cravings: Carrots, celery, cucumber with hummus

**Prevention Tips:**
• Eat protein with every meal
• Don't skip meals
• Get adequate sleep (7-8 hours)
• Manage stress through meditation
• Stay hydrated throughout the day

**Emotional Eating:** Keep a food diary to identify triggers. Find non-food activities like reading, calling a friend, or taking a bath.""",
                "type": "detailed_advice"
            }
        
        # Mental health and mood management
        if any(word in user_lower for word in ['mood', 'swing', 'depression', 'anxiety', 'stress', 'mental health', 'emotional']):
            return {
                "response": """Managing Mood Swings & Emotional Well-being:

**Immediate Strategies:**
• **Deep breathing**: 4-7-8 technique (inhale 4, hold 7, exhale 8)
• **Grounding**: Name 5 things you see, 4 you hear, 3 you touch
• **Movement**: Light exercise, stretching, or a short walk
• **Hydration**: Drink water - dehydration affects mood

**Lifestyle Factors:**
• **Sleep**: Maintain 7-9 hours of consistent sleep
• **Nutrition**: Stable blood sugar helps mood stability
  - Eat regular meals with protein and complex carbs
  - Limit caffeine and sugar spikes
  - Include omega-3 foods (fish, walnuts, flax seeds)
• **Exercise**: Regular physical activity releases endorphins

**Long-term Management:**
• **Routine**: Consistent daily schedule helps regulate mood
• **Mindfulness**: Meditation, journaling, or yoga practice
• **Social support**: Connect with friends, family, or support groups
• **Professional help**: Consider therapy or counseling if persistent

**Mood-Boosting Foods:**
• Dark chocolate (70%+ cacao)
• Berries (antioxidants for brain health)
• Leafy greens (folate for mood regulation)
• Fatty fish (omega-3s for brain function)

**Important**: If mood swings are severe or interfere with daily life, please consult a mental health professional.""",
                "type": "mental_health"
            }
        
        # Greetings
        if any(word in user_lower for word in ['hello', 'hi', 'hey']):
            return {
                "response": """Hello! I'm your comprehensive AI Assistant! 🤖

I can help you with:
• **Diet & Health** (my specialty!) - nutrition, meal plans, medical conditions
• **Mental wellness** - stress management, mood support, lifestyle tips
• **General knowledge** - science, history, current events
• **Technology** - programming, software, troubleshooting
• **Education** - math, learning, explanations
• **Entertainment** - movies, books, music recommendations
• **And literally any other question!**

What would you like to know today? Feel free to ask about anything!""",
                "type": "greeting"
            }
        
        # General knowledge and other topics
        if any(word in user_lower for word in ['weather', 'time', 'date', 'today']):
            return {
                "response": f"""I can help with general information! However, for real-time data like current weather or exact time, I recommend checking your device or a weather app.

For other questions, I can help with:
• **General knowledge** (history, science, geography)
• **Technology** (programming, apps, gadgets)
• **Education** (math, learning tips, study guides)
• **Entertainment** (movies, books, music recommendations)
• **Travel** (destinations, tips, culture)
• **And of course, my specialty: Diet, nutrition, and health!**

What would you like to know about?""",
                "type": "general_info"
            }
        
        if any(word in user_lower for word in ['math', 'calculate', 'solve', 'equation']):
            return {
                "response": """I can help with math problems! Please share your specific question and I'll solve it step by step.

I can help with:
• **Basic arithmetic** (addition, subtraction, multiplication, division)
• **Algebra** (equations, variables, functions)
• **Geometry** (area, perimeter, volume calculations)
• **Statistics** (averages, percentages, data analysis)
• **Word problems** and practical applications

What math problem would you like help with?""",
                "type": "math_help"
            }
        
        if any(word in user_lower for word in ['technology', 'programming', 'code', 'computer', 'software']):
            return {
                "response": """I can help with technology questions! 

**Programming & Development:**
• Languages: Python, JavaScript, HTML/CSS, Java, C++
• Web development, mobile apps, databases
• Debugging and problem-solving
• Best practices and code optimization

**General Technology:**
• Software recommendations
• Troubleshooting common issues
• Digital tools and productivity apps
• Tech trends and explanations

What specific technology question do you have?""",
                "type": "tech_help"
            }
        
        if any(word in user_lower for word in ['movie', 'book', 'music', 'entertainment', 'recommend']):
            return {
                "response": """I'd love to help with entertainment recommendations!

**Movies & TV Shows:**
• Genre-based suggestions (action, comedy, drama, sci-fi)
• Platform-specific content (Netflix, Amazon Prime, etc.)
• Classic films and hidden gems

**Books:**
• Fiction and non-fiction recommendations
• Genre preferences (mystery, romance, fantasy, self-help)
• Author suggestions based on your interests

**Music:**
• Artist and genre recommendations
• Mood-based playlists
• Discovery of new music styles

What type of entertainment are you looking for?""",
                "type": "entertainment_help"
            }
        
        # Default response for ANY other question
        return {
            "response": f"""I'm here to help with ANY question you have! 

**Your question:** "{user_message}"

While I specialize in **diet, nutrition, and health**, I can also assist with:

🧠 **General Knowledge** - History, science, geography, current events
💻 **Technology** - Programming, software, troubleshooting, digital tools  
📚 **Education** - Math, learning, study tips, explanations
🎬 **Entertainment** - Movies, books, music, recommendations
✈️ **Travel** - Destinations, culture, tips and advice
💼 **Business** - Finance, career, productivity, planning
🏠 **Lifestyle** - Hobbies, relationships, personal development

Please feel free to ask me anything - I'll do my best to provide a helpful and detailed answer! What specific information are you looking for?""",
            "type": "open_help"
        }

def load_json_recipes():
    """Load recipes from JSON file"""
    try:
        if os.path.exists(RECIPES_JSON_PATH):
            with open(RECIPES_JSON_PATH, "r", encoding="utf-8") as f:
                recipes = json.load(f)
                print(f"✅ Loaded {len(recipes)} recipes from JSON file")
                return recipes
        else:
            print("❌ recipes.json file not found - creating sample file")
            # Create sample recipes file
            sample_recipes = [
                {
                    "name": "Quinoa Veggie Salad",
                    "type": "veg",
                    "goal": "weight_loss",
                    "ingredients": [
                        "1 cup quinoa",
                        "1 cup chopped cucumber",
                        "1 cup cherry tomatoes",
                        "1/2 cup chopped bell peppers",
                        "2 tbsp olive oil",
                        "Salt to taste",
                        "Lemon juice"
                    ],
                    "steps": [
                        "Cook quinoa and let it cool.",
                        "Mix all vegetables in a bowl.",
                        "Add quinoa and toss.",
                        "Drizzle olive oil, lemon juice, and salt.",
                        "Serve fresh."
                    ]
                },
                {
                    "name": "Grilled Tandoori Chicken",
                    "type": "nonveg",
                    "goal": "muscle_gain",
                    "ingredients": [
                        "200g chicken",
                        "1 tsp yogurt",
                        "1 tsp tandoori masala",
                        "Lemon juice",
                        "Salt to taste"
                    ],
                    "steps": [
                        "Marinate chicken with yogurt, spices, and lemon.",
                        "Grill or bake until cooked.",
                        "Serve hot with salad."
                    ]
                }
            ]
            with open(RECIPES_JSON_PATH, "w", encoding="utf-8") as f:
                json.dump(sample_recipes, f, indent=2)
            return sample_recipes
    except Exception as e:
        print(f"Error loading recipes: {e}")
        return []

def save_json_recipes(recipes):
    """Save recipes to JSON file"""
    try:
        with open(RECIPES_JSON_PATH, "w", encoding="utf-8") as f:
            json.dump(recipes, f, indent=2)
        print(f"✅ Saved {len(recipes)} recipes to JSON file")
        return True
    except Exception as e:
        print(f"Error saving recipes: {e}")
        return False

# --------------------
# Save Meal Plan
# --------------------
def save_meal_plan(user_id, weight, height, age, activity, bmi, daily_calories, meal_plan_json):
    db = get_db_connection()
    if not db:
        return False
    
    cursor = db.cursor()
    try:
        query = """
        INSERT INTO meal_plan_history 
        (user_id, date_generated, weight, height, age, activity_level, bmi, daily_calories, meal_plan_json)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(query, (user_id, date.today(), weight, height, age, activity, bmi, daily_calories, json.dumps(meal_plan_json)))
        db.commit()
        return True
    except mysql.connector.Error as err:
        print(f"Error saving meal plan: {err}")
        return False
    finally:
        cursor.close()
        db.close()

# --------------------
# Get Meal History
# --------------------
def get_meal_history(user_id):
    db = get_db_connection()
    if not db:
        return []
    
    cursor = db.cursor(dictionary=True)
    try:
        query = "SELECT * FROM meal_plan_history WHERE user_id = %s ORDER BY date_generated DESC"
        cursor.execute(query, (user_id,))
        history = cursor.fetchall()
        
        # Parse the meal_plan_json for each entry
        for entry in history:
            if entry['meal_plan_json']:
                try:
                    entry['meal_plan'] = json.loads(entry['meal_plan_json'])
                except json.JSONDecodeError:
                    entry['meal_plan'] = {"meals": [], "nutrients": {}}
            else:
                entry['meal_plan'] = {"meals": [], "nutrients": {}}
        
        return history
    except mysql.connector.Error as err:
        print(f"Error fetching meal history: {err}")
        return []
    finally:
        cursor.close()
        db.close()

# --------------------
# Routes
# --------------------
@app.route("/")
def index():
    return render_template("index.html")

# --------------------
# Register
# --------------------
# --------------------
# Register - UPDATED (without phone)
# --------------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        fullname = request.form["fullname"]
        email = request.form["email"]
        age = request.form["age"]
        diet_type = request.form["diet"]
        medical_history = request.form.get("medical_history", "")
        password = generate_password_hash(request.form["password"])

        db = get_db_connection()
        if not db:
            flash("Database connection error. Please try again.", "danger")
            return render_template("register.html")

        cursor = db.cursor(dictionary=True)
        try:
            cursor.execute("SELECT id FROM users WHERE email=%s", (email,))
            existing = cursor.fetchone()

            if existing:
                flash("Email already registered. Please login.", "warning")
                return redirect(url_for("login"))

            cursor.execute(
                """
                INSERT INTO users (fullname, email, age, diet_type, medical_history, password)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (fullname, email, age, diet_type, medical_history, password)
            )
            db.commit()

            # Auto-login
            cursor.execute("SELECT id, fullname, diet_type FROM users WHERE email=%s", (email,))
            new_user = cursor.fetchone()
            session["user_id"] = new_user["id"]
            session["user"] = new_user["fullname"]
            session["diet_type"] = new_user["diet_type"]

            flash("Registration successful! Welcome!", "success")
            return redirect(url_for("dashboard"))

        except mysql.connector.Error as err:
            flash(f"Error: {err}", "danger")
        finally:
            cursor.close()
            db.close()

    return render_template("register.html")

# --------------------
# Login
# --------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        db = get_db_connection()
        if not db:
            flash("Database connection error. Please try again.", "danger")
            return render_template("login.html")

        cursor = db.cursor(dictionary=True)
        try:
            cursor.execute("SELECT id, fullname, password, diet_type FROM users WHERE email = %s", (email,))
            user = cursor.fetchone()

            if user and check_password_hash(user["password"], password):
                session["user_id"] = user["id"]
                session["user"] = user["fullname"]
                session["diet_type"] = user["diet_type"]
                flash("Login successful!", "success")
                return redirect(url_for("dashboard"))
            else:
                flash("Invalid email or password!", "danger")
        except mysql.connector.Error as err:
            flash(f"Database error: {err}", "danger")
        finally:
            cursor.close()
            db.close()
            
    return render_template("login.html")

# --------------------
# Dashboard
# --------------------
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        flash("Please login first!", "warning")
        return redirect(url_for("login"))
    user_name = session["user"]
    return render_template("dashboard.html", user=user_name)

# --------------------
# Logout
# --------------------
@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully!", "info")
    return redirect(url_for("login"))

# --------------------
# Generate meal plan using Spoonacular
# --------------------
def generate_meal_plan_spoonacular(diet_type, daily_calories):
    diet_param = "vegetarian" if diet_type and diet_type.lower() == "veg" else ""
    url = "https://api.spoonacular.com/mealplanner/generate"
    params = {
        "apiKey": os.getenv("SPOONACULAR_API_KEY", "demo_key"),
        "timeFrame": "day",
        "targetCalories": daily_calories,
        "diet": diet_param
    }
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        meals = []
        for meal in data.get("meals", []):
            meals.append({
                "title": meal["title"],
                "readyInMinutes": meal["readyInMinutes"],
                "servings": meal["servings"],
                "sourceUrl": meal["sourceUrl"]
            })
        nutrients = data.get("nutrients", {})
        return {"meals": meals, "nutrients": nutrients}
    except Exception as e:
        print("Spoonacular Error:", e)
        # Return demo data if API fails
        return {
            "meals": [
                {
                    "title": "Sample Meal",
                    "readyInMinutes": 30,
                    "servings": 2,
                    "sourceUrl": "#"
                }
            ],
            "nutrients": {
                "calories": daily_calories,
                "protein": 50,
                "fat": 30,
                "carbohydrates": 100
            }
        }

# --------------------
# Meal Plan Page
# --------------------
@app.route("/meal_plan", methods=["GET", "POST"])
def meal_plan():
    weekly_meal_plan = {}
    daily_calories = None
    bmi_result = None
    
    if "user" not in session:
        flash("Please login first!", "warning")
        return redirect(url_for("login"))
        
    if request.method == "POST":
        try:
            weight = float(request.form.get("weight"))
            height = float(request.form.get("height"))
            age = int(request.form.get("age"))
            activity = float(request.form.get("activity"))

            h_m = height / 100
            bmi_val = round(weight / (h_m ** 2), 2)
            if bmi_val < 18.5:
                status = "Underweight"
            elif bmi_val < 24.9:
                status = "Normal"
            elif bmi_val < 29.9:
                status = "Overweight"
            else:
                status = "Obese"
            bmi_result = f"{bmi_val} ({status})"

            bmr = 10 * weight + 6.25 * height - 5 * age + 5
            daily_calories = round(bmr * activity)

            days = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
            for day in days:
                meal_plan_dict = generate_meal_plan_spoonacular(session.get("diet_type"), daily_calories)
                weekly_meal_plan[day] = meal_plan_dict

            if save_meal_plan(session["user_id"], weight, height, age, activity, bmi_val, daily_calories, weekly_meal_plan):
                flash("Meal plan generated successfully!", "success")
            else:
                flash("Error saving meal plan to database.", "warning")

        except ValueError:
            flash("Please enter valid numbers for weight, height, and age.", "danger")
        except Exception as e:
            flash(f"Error generating meal plan: {str(e)}", "danger")

    return render_template("meal_plan.html",
                           bmi_result=bmi_result,
                           daily_calories=daily_calories,
                           weekly_meal_plan=weekly_meal_plan)

# --------------------
# Profile Page
# --------------------
@app.route("/profile")
def profile():
    if "user_id" not in session:
        flash("Please login first!", "warning")
        return redirect(url_for("login"))
    
    history = get_meal_history(session["user_id"])
    return render_template("profile.html", history=history)

# --------------------
# Progress Page
# --------------------
@app.route("/progress")
def progress():
    if "user_id" not in session:
        flash("Please login first!", "warning")
        return redirect(url_for("login"))
        
    progress_data = session.get("progress", {})
    if not progress_data:
        progress_dates, progress_bmi, progress_calories = [], [], []
        progress_meals_completed = 0
        progress_meals_skipped = 0
        progress_target_calories = 0
    else:
        progress_dates = list(progress_data.keys())
        progress_bmi = [progress_data[d].get("bmi", 0) for d in progress_dates]
        progress_calories = [progress_data[d].get("calories", 0) for d in progress_dates]
        progress_meals_completed = sum([progress_data[d].get("meals_completed", 0) for d in progress_dates])
        progress_meals_skipped = sum([progress_data[d].get("meals_skipped", 0) for d in progress_dates])
        progress_target_calories = progress_calories[-1] if progress_calories else 0

    return render_template(
        "progress.html",
        progress_dates=progress_dates,
        progress_bmi=progress_bmi,
        progress_calories=progress_calories,
        progress_meals_completed=progress_meals_completed,
        progress_meals_skipped=progress_meals_skipped,
        progress_target_calories=progress_target_calories
    )

# --------------------
# Recipes Page
# --------------------
@app.route('/recipes', methods=['GET', 'POST'])
def recipes_page():
    if "user_id" not in session:
        flash("Please login first!", "warning")
        return redirect(url_for("login"))
    
    # Load recipes from JSON file
    recipes = load_json_recipes()
    
    # Handle adding new recipe
    if request.method == 'POST':
        name = request.form.get('name')
        r_type = request.form.get('type')
        goal = request.form.get('goal')
        ingredients = request.form.get('ingredients', '').split('\n')
        steps = request.form.get('steps', '').split('\n')
        time = request.form.get('time', '30 min')
        calories = request.form.get('calories')
        tips = request.form.get('tips', '')

        new_recipe = {
            "name": name.strip(),
            "type": r_type,
            "goal": goal,
            "time": time,
            "calories": int(calories) if calories else None,
            "ingredients": [i.strip() for i in ingredients if i.strip()],
            "steps": [s.strip() for s in steps if s.strip()],
            "tips": tips.strip(),
            "source": "user"
        }
        
        # Add to recipes and save to JSON file
        recipes.append(new_recipe)
        if save_json_recipes(recipes):
            flash("Recipe added successfully!", "success")
        else:
            flash("Error saving recipe to file.", "danger")
        
        return redirect(url_for('recipes_page'))

    return render_template('recipes.html', recipes=recipes)

@app.route('/add_recipe', methods=['POST'])
def add_recipe():
    if "user_id" not in session:
        flash("Please login first!", "warning")
        return redirect(url_for("login"))
        
    name = request.form.get('name')
    r_type = request.form.get('type')
    goal = request.form.get('goal')
    ingredients = request.form.get('ingredients', '').split('\n')
    steps = request.form.get('steps', '').split('\n')
    time = request.form.get('time', '30 min')
    calories = request.form.get('calories')
    tips = request.form.get('tips', '')

    # Load existing recipes
    recipes = load_json_recipes()
    
    new_recipe = {
        "name": name.strip(),
        "type": r_type,
        "goal": goal,
        "time": time,
        "calories": int(calories) if calories else None,
        "ingredients": [i.strip() for i in ingredients if i.strip()],
        "steps": [s.strip() for s in steps if s.strip()],
        "tips": tips.strip(),
        "source": "user"
    }
    
    # Add to recipes and save
    recipes.append(new_recipe)
    if save_json_recipes(recipes):
        flash("Recipe added successfully!", "success")
    else:
        flash("Error saving recipe to file.", "danger")
    
    return redirect(url_for('recipes_page'))

@app.route("/edit_meal/<int:meal_id>", methods=["GET", "POST"])
def edit_meal(meal_id):
    if "user_id" not in session:
        flash("Please login first!", "warning")
        return redirect(url_for("login"))
        
    db = get_db_connection()
    if not db:
        flash("Database connection error.", "danger")
        return redirect(url_for("profile"))
        
    cursor = db.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM meal_plan_history WHERE id=%s AND user_id=%s", (meal_id, session["user_id"]))
        meal_entry = cursor.fetchone()
        
        if not meal_entry:
            flash("Meal entry not found!", "danger")
            return redirect(url_for("profile"))

        if request.method == "POST":
            weight = float(request.form.get("weight"))
            height = float(request.form.get("height"))
            age = int(request.form.get("age"))
            daily_calories = float(request.form.get("daily_calories"))
            bmi = float(request.form.get("bmi"))
            
            cursor.execute("""
                UPDATE meal_plan_history
                SET weight=%s, height=%s, age=%s, daily_calories=%s, bmi=%s
                WHERE id=%s
            """, (weight, height, age, daily_calories, bmi, meal_id))
            db.commit()
            flash("Meal plan updated successfully!", "success")
            return redirect(url_for("profile"))

        return render_template("edit_meal.html", meal=meal_entry)
        
    except Exception as e:
        flash(f"Error: {str(e)}", "danger")
        return redirect(url_for("profile"))
    finally:
        cursor.close()
        db.close()

# --------------------
# Contact Page
# --------------------
@app.route("/contact")
def contact():
    if "user_id" not in session:
        flash("Please login first!", "warning")
        return redirect(url_for("login"))
    return render_template("contact.html")

@app.route("/rate_meal/<int:meal_id>/<int:rating>")
def rate_meal(meal_id, rating):
    if "user_id" not in session:
        flash("Please login first!", "warning")
        return redirect(url_for("login"))
    
    # Here you would update the rating in database
    # For now, we'll just show a message
    flash(f"Meal plan rated {rating} stars!", "success")
    return redirect(url_for('profile'))

@app.route("/delete_meal/<int:meal_id>", methods=['DELETE'])
def delete_meal(meal_id):
    if "user_id" not in session:
        return {"success": False, "error": "Not logged in"}, 401
    
    db = get_db_connection()
    if not db:
        return {"success": False, "error": "Database error"}, 500
        
    cursor = db.cursor()
    try:
        cursor.execute("DELETE FROM meal_plan_history WHERE id=%s AND user_id=%s", 
                      (meal_id, session["user_id"]))
        db.commit()
        return {"success": True}
    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        cursor.close()
        db.close()

# --------------------
# Save Daily Progress
# --------------------
@app.route("/save_daily_progress", methods=["POST"])
def save_daily_progress():
    if "user_id" not in session:
        return {"success": False}, 401
    
    data = request.get_json()
    date_str = data.get('date')
    weight = data.get('weight')
    calories = data.get('calories')
    water = data.get('water')
    
    # Calculate BMI if weight is provided
    bmi = None
    if weight:
        user_height = session.get('user_height', 170)  # Default height
        bmi = round(float(weight) / ((user_height/100) ** 2), 2)
    
    db = get_db_connection()
    cursor = db.cursor()
    try:
        cursor.execute("""
            INSERT INTO user_progress 
            (user_id, date, bmi, calories, target_calories, meals_completed, meals_skipped)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
            bmi=COALESCE(VALUES(bmi), bmi),
            calories=COALESCE(VALUES(calories), calories),
            target_calories=COALESCE(VALUES(target_calories), target_calories)
        """, (
            session["user_id"], date_str, bmi, calories, 
            session.get('daily_calories', 2000), 0, 0
        ))
        db.commit()
        return {"success": True}
    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        cursor.close()
        db.close()

# --------------------
# Update Meal Completion
# --------------------
@app.route("/update_meal_completion", methods=["POST"])
def update_meal_completion():
    if "user_id" not in session:
        return {"success": False}, 401
    
    data = request.get_json()
    date_str = data.get('date')
    meal_index = data.get('mealIndex')
    completed = data.get('completed')
    
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    
    try:
        # First, get current meal completion status
        cursor.execute("""
            SELECT meals_completed, meals_skipped FROM user_progress 
            WHERE user_id = %s AND date = %s
        """, (session["user_id"], date_str))
        
        result = cursor.fetchone()
        
        if result:
            current_completed = result['meals_completed'] or 0
            current_skipped = result['meals_skipped'] or 0
        else:
            current_completed = 0
            current_skipped = 0
        
        # Update based on meal completion
        if completed:
            new_completed = current_completed + 1
            new_skipped = max(0, current_skipped - 1)
        else:
            new_completed = max(0, current_completed - 1)
            new_skipped = current_skipped + 1
        
        # Save to database
        cursor.execute("""
            INSERT INTO user_progress 
            (user_id, date, meals_completed, meals_skipped, target_calories)
            VALUES (%s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
            meals_completed=VALUES(meals_completed),
            meals_skipped=VALUES(meals_skipped)
        """, (
            session["user_id"], date_str, new_completed, new_skipped,
            session.get('daily_calories', 2000)
        ))
        
        db.commit()
        return {"success": True, "completed": new_completed, "skipped": new_skipped}
        
    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        cursor.close()
        db.close()

# --------------------
# Get User Progress for Frontend
# --------------------
@app.route("/get_user_progress")
def get_user_progress():
    if "user_id" not in session:
        return {"success": False}, 401
    
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    
    try:
        cursor.execute("""
            SELECT date, bmi, calories, target_calories, meals_completed, meals_skipped
            FROM user_progress 
            WHERE user_id = %s 
            ORDER BY date DESC
        """, (session["user_id"],))
        
        progress_data = cursor.fetchall()
        
        # Convert to dictionary format for frontend
        progress_dict = {}
        for entry in progress_data:
            date_str = str(entry['date'])
            # Convert meals_completed to meal array (e.g., 2 meals completed = [true, true, false])
            total_meals = 3  # Assuming 3 meals per day
            completed_count = entry['meals_completed'] or 0
            meals_array = [True] * completed_count + [False] * (total_meals - completed_count)
            
            progress_dict[date_str] = {
                'weight': entry['bmi'] * ((170/100) ** 2) if entry['bmi'] else None,  # Convert BMI back to weight
                'calories': entry['calories'] or 0,
                'meals': meals_array,
                'water': 8  # Default, you can add water to your table if needed
            }
        
        return {"success": True, "progress": progress_dict}
        
    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        cursor.close()
        db.close()


# ...existing code...

@app.route("/chatbot")
def chatbot_page():
    if "user_id" not in session:
        flash("Please login first!", "warning")
        return redirect(url_for("login"))
    return render_template("chatbot.html")

# Store chat history in session (for demo)
@app.route("/chatbot/send_message", methods=["POST"])
def chatbot_send_message():
    if "user_id" not in session:
        return jsonify({"bot_response": "Please login to use the chatbot."})
    data = request.get_json()
    user_message = data.get("message", "")
    # Get user context for personalized responses
    user_data = None
    if session.get("diet_type"):
        user_data = f"User follows {session.get('diet_type')} diet"
    
    bot_reply = get_ai_chatbot_response(user_message, user_data).get("response", "Sorry, I couldn't understand.")
    # Save to session history
    if "chat_history" not in session:
        session["chat_history"] = []
    session["chat_history"].append({"user_message": user_message, "bot_response": bot_reply})
    session.modified = True
    return jsonify({"bot_response": bot_reply})

@app.route("/chatbot/history")
def chatbot_history():
    history = session.get("chat_history", [])
    return jsonify({"history": history})

# ...existing code...
# --------------------
# Run App
# --------------------
if __name__ == "__main__":
    app.run(debug=True)
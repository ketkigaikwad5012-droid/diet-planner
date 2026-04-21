from flask import Flask, render_template, redirect, url_for, request, flash, session , jsonify
import os
import mysql.connector  # Back to MySQL as requested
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
# Constants
RECIPES_JSON_PATH = os.path.join(os.path.dirname(__file__), "recipes.json")

# --------------------
# Database connection (MySQL as requested)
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

    # Convert to lowercase for easier matching
    user_lower = user_message.lower().strip()

    # PCOD/PCOS specific responses
    if any(word in user_lower for word in ['pcod', 'pcos', 'polycystic']):
        return {
            "response": """For PCOD/PCOS management, follow these dietary guidelines:

**Foods to Include:**
• Low glycemic index foods (quinoa, brown rice, oats)
• Lean proteins (fish, chicken, legumes, tofu)
• Anti-inflammatory foods (berries, leafy greens, nuts)
• Healthy fats (avocado, olive oil, seeds)
• Fiber-rich vegetables and fruits

**Foods to Limit:**
• Refined sugars and processed foods
• White bread, pasta, and refined grains
• Fried and high-fat foods
• Excessive dairy products

**Meal Timing:** Eat smaller, frequent meals every 3-4 hours to maintain stable blood sugar levels.

**Important:** Consult with a gynecologist and nutritionist for personalized treatment.""",
            "type": "medical_condition"
        }

    # Diabetes specific responses
    if any(word in user_lower for word in ['diabetes', 'diabetic', 'blood sugar']):
        return {
            "response": """Diabetes Diet Management:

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

    # Greetings
    if any(word in user_lower for word in ['hello', 'hi', 'hey']):
        return {
            "response": """Hello! I'm your comprehensive Diet Assistant! 🥗

I can help you with:
• **Personalized diet plans** for weight loss, muscle gain, or maintenance
• **Medical condition diets** (PCOD, diabetes, thyroid, etc.)
• **Weekly meal planning** with detailed recipes
• **Nutrition guidance** and macro calculations  
• **Exercise routines** tailored to your goals
• **Craving management** and healthy alternatives

What specific health or nutrition goal would you like to work on today? Feel free to ask detailed questions!""",
            "type": "greeting"
        }

    # Default comprehensive response for ANY other question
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
        "type": "comprehensive_help"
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

def save_meal_plan(user_id, weight, height, age, activity, bmi, daily_calories, meal_plan_json):
    db = get_db_connection()
    if not db:
        return False

    cursor = db.cursor(dictionary=True)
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

def fetch_progress_rows(user_id):
    db = get_db_connection()
    if not db:
        return None

    cursor = db.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT date, bmi, calories, target_calories, meals_completed, meals_skipped
            FROM user_progress
            WHERE user_id = %s
            ORDER BY date DESC
            LIMIT 30
            """,
            (user_id,),
        )
        return cursor.fetchall()
    except mysql.connector.Error as err:
        print(f"Error loading progress data: {err}")
        return None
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
# Generate meal plan using Spoonacular API
# --------------------
def generate_meal_plan_spoonacular(diet_type, daily_calories, health_conditions=None, bmi_category="normal", offset=0):
    """Generate Indian meal plan using Spoonacular API with personalized recommendations"""
    # Map diet types to Spoonacular parameters
    diet_param = ""
    if diet_type and diet_type.lower() == "non-veg":
        diet_param = ""  # No restriction for non-veg
    elif diet_type and diet_type.lower() == "veg":
        diet_param = "vegetarian"
    elif diet_type and diet_type.lower() == "vegan":
        diet_param = "vegan"

    # Add health-based exclusions
    exclude_ingredients = []
    if health_conditions:
        conditions = [c.strip().lower() for c in health_conditions.split(',')]

        # Common health condition exclusions
        if any('diabetes' in c for c in conditions):
            exclude_ingredients.extend(['sugar', 'honey', 'syrup'])
        if any('hypertension' in c or 'blood pressure' in c for c in conditions):
            exclude_ingredients.extend(['salt', 'sodium', 'processed foods'])
        if any('cholesterol' in c or 'heart' in c for c in conditions):
            exclude_ingredients.extend(['butter', 'cream', 'fried foods'])
        if any('gluten' in c for c in conditions):
            exclude_ingredients.extend(['wheat', 'flour', 'bread', 'pasta'])
        if any('lactose' in c or 'dairy' in c for c in conditions):
            exclude_ingredients.extend(['milk', 'cheese', 'yogurt', 'cream'])

    url = "https://api.spoonacular.com/recipes/complexSearch"
    params = {
        "apiKey": os.getenv("SPOONACULAR_API_KEY", "demo_key"),
        "cuisine": "indian",  # Filter for Indian cuisine
        "type": "main course",  # Focus on main dishes
        "number": 21,  # Build a larger pool so weekday plans can vary
        "offset": offset,
        "addRecipeNutrition": True,
        "maxReadyTime": 45,  # Keep cooking time reasonable
        "diet": diet_param,
        "excludeIngredients": ",".join(exclude_ingredients) if exclude_ingredients else None
    }

    # Remove None values from params
    params = {k: v for k, v in params.items() if v is not None}

    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()

        meals = []
        if data.get("results"):
            for recipe in data.get("results", []):
                meals.append({
                    "title": recipe["title"],
                    "readyInMinutes": recipe.get("readyInMinutes", 30),
                    "servings": recipe.get("servings", 2),
                    "sourceUrl": recipe.get("sourceUrl", "#"),
                    "id": recipe["id"],
                    "image": recipe.get("image", ""),
                    "type": recipe.get("type", "main course")
                })

        # If we got fewer meals than expected, use the fallback generator for this day.
        if len(meals) < 3:
            print(f"Only got {len(meals)} meals from API, using fallback for remaining")
            return generate_fallback_meal_plan(diet_type, daily_calories, health_conditions, bmi_category, offset=offset)

        selected_meals = select_meals_for_day(meals, offset)

        return {
            "meals": selected_meals,
            "nutrients": {
                "calories": daily_calories,
                "protein": int(daily_calories * 0.25 / 4),
                "fat": int(daily_calories * 0.3 / 9),
                "carbohydrates": int(daily_calories * 0.45 / 4)
            }
        }

    except Exception as e:
        print(f"Spoonacular API Error: {e}")
        # Return fallback meal plan when API fails, including BMI category
        return generate_fallback_meal_plan(diet_type, daily_calories, health_conditions, bmi_category, offset=offset)

def select_meals_for_day(meals, offset=0):
    """Pick a distinct 3-meal combination for a specific day."""
    normalized_meals = []
    seen_titles = set()

    for meal in meals:
        title = (meal.get("title") or "").strip()
        if not title:
            continue
        key = title.lower()
        if key in seen_titles:
            continue
        seen_titles.add(key)
        normalized_meals.append({**meal, "type": meal.get("type", "main course")})

    if not normalized_meals:
        normalized_meals = [
            {
                "title": "Basic Indian Meal",
                "readyInMinutes": 30,
                "servings": 2,
                "sourceUrl": "#",
                "id": 0,
                "image": "",
                "type": "main course",
            }
        ]

    selected_meals = []
    start_index = offset % len(normalized_meals)
    step = 2 if len(normalized_meals) > 3 else 1
    index = start_index
    attempts = 0

    while len(selected_meals) < min(3, len(normalized_meals)) and attempts < len(normalized_meals) * 2:
        candidate = normalized_meals[index % len(normalized_meals)]
        if candidate not in selected_meals:
            selected_meals.append(candidate)
        index += step
        attempts += 1

    for candidate in normalized_meals:
        if len(selected_meals) >= 3:
            break
        if candidate not in selected_meals:
            selected_meals.append(candidate)

    while len(selected_meals) < 3:
        selected_meals.append({
            "title": f"Basic Indian Meal {offset + len(selected_meals) + 1}",
            "readyInMinutes": 30,
            "servings": 2,
            "sourceUrl": "#",
            "id": 0,
            "image": "",
            "type": "main course"
        })

    return selected_meals[:3]
# Generate fallback meal plan when API fails
# --------------------
def generate_fallback_meal_plan(diet_type, daily_calories, health_conditions=None, bmi_category="normal", offset=0):
    """Generate fallback Indian meal plan based on diet type, health conditions, and BMI category"""
    # Base Indian meals for different diet types
    fallback_meals = {
        "veg": [
            {"title": "Dal Tadka with Jeera Rice", "readyInMinutes": 30, "servings": 2, "sourceUrl": "#"},
            {"title": "Vegetable Biryani", "readyInMinutes": 45, "servings": 2, "sourceUrl": "#"},
            {"title": "Palak Paneer with Roti", "readyInMinutes": 25, "servings": 2, "sourceUrl": "#"},
            {"title": "Chana Masala with Bhature", "readyInMinutes": 35, "servings": 2, "sourceUrl": "#"},
            {"title": "Baingan Bharta with Paratha", "readyInMinutes": 30, "servings": 2, "sourceUrl": "#"}
        ],
        "non-veg": [
            {"title": "Butter Chicken with Naan", "readyInMinutes": 40, "servings": 2, "sourceUrl": "#"},
            {"title": "Chicken Biryani", "readyInMinutes": 45, "servings": 2, "sourceUrl": "#"},
            {"title": "Fish Curry with Rice", "readyInMinutes": 30, "servings": 2, "sourceUrl": "#"},
            {"title": "Mutton Rogan Josh", "readyInMinutes": 50, "servings": 2, "sourceUrl": "#"},
            {"title": "Prawn Masala with Appam", "readyInMinutes": 35, "servings": 2, "sourceUrl": "#"}
        ],
        "vegan": [
            {"title": "Chana Masala with Jeera Rice", "readyInMinutes": 30, "servings": 2, "sourceUrl": "#"},
            {"title": "Vegetable Pulao", "readyInMinutes": 25, "servings": 2, "sourceUrl": "#"},
            {"title": "Aloo Gobi with Roti", "readyInMinutes": 25, "servings": 2, "sourceUrl": "#"},
            {"title": "Dal Fry with Rice", "readyInMinutes": 30, "servings": 2, "sourceUrl": "#"},
            {"title": "Bhindi Masala with Paratha", "readyInMinutes": 25, "servings": 2, "sourceUrl": "#"}
        ]
    }

    # Get appropriate meals for diet type
    meals = fallback_meals.get(diet_type.lower() if diet_type else "veg", fallback_meals["veg"])

    # BMI-based meal adjustments
    if bmi_category == "underweight":
        # For underweight: Add more calorie-dense meals
        meals.extend([
            {"title": "Malai Kofta with Naan", "readyInMinutes": 40, "servings": 2, "sourceUrl": "#"},
            {"title": "Paneer Butter Masala", "readyInMinutes": 35, "servings": 2, "sourceUrl": "#"}
        ])
    elif bmi_category in ["overweight", "obese"]:
        # For overweight/obese: Prioritize lighter, vegetable-based meals
        # Filter to keep only lighter meals, but ensure we don't eliminate all meals
        lighter_meals = [m for m in meals if any(veg in m["title"].lower() for veg in ["dal", "vegetable", "chana", "aloo", "bhindi", "palak", "baingan"])]
        if lighter_meals:
            meals = lighter_meals
        # If no lighter meals found, keep original meals but reduce portions
        # This ensures we always have meals to choose from

    # Filter based on health conditions if provided
    if health_conditions:
        conditions = [c.strip().lower() for c in health_conditions.split(',')]

        # Avoid high-sodium meals for hypertension
        if any('hypertension' in c or 'blood pressure' in c for c in conditions):
            meals = [m for m in meals if "masala" not in m["title"].lower() and "curry" not in m["title"].lower()]

        # Avoid high-carb meals for diabetes
        if any('diabetes' in c for c in conditions):
            meals = [m for m in meals if "rice" not in m["title"].lower() and "biryani" not in m["title"].lower()]

    selected_meals = select_meals_for_day(meals, offset)

    # Adjust nutrients based on BMI category
    base_calories = daily_calories
    if bmi_category == "underweight":
        # Increase calories for weight gain
        adjusted_calories = int(base_calories * 1.2)
    elif bmi_category in ["overweight", "obese"]:
        # Reduce calories for weight loss
        if bmi_category == "overweight":
            adjusted_calories = int(base_calories * 0.85)
        else:  # obese
            adjusted_calories = int(base_calories * 0.8)
    else:
        adjusted_calories = base_calories

    return {
        "meals": selected_meals,
        "nutrients": {
            "calories": adjusted_calories,
            "protein": int(adjusted_calories * 0.25 / 4),  # Approximate
            "fat": int(adjusted_calories * 0.3 / 9),
            "carbohydrates": int(adjusted_calories * 0.45 / 4)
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
            health_conditions = request.form.get("health_conditions", "").strip()

            h_m = height / 100
            bmi_val = round(weight / (h_m ** 2), 2)
            if bmi_val < 18.5:
                status = "Underweight"
                calorie_multiplier = 1.2
                bmi_category = "underweight"
            elif bmi_val < 24.9:
                status = "Normal"
                calorie_multiplier = 1.0
                bmi_category = "normal"
            elif bmi_val < 29.9:
                status = "Overweight"
                calorie_multiplier = 0.85
                bmi_category = "overweight"
            else:
                status = "Obese"
                calorie_multiplier = 0.8
                bmi_category = "obese"
            # Calculate daily calories using Mifflin-St Jeor Equation
            # For men: BMR = 10 * weight(kg) + 6.25 * height(cm) - 5 * age + 5
            # For women: BMR = 10 * weight(kg) + 6.25 * height(cm) - 5 * age - 161
            # Then multiply by activity factor

            # Assume male for calculation (can be improved by adding gender field)
            bmr = 10 * weight + 6.25 * height - 5 * age + 5

            # Activity level multipliers
            activity_multipliers = {
                1.2: 1.2,  # Sedentary (little/no exercise)
                1.375: 1.375,  # Light exercise (1-3 days/week)
                1.55: 1.55,   # Moderate exercise (3-5 days/week)
                1.725: 1.725, # Active (6-7 days/week)
                1.9: 1.9      # Very active (physical job + exercise)
            }

            activity_multiplier = activity_multipliers.get(activity, 1.55)  # Default to moderate
            daily_calories = int(bmr * activity_multiplier)

            # Save BMI data to database
            db = get_db_connection()
            cursor = db.cursor()
            try:
                cursor.execute("""
                    UPDATE users
                    SET bmi = %s, bmi_category = %s, height = %s, weight = %s, age = %s, daily_calories = %s
                    WHERE id = %s
                """, (bmi_val, bmi_category, height, weight, age, daily_calories, session["user_id"]))
                db.commit()
                print(f"Saved BMI data for user {session['user_id']}: BMI={bmi_val}, Category={bmi_category}")
            except Exception as e:
                print(f"Error saving BMI data: {e}")
            finally:
                cursor.close()
                db.close()

            days = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
            for idx, day in enumerate(days):
                try:
                    meal_plan_dict = generate_meal_plan_spoonacular(session.get("diet_type"), daily_calories, health_conditions, bmi_category, offset=idx)
                    print(f"Generated meal plan for {day}: {meal_plan_dict}")  # Debug info
                    if meal_plan_dict and meal_plan_dict.get("meals"):
                        weekly_meal_plan[day] = meal_plan_dict
                    else:
                        print(f"Meal plan for {day} is empty, using fallback")
                        weekly_meal_plan[day] = generate_fallback_meal_plan(session.get("diet_type"), daily_calories, health_conditions, bmi_category, offset=idx)
                except Exception as e:
                    print(f"Error generating meal plan for {day}: {e}")
                    # If API fails, use fallback immediately
                    weekly_meal_plan[day] = generate_fallback_meal_plan(session.get("diet_type"), daily_calories, health_conditions, bmi_category, offset=idx)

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

    progress_data = fetch_progress_rows(session["user_id"])
    if progress_data is None:
        flash("Error loading progress data.", "danger")
        progress_data = []

    progress_dates = []
    progress_bmi = []
    progress_calories = []
    progress_target_calories = []
    progress_meals_completed = []
    progress_meals_skipped = []
    progress_weights = []

    for entry in progress_data:
        bmi = entry["bmi"] or 0
        progress_dates.append(str(entry["date"]))
        progress_bmi.append(bmi)
        progress_calories.append(entry["calories"] or 0)
        progress_target_calories.append(entry["target_calories"] or 2000)
        progress_meals_completed.append(entry["meals_completed"] or 0)
        progress_meals_skipped.append(entry["meals_skipped"] or 0)
        progress_weights.append(round(bmi * ((170 / 100) ** 2), 1) if bmi else 0)

    progress_dates.reverse()
    progress_bmi.reverse()
    progress_calories.reverse()
    progress_target_calories.reverse()
    progress_meals_completed.reverse()
    progress_meals_skipped.reverse()
    progress_weights.reverse()

    return render_template(
        "progress.html",
        progress_dates=progress_dates,
        progress_bmi=progress_bmi,
        progress_calories=progress_calories,
        progress_target_calories=progress_target_calories,
        progress_meals_completed=progress_meals_completed,
        progress_meals_skipped=progress_meals_skipped,
        progress_weights=progress_weights,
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
# Exercise Page
# --------------------
@app.route("/exercise")
def exercise():
    if "user_id" not in session:
        flash("Please login first!", "warning")
        return redirect(url_for("login"))

    db = get_db_connection()
    if not db:
        flash("Database connection error.", "danger")
        return redirect(url_for("dashboard"))

    cursor = db.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT bmi, bmi_category, medical_history
            FROM users
            WHERE id = %s
            """,
            (session["user_id"],),
        )
        profile = cursor.fetchone() or {}
    except mysql.connector.Error as err:
        flash(f"Database error: {err}", "danger")
        return redirect(url_for("dashboard"))
    finally:
        cursor.close()
        db.close()

    return render_template(
        "exercise.html",
        user_bmi=profile.get("bmi"),
        exercise_plan=build_exercise_plan(profile),
    )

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
        
    cursor = db.cursor(dictionary=True)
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

@app.route("/get_user_progress")
def get_user_progress():
    if "user_id" not in session:
        return {"success": False}, 401

    progress_data = fetch_progress_rows(session["user_id"])
    if progress_data is None:
        return {"success": False, "error": "Unable to load progress data"}, 500

    progress_dict = {}
    total_meals = 3
    for entry in progress_data:
        date_str = str(entry["date"])
        completed_count = max(0, min(entry["meals_completed"] or 0, total_meals))
        meals_array = [True] * completed_count + [False] * (total_meals - completed_count)
        bmi = entry["bmi"]
        progress_dict[date_str] = {
            "weight": round(bmi * ((170 / 100) ** 2), 1) if bmi else None,
            "bmi": bmi or 0,
            "calories": entry["calories"] or 0,
            "target_calories": entry["target_calories"] or 2000,
            "meals_completed": entry["meals_completed"] or 0,
            "meals_skipped": entry["meals_skipped"] or 0,
            "meals": meals_array,
            "water": 8,
        }

    return {"success": True, "progress": progress_dict}

# --------------------
# Get User Progress for Frontend
# --------------------
@app.route("/get_user_profile")
def get_user_profile():
    """Get user profile data including BMI, health info, etc."""
    if "user_id" not in session:
        return {"success": False, "error": "Not logged in"}

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT bmi, bmi_category, height, weight, age, daily_calories, diet_type, medical_history
            FROM users
            WHERE id = %s
        """, (session["user_id"],))

        user_data = cursor.fetchone()

        if user_data:
            return {"success": True, "profile": user_data}
        else:
            return {"success": False, "error": "User data not found"}

    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        cursor.close()
        db.close()

@app.route("/generate_ai_exercise_plan", methods=["POST"])
def generate_ai_exercise_plan():
    """Generate AI-powered exercise recommendations based on health conditions"""
    if "user_id" not in session:
        return {"success": False, "error": "Please login first"}

    data = request.get_json()
    health_conditions = data.get("health_conditions", "")

    if not health_conditions:
        return {"success": False, "error": "Please provide health conditions"}

    # Get user profile data for context
    user_bmi = session.get("user_bmi")
    user_bmi_category = session.get("user_bmi_category", "normal")
    user_diet_type = session.get("diet_type", "veg")

    # Create AI prompt for exercise recommendations
    prompt = f"""
    As a fitness and health expert, create a personalized exercise plan for someone with the following profile:

    Health Conditions: {health_conditions}
    BMI Category: {user_bmi_category}
    BMI Value: {user_bmi or 'Not available'}
    Diet Type: {user_diet_type}

    Please provide:
    1. 2-3 cardio exercises suitable for their condition
    2. 2-3 strength training exercises suitable for their condition
    3. Important precautions they should take
    4. General exercise tips

    Format the response as JSON with the following structure:
    {{
        "cardio": [
            {{"name": "Exercise Name", "duration": "X minutes", "frequency": "X times per week", "reason": "Why this exercise"}}
        ],
        "strength": [
            {{"name": "Exercise Name", "duration": "X minutes", "frequency": "X times per week", "reason": "Why this exercise"}}
        ],
        "precautions": ["Precaution 1", "Precaution 2"],
        "tips": ["Tip 1", "Tip 2"]
    }}

    Consider their health conditions and BMI when making recommendations. Be conservative and prioritize safety.
    """

    try:
        # Use OpenAI to generate exercise recommendations
        response = openai.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a professional fitness trainer and health expert specializing in exercise recommendations for people with various health conditions."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=800,
            temperature=0.7
        )

        ai_response = response.choices[0].message.content.strip()

        # Try to parse JSON response
        try:
            import json
            recommendations = json.loads(ai_response)
            return {"success": True, "recommendations": recommendations}
        except json.JSONDecodeError:
            # If JSON parsing fails, create structured response from text
            return {"success": True, "recommendations": parse_ai_exercise_text(ai_response)}

    except Exception as e:
        print(f"AI Exercise API Error: {e}")
        # Fallback to rule-based recommendations
        return {"success": True, "recommendations": generate_rule_based_exercise_recommendations(health_conditions, user_bmi_category)}

def parse_ai_exercise_text(text_response):
    """Parse AI text response into structured format when JSON parsing fails"""
    recommendations = {
        "cardio": [],
        "strength": [],
        "precautions": [],
        "tips": []
    }

    # Simple text parsing - look for common patterns
    lines = text_response.split('\n')

    current_section = None
    for line in lines:
        line = line.strip()
        if not line:
            continue

        if "cardio" in line.lower() or "cardiovascular" in line.lower():
            current_section = "cardio"
        elif "strength" in line.lower():
            current_section = "strength"
        elif "precaution" in line.lower():
            current_section = "precautions"
        elif "tip" in line.lower():
            current_section = "tips"
        elif current_section and line.startswith('-'):
            item = line[1:].strip()
            if current_section == "cardio":
                # Try to extract exercise info
                recommendations["cardio"].append({
                    "name": item.split(" - ")[0] if " - " in item else item,
                    "duration": "20-30 minutes",
                    "frequency": "3-4 times/week",
                    "reason": "Good for cardiovascular health"
                })
            elif current_section == "strength":
                recommendations["strength"].append({
                    "name": item.split(" - ")[0] if " - " in item else item,
                    "duration": "15-20 minutes",
                    "frequency": "2-3 times/week",
                    "reason": "Builds muscle strength"
                })
            elif current_section in ["precautions", "tips"]:
                recommendations[current_section].append(item)

    return recommendations

def generate_rule_based_exercise_recommendations(health_conditions, bmi_category):
    """Generate exercise recommendations using rule-based logic"""
    conditions = [c.strip().lower() for c in health_conditions.split(',')]

    recommendations = {
        "cardio": [],
        "strength": [],
        "precautions": [],
        "tips": []
    }

    # Health condition-based recommendations
    if any('diabetes' in c for c in conditions):
        recommendations["cardio"].append({
            "name": "Brisk Walking",
            "duration": "30 minutes",
            "frequency": "Daily",
            "reason": "Helps control blood sugar levels and improves circulation"
        })
        recommendations["precautions"].extend([
            "Monitor blood sugar levels before and after exercise",
            "Carry glucose tablets or snacks",
            "Stay hydrated and avoid exercising in extreme heat"
        ])

    if any('hypertension' in c or 'blood pressure' in c for c in conditions):
        recommendations["cardio"].append({
            "name": "Swimming or Water Aerobics",
            "duration": "20-30 minutes",
            "frequency": "3-4 times/week",
            "reason": "Low-impact exercise that doesn't spike blood pressure"
        })
        recommendations["precautions"].extend([
            "Avoid heavy weight lifting",
            "Monitor heart rate during exercise",
            "Stop if you feel dizzy or lightheaded"
        ])

    if any('joint pain' in c or 'arthritis' in c for c in conditions):
        recommendations["cardio"].append({
            "name": "Stationary Cycling",
            "duration": "20 minutes",
            "frequency": "3-4 times/week",
            "reason": "Low-impact exercise that strengthens joints without stress"
        })
        recommendations["precautions"].extend([
            "Use proper form and technique",
            "Start with short sessions and gradually increase",
            "Stop if you experience joint pain"
        ])

    # BMI-based adjustments
    if bmi_category == "obese":
        recommendations["cardio"].append({
            "name": "Seated Exercises",
            "duration": "15-20 minutes",
            "frequency": "Daily",
            "reason": "Gentle exercises that can be done while seated"
        })

    # Default recommendations if no specific conditions
    if not recommendations["cardio"]:
        recommendations["cardio"].append({
            "name": "Brisk Walking",
            "duration": "30 minutes",
            "frequency": "4-5 times/week",
            "reason": "Excellent for cardiovascular health and overall fitness"
        })

    if not recommendations["strength"]:
        recommendations["strength"].append({
            "name": "Bodyweight Strength Training",
            "duration": "20 minutes",
            "frequency": "2-3 times/week",
            "reason": "Builds muscle and improves bone density"
        })

    recommendations["tips"].extend([
        "Always warm up before exercising and cool down afterward",
        "Listen to your body and stop if you feel pain",
        "Stay hydrated before, during, and after exercise",
        "Consult your doctor before starting a new exercise program"
    ])

    return recommendations

def build_exercise_plan(profile):
    """Convert stored profile data into template-friendly exercise content."""
    bmi = profile.get("bmi")
    bmi_category = (profile.get("bmi_category") or "").lower()

    if not bmi_category and bmi is not None:
        if bmi < 18.5:
            bmi_category = "underweight"
        elif bmi < 24.9:
            bmi_category = "normal"
        elif bmi < 29.9:
            bmi_category = "overweight"
        else:
            bmi_category = "obese"

    health_conditions = profile.get("medical_history") or ""
    recommendations = generate_rule_based_exercise_recommendations(
        health_conditions, bmi_category or "normal"
    )

    if bmi_category == "underweight":
        category = "Strength and Recovery Plan"
        focus = "Build muscle steadily with resistance work and enough rest."
    elif bmi_category == "overweight":
        category = "Fat-Loss Support Plan"
        focus = "Use consistent cardio and simple strength work to improve fitness."
    elif bmi_category == "obese":
        category = "Low-Impact Fitness Plan"
        focus = "Prioritize gentle movement that protects joints and builds stamina."
    else:
        category = "Balanced Fitness Plan"
        focus = "Mix cardio, strength, and mobility for overall health."

    daily_exercises = []
    for item in recommendations["cardio"][:2]:
        daily_exercises.append(
            {
                "name": item["name"],
                "sets": "1",
                "reps": "1 session",
                "duration": item["duration"],
            }
        )
    for item in recommendations["strength"][:1]:
        daily_exercises.append(
            {
                "name": item["name"],
                "sets": "3",
                "reps": "8-12 reps",
                "duration": item["duration"],
            }
        )

    if len(daily_exercises) < 3:
        daily_exercises.append(
            {
                "name": "Light Stretching",
                "sets": "1",
                "reps": "5-10 minutes",
                "duration": "10 minutes",
            }
        )

    weekly_plan = [
        f"Monday: {recommendations['cardio'][0]['name']}",
        f"Tuesday: {recommendations['strength'][0]['name']}",
        "Wednesday: Walking or mobility work",
        f"Thursday: {recommendations['cardio'][0]['name']}",
        f"Friday: {recommendations['strength'][0]['name']}",
        "Saturday: Active recovery and stretching",
        "Sunday: Rest",
    ]

    tips = recommendations["precautions"] + recommendations["tips"]

    return {
        "category": category,
        "focus": focus,
        "daily_exercises": daily_exercises[:3],
        "weekly_plan": weekly_plan,
        "tips": tips,
    }

if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0', port=5000)

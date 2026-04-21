# Diet Planning & Nutrition Management System

A comprehensive web application built with Flask that provides personalized diet planning, nutrition tracking, and AI-powered health recommendations. The system supports multiple diet types, health conditions, and provides detailed meal planning with progress tracking.

## 🌟 Features

### Core Functionality

- **User Registration & Authentication**: Secure user account management with encrypted passwords
- **Personalized Diet Plans**: Generate weekly meal plans based on BMI, activity level, and health conditions, with different meals for each weekday
- **Multiple Diet Types**: Support for Vegetarian, Non-Vegetarian, and Vegan diets
- **Health Condition Support**: Specialized meal plans for PCOD/PCOS, diabetes, hypertension, and more
- **BMI Calculator & Tracking**: Automatic BMI calculation with personalized calorie recommendations
- **Progress Tracking**: Visual charts for BMI, calorie intake, meal completion, and estimated weight tracking

### AI-Powered Features

- **AI Diet Assistant**: Comprehensive chatbot for nutrition questions and diet guidance
- **AI Exercise Recommendations**: Personalized exercise plans based on BMI and health conditions
- **Personalized Meal Planning**: Context-aware meal suggestions using Spoonacular API

### Recipe & Meal Management

- **Recipe Database**: Store and manage custom recipes with ingredients and nutritional info
- **Indian Cuisine Focus**: Specialized database of Indian diet foods and recipes
- **Meal History**: Track and review past meal plans with rating system
- **Recipe Sharing**: Add custom recipes to the community database
- **Daily Progress Logging**: Save weight, calorie intake, water intake, and meal completion

## 🛠️ Technology Stack

- **Backend**: Flask (Python)
- **Database**: MySQL
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap
- **AI Integration**: OpenAI GPT, Google Generative AI
- **External APIs**: Spoonacular Recipe API
- **Authentication**: Werkzeug Security
- **Environment Management**: python-dotenv

## 📁 Project Structure

```
diet2/
├── app.py                 # Main Flask application
├── db_setup.py           # Database schema and setup
├── requirements.txt      # Python dependencies
├── .env                  # Environment variables (create this)
├── data/
│   ├── Indian_diet.json  # Indian food nutrition database
│   └── recipes.json      # Recipe storage
├── static/
│   ├── css/             # Stylesheets
│   │   ├── style.css
│   │   ├── dashboard.css
│   │   ├── login.css
│   │   └── register.css
│   └── js/
│       └── script.js    # Frontend JavaScript
├── templates/           # HTML templates
│   ├── index.html       # Landing page
│   ├── dashboard.html   # Main dashboard
│   ├── login.html       # User login
│   ├── register.html    # User registration
│   ├── meal_plan.html   # Meal planning interface
│   ├── profile.html     # User profile & history
│   ├── progress.html    # Progress tracking charts
│   ├── recipes.html     # Recipe management
│   ├── exercise.html    # Exercise recommendations
│   └── *.html          # Other pages
└── __pycache__/        # Python cache files
```

## 🚀 Installation & Setup

### Prerequisites

- Python 3.8 or higher
- MySQL Server 5.7 or higher
- Git (for cloning)

### 1. Clone the Repository

```bash
git clone <repository-url>
cd diet2
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Environment Configuration

Create a `.env` file in the project root:

```env
# Database Configuration
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=diet_planner

# Security
SECRET_KEY=your_secret_key_here

# API Keys
SPOONACULAR_API_KEY=your_spoonacular_api_key
OPENAI_API_KEY=your_openai_api_key
GOOGLE_API_KEY=your_google_api_key
```

### 4. Database Setup

```bash
# Run the database setup script
python db_setup.py
```

This will create the following tables:

- `users` - User accounts and profile information
- `meal_plan_history` - Saved meal plans and nutritional data
- `user_progress` - Daily progress tracking data

### 5. Run the Application

```bash
python app.py
```

The application will be available at `http://localhost:5000`

## GitHub Deployment

Repository name used here: `diet-planner`

```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/<your-username>/diet-planner.git
git push -u origin main
```

If the repo already exists on GitHub, replace the remote URL with your own repository URL.

## 🔧 Configuration

### API Keys Setup

1. **Spoonacular API** (for recipe data):
   - Sign up at [spoonacular.com](https://spoonacular.com/food-api)
   - Get your API key and add to `.env`

2. **OpenAI API** (for AI chat features):
   - Create account at [openai.com](https://openai.com)
   - Generate API key and add to `.env`

3. **Google Generative AI** (optional backup):
   - Set up at [Google AI Studio](https://makersuite.google.com)
   - Add API key to `.env`

### Database Configuration

The application uses MySQL by default. To use a different database:

1. Update connection parameters in `app.py`
2. Modify `db_setup.py` for schema creation
3. Update requirements.txt with appropriate database driver

## Usage Guide

### For Users

1. **Registration**: Create account with basic information and dietary preferences
2. **Profile Setup**: Complete health profile including weight, height, age, activity level
3. **Meal Planning**: Generate personalized weekly meal plans based on your profile
4. **Progress Tracking**: Log daily weight, calorie intake, and meal completion
5. **Recipe Management**: Browse recipes or add your own custom recipes
6. **AI Assistant**: Chat with the AI for personalized nutrition advice

### For Developers

The application follows a modular structure:

- **Authentication**: Session-based user management
- **Database**: MySQL with connection pooling
- **API Integration**: Fallback mechanisms for external services
- **Frontend**: Responsive design with AJAX for dynamic content
- **Error Handling**: Comprehensive error handling and user feedback

## Security Features

- Password hashing with Werkzeug
- Session management with Flask sessions
- Input validation and SQL injection prevention
- CSRF protection on forms
- Secure environment variable handling

## Key Features Explained

### BMI-Based Meal Planning

- Automatic calorie calculation using Mifflin-St Jeor equation
- BMI category-specific meal recommendations
- Activity level adjustments

### Health Condition Support

- PCOD/PCOS: Low glycemic index foods, anti-inflammatory recommendations
- Diabetes: Blood sugar management, portion control guidance
- Hypertension: Low sodium options, heart-healthy recommendations

### Progress Visualization

- Interactive charts for BMI trends, calorie intake vs. target, meal completion, and estimated weight
- Weekly progress dashboard with live meal completion cards
- Daily tracking for meals, calories, weight, and water intake

### Weekly Meal Planning

- Builds a full 7-day meal plan
- Uses distinct meal combinations for different weekdays
- Falls back to unique Indian meal options if the external API is unavailable

### Exercise Planning

- Generates exercise recommendations from stored BMI and health profile data
- Adapts the plan to underweight, normal, overweight, and obese categories
- Supports low-impact and condition-aware recommendations

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License. See `LICENSE` file for details.

## Troubleshooting

### Common Issues

1. **Database Connection Error**:
   - Verify MySQL server is running
   - Check credentials in `.env` file
   - Ensure database `diet_planner` exists

2. **API Rate Limits**:
   - Application includes fallback meal plans when APIs are unavailable
   - Check API key validity and usage limits

3. **Missing Dependencies**:
   - Run `pip install -r requirements.txt` again
   - Check Python version compatibility

### Development Mode

For development, set Flask debug mode:

```python
app.run(debug=True, host='0.0.0.0', port=5000)
```

## Support

For support and questions:

- Create an issue in the repository
- Check existing documentation
- Review the troubleshooting section

## Future Enhancements

- Mobile app development
- Integration with fitness trackers
- Social features for meal sharing
- Advanced analytics and reporting
- Multi-language support
- Grocery list generation
- Meal delivery integration

---

**Built with for healthy living and nutrition management**

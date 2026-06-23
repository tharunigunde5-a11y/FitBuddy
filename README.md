# FitBuddy AI Agent - Your Personal AI Fitness Coach

## Project Overview

**FitBuddy AI Agent** is a production-ready AI-powered fitness coach system designed to provide personalized fitness guidance, workout planning, nutrition tracking, and health motivation. This is a complete implementation for GENAI Internship Milestone 2 with full AI agent capabilities including planning, reasoning, memory, and autonomous decision-making.

## Key Features

### 🤖 AI Agent Capabilities
- **Multi-Step Planning Engine**: Autonomous planning with visual step-by-step execution
- **Advanced Reasoning**: Uses Groq API with Llama 3.1 8B for intelligent decision-making
- **Persistent Memory**: Remembers user preferences, injuries, and goals across sessions
- **Autonomous Decisions**: Automatically adapts workouts based on fitness level and injuries
- **Tool Integration**: Seamless API integration for nutrition and image generation

### 💪 Fitness Features
- **Personalized Workout Plans**: Adapted to fitness level (beginner, intermediate, advanced)
- **Nutrition Tracking**: Real-time calorie and macro calculations using API Ninjas
- **Exercise Form Guidance**: AI-generated fitness images for proper form demonstration
- **Injury Management**: Automatically modifies exercises based on injuries
- **Goal-Oriented Plans**: Support for weight loss, muscle gain, weight gain, and general fitness

### 🗣️ Voice Capabilities
- **Speech Recognition**: ChatGPT-style voice input with real-time transcription
- **Speech Synthesis**: Natural voice responses to user queries
- **Waveform Animation**: Visual feedback during voice interaction
- **Continuous Recognition**: Support for long-form voice input

### 📱 User Interface
- **Professional White Theme**: Clean, modern fitness-focused design
- **Responsive Dashboard**: Works seamlessly on desktop, tablet, and mobile
- **Real-Time Status Panel**: Shows agent processing status with visual indicators
- **Memory Dashboard**: View and manage saved memories
- **Workout History**: Track all interactions and generated plans

### 🔐 Security & Authentication
- **JWT Authentication**: Secure token-based authentication
- **Password Hashing**: Bcrypt encryption for password security
- **Protected Routes**: All sensitive endpoints require authentication
- **Session Management**: Automatic token expiration and renewal

## Tech Stack

### Frontend
- **HTML5**: Semantic markup
- **CSS3**: Modern styling with CSS Grid and Flexbox
- **Vanilla JavaScript**: No dependencies, pure implementation
- **Web APIs**: Speech Recognition, Speech Synthesis, LocalStorage

### Backend
- **FastAPI**: Modern Python web framework
- **SQLAlchemy**: ORM for database operations
- **SQLite**: Lightweight database (PostgreSQL for production)
- **Passlib + Bcrypt**: Password hashing and verification
- **PyJWT**: JWT token generation and validation

### AI & APIs
- **Groq API**: Llama 3.1 8B language model for AI reasoning
- **API Ninjas**: Nutrition data for food items
- **Pollinations AI**: AI image generation for fitness exercises
- **Web Speech API**: Client-side speech recognition and synthesis

### Deployment
- **Render.com**: Cloud platform for production deployment
- **CORS**: Cross-origin resource sharing configured

## Project Structure

```
FitBuddy-Agent/
├── backend/
│   ├── main.py              # FastAPI application & routes
│   ├── auth.py              # JWT and password authentication
│   ├── database.py          # Database configuration
│   ├── models.py            # SQLAlchemy models
│   ├── schemas.py           # Pydantic schemas
│   ├── agent.py             # AI Agent with planning engine
│   ├── tools.py             # External API integrations
│   ├── requirements.txt      # Python dependencies
│   └── README.md            # Setup instructions
│
├── frontend/
│   ├── index.html           # Landing page
│   ├── login.html           # Login page
│   ├── register.html        # Registration page
│   ├── profile.html         # Profile management
│   ├── dashboard.html       # Main dashboard with chat
│   ├── style.css            # Complete styling
│   └── script.js            # Shared JavaScript utilities
│
├── .env.example             # Environment variables template
├── render.yaml              # Render deployment config
├── .gitignore               # Git ignore rules
└── README.md                # This file
```

## Database Schema

### Users Table
```
- id (Primary Key)
- full_name (String)
- email (String, Unique)
- password_hash (String)
- created_at (DateTime)
```

### UserProfile Table
```
- id (Primary Key)
- user_id (Foreign Key)
- age (Integer)
- gender (String)
- weight (Float, kg)
- height (Float, cm)
- fitness_level (String: beginner/intermediate/advanced)
- goal (String: weight_loss/weight_gain/muscle_gain/general_fitness)
- injuries (String)
- dietary_preference (String)
```

### Memory Table
```
- id (Primary Key)
- user_id (Foreign Key)
- key (String)
- value (Text)
```

### WorkoutHistory Table
```
- id (Primary Key)
- user_id (Foreign Key)
- query (String)
- response (Text)
- created_at (DateTime)
```

## API Routes

### Authentication
- `POST /register` - Register new user
- `POST /login` - Login and get JWT token
- `POST /logout` - Logout user

### Profile Management
- `GET /profile` - Get user profile
- `PUT /profile` - Update user profile

### Chat & Agent
- `POST /chat` - Main chat endpoint (AI Agent processing)
- `GET /history` - Get workout history

### Memory
- `GET /memory` - Get saved memory items
- `POST /memory` - Save memory item

### Nutrition
- `POST /nutrition` - Calculate nutrition for foods

### Image Generation
- `POST /generate-image` - Generate fitness image

### Health Check
- `GET /health` - API health status

## Setup Instructions

### Prerequisites
- Python 3.8+
- Node.js (optional, for frontend tooling)
- Groq API key: https://console.groq.com
- API Ninjas key: https://api-ninjas.com

### Backend Setup

1. **Clone or download the project**
```bash
cd backend
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env and add your API keys
```

5. **Initialize database**
```bash
# SQLite database will be created automatically on first run
```

6. **Run the server**
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at `http://localhost:8000`

### Frontend Setup

1. **Copy frontend files to a web server or use a simple HTTP server**

```bash
# Using Python
python -m http.server 8080

# Using Node.js http-server
npx http-server -p 8080
```

2. **Update API URL if different**
   - Edit `script.js` and update `API_BASE_URL` if your backend is on a different URL

3. **Access the application**
   - Visit `http://localhost:8080/index.html`

## Usage Guide

### Registration & Login
1. Visit the landing page (`index.html`)
2. Click "Get Started" or "Register"
3. Fill in registration form and create account
4. Login with your credentials
5. You'll be redirected to the dashboard

### Setting Up Your Profile
1. Click "Profile" in the dashboard navigation
2. Fill in your fitness information:
   - Age, Gender, Weight, Height
   - Fitness Level (beginner/intermediate/advanced)
   - Fitness Goal
   - Any injuries or limitations
   - Dietary preferences
3. Click "Save Profile"

### Interacting with FitBuddy
1. **Text Input**: Type your fitness question in the input field
2. **Voice Input**: Click the microphone button and speak your question
3. **Examples**: Use quick query buttons to try common requests

### Example Queries
- "Create a 7-day muscle gain workout plan"
- "Calculate calories in: 3 eggs, 2 bananas, 250ml milk"
- "Show correct push-up form"
- "Remember that I have knee pain"
- "Create a weight loss plan"

### Memory System
- FitBuddy automatically remembers your preferences
- Say "Remember that I have [injury/preference]"
- Your memories are visible in the left sidebar
- Past conversations are stored in history

## AI Agent Architecture

### Planning Engine Workflow
1. **Domain Check**: Verifies the query is fitness-related
2. **Analyze Profile**: Examines user's fitness data and goals
3. **Identify Goal**: Extracts the fitness objective from the query
4. **Retrieve Memory**: Loads previous preferences and limitations
5. **Calculate Nutrition**: Analyzes food items if requested
6. **Create Workout**: Generates personalized exercise plans
7. **Generate Image**: Creates visual fitness guides
8. **Respond**: Uses Groq API to generate comprehensive response

### Decision Making
The agent makes autonomous decisions based on:
- **Fitness Level**: Adapts exercise difficulty
- **Goals**: Personalizes recommendations
- **Injuries**: Automatically modifies exercises
- **Dietary Preference**: Adjusts nutrition suggestions
- **Past Preferences**: Learns from history

## Deployment Guide

### Deploying to Render.com

1. **Create Render Account**
   - Sign up at https://render.com

2. **Connect Your Repository**
   - Push code to GitHub
   - Connect GitHub to Render

3. **Create Web Service**
   - Select your repository
   - Configure build and start commands
   - Set environment variables

4. **Add Database**
   - Create PostgreSQL database on Render
   - Update DATABASE_URL in environment variables

5. **Deploy**
   - Render will automatically deploy on push
   - Health check endpoint: `/health`

### Environment Variables for Production
```
DATABASE_URL=postgresql://[user:password@]localhost/fitbuddy
JWT_SECRET_KEY=your-production-secret-key
GROQ_API_KEY=your_groq_api_key
API_NINJAS_API_KEY=your_api_ninjas_key
DEBUG=False
ENVIRONMENT=production
```

## Security Considerations

1. **Change JWT_SECRET_KEY** in production
2. **Use HTTPS** for all connections
3. **Implement CORS** properly for your domain
4. **Store API keys** securely in environment variables
5. **Use strong passwords** for database access
6. **Implement rate limiting** for API endpoints
7. **Validate user input** on both frontend and backend
8. **Use database encryption** for sensitive data
9. **Regular security audits** and updates

## API Documentation

### POST /chat
Main endpoint for AI Agent processing

**Request:**
```json
{
  "message": "Create a 7-day muscle gain plan"
}
```

**Response:**
```json
{
  "response": "Here's your personalized muscle gain plan...",
  "planning_steps": [
    "🟡 Analyze user profile",
    "🟡 Identify fitness goal",
    "🟡 Create workout plan",
    "✅ Generate response"
  ],
  "status": "completed",
  "image_url": "https://...",
  "nutrition_data": null,
  "memories_updated": []
}
```

### Memory Updates
When you mention something important, the agent updates memory:
- "Remember I have knee pain" → Stores injury information
- "I'm vegetarian" → Stores dietary preference
- Agents automatically avoid problematic exercises

## Troubleshooting

### Backend Won't Start
- Check Python version (3.8+)
- Verify all dependencies installed: `pip install -r requirements.txt`
- Check if port 8000 is available

### Speech Recognition Not Working
- Ensure HTTPS in production (required for Web Speech API)
- Check browser support (Chrome, Edge, Safari)
- Allow microphone permissions

### API Keys Not Working
- Verify keys are correct in .env file
- Check API service status
- Ensure keys have correct permissions

### Database Errors
- Delete `fitbuddy.db` to reset SQLite database
- Check database permissions
- Ensure path is writable

## Performance Optimization

- **Frontend**: Lazy loading, code splitting, caching
- **Backend**: Database indexing, query optimization
- **AI**: Context window management, prompt optimization
- **Images**: Caching generated images, CDN delivery

## Future Enhancements

- [ ] Social features (share plans with friends)
- [ ] Video exercise library
- [ ] Wearable device integration
- [ ] Progress tracking with graphs
- [ ] Meal planning and grocery lists
- [ ] Community challenges
- [ ] Mobile app (React Native)
- [ ] Advanced analytics dashboard
- [ ] Personal trainer booking
- [ ] Subscription model with premium features

## Contributing

Contributions are welcome! Please ensure:
- Code follows PEP 8 style guide
- Include proper documentation
- Test all features before submitting
- Update README with changes

## License

This project is created for educational purposes as part of GENAI Internship Milestone 2.

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review API logs
3. Check browser console for errors
4. Verify all API keys are correct

## Author

**G. Tharuni**
- GENAI Internship Milestone 2
- Created: 2024

## Acknowledgments

- **Groq API** for powerful language model access
- **API Ninjas** for nutrition data
- **Pollinations AI** for image generation
- **FastAPI** for excellent backend framework
- **Render.com** for deployment platform

---

## 🆕 Progress, Goals & Analytics Suite (Additive Update)

This update adds a full progress-tracking and analytics layer on top of the
existing FitBuddy app **without modifying any existing feature, API, table,
or UI flow**. Everything below is new and purely additive.

### New pages

| Page | Description |
|---|---|
| `progress.html` | Weight/BMI charts, calories burned, weekly workout completion, body measurements form |
| `goals.html` | Create and track fitness goals (weight loss/gain, workout count, calorie burn) with progress %, remaining target, and an estimated completion date |
| `wellness.html` | Water intake logging + weekly chart, sleep logging + weekly trend and average |
| `analytics.html` | Cross-metric trend charts (calories, workouts, weight, sleep, water), AI-generated insights, and one-click PDF report export |
| `achievements.html` | Badge gallery (locked/unlocked) for milestones |

All five pages are reachable from a new sidebar nav that appears on each of
them, and a single "Progress" link was added to the existing top nav on
`dashboard.html` and `profile.html` (no other change to those files).

### New backend modules

- `progress_models.py` — 6 new SQLAlchemy tables (`body_measurements`,
  `workout_logs`, `water_logs`, `sleep_logs`, `fitness_goals`,
  `achievements`), registered on the **same** `Base` used by `models.py`.
  No existing table is altered.
- `progress_schemas.py` — Pydantic request/response models for the new
  endpoints.
- `progress_logic.py` — pure helper functions: BMI calculation, streak
  calculation, achievement-unlock checks, and goal progress math.
- `progress_routes.py` — a `FastAPI APIRouter` with every new endpoint
  (prefixed `/api`, all requiring the same JWT auth as the rest of the
  app). Registered in `main.py` via a single `app.include_router(...)`
  call, placed before the existing static-file mount.
- `agent.py` gained one new method, `generate_progress_insights()`, which
  reuses the existing Groq API key/client and falls back to rule-based
  insights exactly like the chatbot already does when no key is set. No
  existing method in `agent.py` was changed.

### New API endpoints

```
POST   /api/measurements              Add a body measurement
GET    /api/measurements              List measurement history
GET    /api/measurements/latest       Latest measurement + BMI category

POST   /api/workouts/log              Log a completed workout
GET    /api/workouts/streak           Current/longest streak, weekly completion rate
GET    /api/workouts/history          Workout history (last N days)

POST   /api/water/log                 Log water intake (glasses or liters)
GET    /api/water/today               Today's progress vs. daily goal
GET    /api/water/weekly              7-day water chart data

POST   /api/sleep/log                 Log sleep (hours, or start/wake times)
GET    /api/sleep/weekly              7-day sleep chart data + average

POST   /api/goals                     Create a fitness goal
GET    /api/goals                     List goals with progress %, remaining, est. completion date
PUT    /api/goals/{id}/progress       Update a goal's current value
DELETE /api/goals/{id}                Delete a goal

GET    /api/achievements              List unlocked badges (auto-checks for new unlocks)
GET    /api/achievements/available    All badges with unlocked/locked state

GET    /api/dashboard/summary         Aggregated payload for the Progress dashboard charts
GET    /api/analytics/trends          Cross-metric trend data for the Analytics page
GET    /api/insights                  AI-generated personalized fitness insights
```

### Database migration

No manual migration script is required. `main.py` already calls
`Base.metadata.create_all(bind=engine)` on startup; because
`progress_models.py` registers its tables on the same `Base`, the six new
tables are created automatically alongside the existing ones the next time
the app starts — your existing `fitbuddy.db` data is untouched, and new
tables simply appear empty until used. If you prefer an explicit migration
script, run:

```bash
python -c "from database import engine; from models import Base; import progress_models; Base.metadata.create_all(bind=engine)"
```

### New frontend assets

- `progress.css` — new component styles (stat cards, charts, goal cards,
  badges, progress bars), loaded **alongside** `style.css` and reusing its
  existing CSS variables (`--primary`, `--surface`, `--text`, etc.) so the
  look matches exactly. `style.css` itself is untouched.
- `progress.js` — shared helpers for the new pages (chart color palette,
  date formatting, badge/progress-bar rendering), loaded **alongside**
  `script.js` and reusing its existing `makeRequest`, `getToken`,
  `requireAuth`, and `logout` functions rather than duplicating them.
  `script.js` itself is untouched.

### PDF export

The "Export PDF Report" button on `analytics.html` generates the report
**client-side** using jsPDF (loaded from a CDN), capturing the rendered
Chart.js canvases as images plus the AI insights text. This was a
deliberate choice to avoid adding any new Python dependency
(`requirements.txt` is unchanged) and to keep PDF generation working
identically in any deployment environment without extra server config.

### Verifying nothing broke

Every existing file was diffed against the original after this update:
`models.py`, `database.py`, `auth.py`, `schemas.py`, `tools.py`,
`script.js`, `style.css`, `index.html`, `login.html`, `register.html`, and
`requirements.txt` are byte-for-byte identical. `main.py`, `agent.py`,
`dashboard.html`, and `profile.html` contain only additive changes (new
imports/route registration, one new agent method, one new nav link each) —
no existing line in any of those four files was removed or altered.

---

**FitBuddy AI Agent** - Making fitness personal, intelligent, and achievable! 💪

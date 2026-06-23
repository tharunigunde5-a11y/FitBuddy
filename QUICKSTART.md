# FitBuddy AI Agent - Quick Start Guide (5 Minutes)

Get FitBuddy running in just 5 minutes! 🚀

## Prerequisites

- Python 3.8+ installed
- API Keys (free, takes 2 minutes to get):
  - Groq API: https://console.groq.com (Click "Request Access")
  - API Ninjas: https://api-ninjas.com (Free tier available)

## ⚡ Quick Start (Windows/Mac/Linux)

### Step 1: Get Your API Keys (2 minutes)

1. **Groq API Key**
   - Visit: https://console.groq.com
   - Click "Request Access" (free)
   - Once approved, go to API Keys
   - Copy your API key

2. **API Ninjas Key**
   - Visit: https://api-ninjas.com
   - Sign up (free account)
   - Go to Account → API Keys
   - Copy your API key

### Step 2: Download FitBuddy

1. Extract all files from this folder to your desired location
2. Open terminal/command prompt in that folder

### Step 3: Run Setup (1 minute)

**Windows:**
```bash
setup.bat
```

**Mac/Linux:**
```bash
chmod +x setup.sh
./setup.sh
```

The setup script will:
- ✅ Create virtual environment
- ✅ Install dependencies
- ✅ Create .env file
- ✅ Initialize database

### Step 4: Configure API Keys (1 minute)

Open `.env` file in a text editor and add:

```env
GROQ_API_KEY=your_groq_api_key_here
API_NINJAS_API_KEY=your_api_ninjas_key_here
JWT_SECRET_KEY=your-secret-key-change-in-production
```

### Step 5: Start the Application (1 minute)

**Terminal 1 - Backend:**
```bash
# Activate virtual environment
source venv/bin/activate  # Mac/Linux
# or
venv\Scripts\activate  # Windows

# Start backend server
uvicorn main:app --reload
```

**Terminal 2 - Frontend:**
```bash
# In a new terminal, in the same folder
python -m http.server 8080
```

### Step 6: Open Your Browser

Visit: **http://localhost:8080/index.html**

🎉 **FitBuddy is now running!**

---

## First Steps

1. **Register**
   - Click "Get Started" on the landing page
   - Fill in your details
   - Create your account

2. **Login**
   - Use your email and password
   - You'll be taken to the dashboard

3. **Set Up Your Profile**
   - Click "Profile" in the navigation
   - Fill in your fitness information:
     - Age, weight, height
     - Fitness level
     - Fitness goal
     - Any injuries
     - Dietary preferences
   - Click "Save Profile"

4. **Chat with FitBuddy**
   - Back in the dashboard
   - Try asking: "Create a 7-day muscle gain plan"
   - Or: "Calculate calories in: 3 eggs, 2 bananas, 250ml milk"

---

## Common Issues

### "ModuleNotFoundError: No module named 'fastapi'"
```bash
# Activate virtual environment and reinstall
pip install -r requirements.txt
```

### "Port 8000 already in use"
```bash
# Use a different port
uvicorn main:app --reload --port 8001
```

### "API key invalid"
- Double-check your API keys in .env file
- Make sure there are no extra spaces

### "Database error"
```bash
# Delete old database and restart
rm fitbuddy.db
# Restart the server
```

### "Can't access http://localhost:8080"
- Check that Terminal 2 is still running
- Try: http://127.0.0.1:8080/index.html
- Check your firewall

---

## What Can You Do?

### Voice Commands 🎤
- Click the microphone button
- Speak your fitness question
- FitBuddy will respond with audio

### Quick Queries
- "Create workout plan"
- "Calculate nutrition"
- "Show exercise form"
- "Remember my injury"

### Memory
- FitBuddy remembers everything you say
- "Remember I have knee pain"
- FitBuddy won't suggest bad exercises

### Personalization
- All plans are based on YOUR fitness level
- Beginner → Easy exercises
- Advanced → Harder workouts
- Automatically adjusts for injuries

---

## Useful Endpoints

- **Landing Page**: http://localhost:8080/index.html
- **Register**: http://localhost:8080/register.html
- **Login**: http://localhost:8080/login.html
- **Dashboard**: http://localhost:8080/dashboard.html
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

---

## Stopping the Application

**Press Ctrl+C** in both terminals to stop.

---

## Want to Deploy to Production?

See **DEPLOYMENT.md** for instructions to deploy on:
- Render.com (easiest, free tier available)
- Heroku
- AWS
- Docker

---

## Features Overview

✅ **Voice Input** - Speak to FitBuddy  
✅ **Voice Output** - Hear responses  
✅ **Workout Plans** - Personalized routines  
✅ **Nutrition** - Calculate calories and macros  
✅ **Exercise Form** - AI-generated images  
✅ **Injury Support** - Automatic modifications  
✅ **Memory** - Remembers your preferences  
✅ **History** - View past conversations  

---

## Example Conversations

### Example 1: Weight Loss Plan
```
You: Create a weight loss plan for me
FitBuddy: Based on your profile, here's a 8-week plan...
Shows: Workout routine + Nutrition tips + Progress tips
```

### Example 2: Nutrition Tracking
```
You: Calculate calories in 3 eggs, 2 bananas, 250ml milk
FitBuddy: Shows nutrition table with:
- Total calories: XXX
- Protein: XXg
- Carbs: XXg
- Fat: XXg
```

### Example 3: Form Guidance
```
You: Show correct push-up form
FitBuddy: Provides explanation + AI-generated image of proper form
```

---

## Need Help?

1. Check the **README.md** for detailed documentation
2. Check **DEPLOYMENT.md** for deployment help
3. Look in **PROJECT_SUMMARY.md** for complete overview
4. Check API documentation at http://localhost:8000/docs

---

## Pro Tips 💡

1. **Injury Management**: Save your injuries on profile → FitBuddy automatically avoids them
2. **Voice Commands**: Use Ctrl+K to quickly focus on the chat input
3. **History**: Check your history sidebar to review past plans
4. **Memory**: Explicitly say "Remember..." to save preferences
5. **Customization**: Edit profile anytime to change fitness goals

---

## Security Notes

- Your password is hashed and secure
- All API calls are encrypted (HTTPS in production)
- API keys are stored in .env (never commit this!)
- Tokens expire after 30 days
- Change JWT_SECRET_KEY in production

---

## What's Next?

- ✅ Test all voice features
- ✅ Create multiple workout plans
- ✅ Check nutrition calculator
- ✅ Save your fitness preferences
- ✅ Review your history
- ✅ Deploy to production (see DEPLOYMENT.md)

---

**Enjoy your fitness journey with FitBuddy AI Agent! 💪**

Questions? Check the full documentation or deploy to Render.com for production use.

---

*FitBuddy AI Agent - Your Personal AI Fitness Coach*  
*GENAI Internship Milestone 2*

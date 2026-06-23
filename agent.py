import os
import json
import re
import difflib
from typing import Dict, Any, List
import httpx
from dotenv import load_dotenv

load_dotenv()


class FitBuddyAgent:
    """
    FitBuddy AI Agent using Groq API
    """

    def __init__(self):
        self.groq_api_key = os.getenv("GROQ_API_KEY", "")
        self.groq_api_url = "https://api.groq.com/openai/v1/chat/completions"
        self.fitness_domains = [
            "fitness", "gym", "exercise", "workouts", "weight loss",
            "weight gain", "muscle gain", "nutrition", "calories",
            "healthy lifestyle", "fitness motivation", "training",
            "strength", "cardio", "yoga", "pilates", "diet", "health",
            "body", "food", "meal", "protein", "plan", "routine",
            "sleep", "recovery", "injury", "pain", "help", "goal"
        ]

    def _is_fitness_query(self, query: str) -> bool:
        query_lower = query.lower()

        # ── ALWAYS ALLOW: memory / remember commands ──────────────────────────
        if query_lower.strip().startswith("remember") or "remember that" in query_lower:
            return True

        # ── HARD BLOCK: clearly off-topic domains ─────────────────────────────
        blocked_keywords = [
            "programming", "python code", "javascript", "politics", "election",
            "movie review", "gaming", "video game", "minecraft", "fortnite",
            "algebra", "calculus", "mathematics", "geography", "history lesson",
            "general knowledge", "trivia", "coding help", "debug my code",
            "stock market", "cryptocurrency", "write a poem", "tell me a joke"
        ]
        if any(kw in query_lower for kw in blocked_keywords):
            return False

        # ── ALLOW: broad fitness + nutrition + health keywords ─────────────────
        fitness_keywords = [
            # Exercise & training
            "fitness", "gym", "exercise", "workout", "workouts", "training",
            "cardio", "strength", "running", "walking", "jogging", "cycling",
            "swimming", "yoga", "pilates", "pushup", "push-up", "squat",
            "deadlift", "bench press", "abs", "chest", "back workout",
            "leg workout", "shoulder workout", "arm workout", "stretching",
            "hiit", "crossfit", "bodybuilding", "powerlifting", "plank",
            "pullup", "pull-up", "lunge", "burpee", "jump rope",
            # Body & goals
            "weight loss", "weight gain", "lose weight", "gain weight",
            "muscle", "muscle gain", "fat loss", "body fat", "bmi",
            "body mass", "lean", "bulk", "cut", "shred", "tone",
            # Nutrition & food (critical fix)
            "nutrition", "calories", "calorie", "diet", "meal", "food",
            "eat", "ate", "eating", "protein", "carbs", "carbohydrate",
            "fat", "macro", "micronutrient", "vitamin", "mineral",
            "rice", "chapati", "roti", "bread", "chicken", "egg",
            "banana", "fruit", "vegetable", "salad", "soup", "dal",
            "milk", "yogurt", "paneer", "oats", "nuts", "seeds",
            "supplement", "whey", "creatine", "bcaa", "pre-workout",
            "water intake", "hydration", "drink water", "glasses of water",
            "weight gain meal", "weight loss meal", "meal plan", "diet plan",
            "healthy eating", "junk food", "sugar", "sodium",
            # Health conditions & wellness
            "health", "healthy", "wellness", "sleep", "rest", "recovery",
            "injury", "pain", "knee", "back pain", "shoulder pain",
            "diabetes", "bp", "blood pressure", "thyroid", "heart",
            "pregnancy", "stress", "anxiety", "mental health",
            "disease", "condition", "allergy", "vegetarian", "vegan",
            # General fitness intent
            "plan", "routine", "schedule", "goal", "target", "progress",
            "track", "log", "record", "measure", "body", "shape",
            "how much", "how many", "per day", "daily", "weekly",
            "recommend", "suggest", "what should", "for me", "my body",
            "is it good", "is it bad", "should i", "can i",
        ]

        # Fast path: exact substring match
        if any(keyword in query_lower for keyword in fitness_keywords):
            return True

        # Fallback: fuzzy match each word against single-word keywords
        words = re.findall(r"[a-z']+", query_lower)
        single_word_keywords = [k for k in fitness_keywords if " " not in k and "-" not in k]
        for word in words:
            if len(word) < 4:
                continue
            matches = difflib.get_close_matches(word, single_word_keywords, n=1, cutoff=0.80)
            if matches:
                return True

        return False

    def _get_domain_restriction_response(self):
        return {
            "response": "I'm FitBuddy, your AI fitness coach! I can help with workouts, nutrition, exercise form, and fitness goals. 💪",
            "planning_steps": [],
            "status": "restricted",
            "image_url": None,
            "nutrition_data": None,
            "memories_updated": []
        }

    def _determine_planning_steps(self, query: str, context: Dict) -> List[str]:
        steps = ["Analyzing your profile and query..."]
        query_lower = query.lower()

        if any(w in query_lower for w in ["calorie", "nutrition", "food", "eat", "diet", "meal"]):
            steps.append("Fetching nutrition data...")
        if any(w in query_lower for w in ["workout", "exercise", "plan", "routine", "training"]):
            steps.append("Building your workout plan...")
        if any(w in query_lower for w in ["show", "image", "picture", "form"]):
            steps.append("Generating exercise image...")

        steps.append("Generating personalized response...")
        return steps

    def _extract_foods_from_query(self, query: str) -> List[str]:
        foods = []
        food_keywords = [
            "egg", "banana", "milk", "chicken", "rice", "broccoli",
            "salmon", "almonds", "spinach", "apple", "orange", "carrot",
            "beef", "fish", "oats", "bread", "pasta", "beans", "lentils",
            "cheese", "yogurt", "potato", "avocado", "nuts"
        ]
        query_lower = query.lower()

        pattern = r'(\d+)\s*(g|kg|ml|l|tsp|tbsp|cup|oz|lb|pieces?)?\s+([a-z\s]+?)(?:,|and|or|\.|$)'
        matches = re.findall(pattern, query_lower)
        for match in matches:
            quantity, unit, food = match
            if food.strip():
                foods.append(f"{quantity}{unit} {food.strip()}".strip())

        if not foods:
            for keyword in food_keywords:
                if keyword in query_lower:
                    foods.append(keyword)

        return foods[:5]

    async def _calculate_nutrition(self, query: str, tools: Any) -> Dict:
        foods = self._extract_foods_from_query(query)
        if foods:
            nutrition = await tools.get_nutrition_info(foods)
            return {"items": nutrition, "summary": {
                "total_calories": sum(n.get("calories", 0) for n in nutrition),
                "total_protein": sum(n.get("protein", 0) for n in nutrition),
                "total_carbs": sum(n.get("carbs", 0) for n in nutrition),
                "total_fat": sum(n.get("fat", 0) for n in nutrition),
            }}
        return {}

    async def _create_workout_plan(self, query: str, context: Dict) -> Dict:
        profile = context.get("profile", {})
        fitness_level = profile.get("fitness_level", "beginner").lower()
        goal = profile.get("goal", "general_fitness")
        injuries = profile.get("injuries", "")

        plan = {"fitness_level": fitness_level, "goal": goal, "exercises": [], "notes": []}

        if fitness_level == "beginner":
            plan["exercises"] = [
                {"name": "Bodyweight Squats", "sets": 3, "reps": 12, "rest": "60s"},
                {"name": "Push-ups (on knees)", "sets": 3, "reps": 8, "rest": "60s"},
                {"name": "Walking Lunges", "sets": 3, "reps": 10, "rest": "45s"},
                {"name": "Plank", "sets": 3, "duration": "20-30s", "rest": "60s"},
            ]
        elif fitness_level == "intermediate":
            plan["exercises"] = [
                {"name": "Weighted Squats", "sets": 4, "reps": 10, "rest": "90s"},
                {"name": "Push-ups", "sets": 4, "reps": 12, "rest": "75s"},
                {"name": "Deadlifts", "sets": 3, "reps": 8, "rest": "2min"},
                {"name": "Pull-ups or Lat Pulldown", "sets": 3, "reps": 8, "rest": "90s"},
            ]
        else:
            plan["exercises"] = [
                {"name": "Barbell Back Squats", "sets": 5, "reps": 5, "rest": "3min"},
                {"name": "Barbell Bench Press", "sets": 5, "reps": 5, "rest": "3min"},
                {"name": "Deadlifts", "sets": 3, "reps": 3, "rest": "3min"},
                {"name": "Barbell Rows", "sets": 5, "reps": 5, "rest": "3min"},
            ]

        if goal == "weight_loss":
            plan["notes"].append("Add 20-30 min cardio 3x per week")
        elif goal == "muscle_gain":
            plan["notes"].append("Ensure high protein intake (1g per lb bodyweight)")
        if injuries:
            plan["notes"].append(f"Avoiding high-impact exercises due to: {injuries}")

        return plan

    async def _generate_image(self, query: str, tools: Any) -> str:
        return await tools.generate_fitness_image(query)

    async def _call_groq_api(self, user_query: str, context: Dict, execution_results: Dict) -> str:
        """Call Groq API using llama-3.1-8b-instant"""
        system_prompt = """You are FitBuddy, a professional, motivating AI fitness coach.
Help users with workouts, nutrition, exercise form, and fitness goals.
You MUST answer ALL nutrition questions: meals, food intake, calories, protein, carbs, fat, diet plans, supplements, water intake.
Provide clear, actionable, personalized advice. Keep responses concise (2-3 paragraphs).
Format your responses with markdown — use **bold** for key terms, bullet lists for exercises/steps.
Always be supportive, science-based, and encouraging. Add a motivational emoji at the end.

CRITICAL: If the user's memory contains health conditions (knee pain, diabetes, thyroid, BP, pregnancy, etc.),
ALWAYS adapt your advice accordingly. For knee pain: avoid jump squats, high-impact running; recommend walking, cycling, swimming.
For diabetes: focus on blood sugar-friendly foods and moderate-intensity exercise."""

        profile = context.get("profile", {})
        memory = context.get("memory", {})
        name = context.get("name", "Friend")

        context_info = f"""User: {name}
Profile: {json.dumps(profile, indent=2) if profile else "Not set up yet"}
Memory/Notes: {json.dumps(memory) if memory else "None"}
Extra context: {json.dumps(execution_results) if execution_results else "None"}

User's message: {user_query}"""

        if not self.groq_api_key or self.groq_api_key == "your_groq_api_key_here":
            return self._generate_fallback_response(user_query, context, execution_results)

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.groq_api_url,
                    headers={
                        "Authorization": f"Bearer {self.groq_api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": "llama-3.1-8b-instant",
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": context_info}
                        ],
                        "max_tokens": 1024,
                        "temperature": 0.7
                    },
                    timeout=30
                )

                if response.status_code == 200:
                    data = response.json()
                    return data["choices"][0]["message"]["content"]
                else:
                    print(f"Groq API error: {response.status_code} {response.text}")
        except Exception as e:
            print(f"Error calling Groq API: {e}")

        return self._generate_fallback_response(user_query, context, execution_results)

    def _generate_fallback_response(self, query: str, context: Dict, results: Dict) -> str:
        name = context.get("name", "Friend")
        profile = context.get("profile", {})
        goal = profile.get("goal", "general_fitness")
        fitness_level = profile.get("fitness_level", "beginner")

        responses = {
            "weight_loss": f"Hi {name}! 🔥 For weight loss, focus on a calorie deficit with cardio + strength training. Aim for 150-300 min cardio/week plus 2-3 strength sessions. Nutrition is key — track your intake and stay consistent!",
            "muscle_gain": f"Hey {name}! 💪 To build muscle, prioritize progressive overload and protein intake. As a {fitness_level}, focus on compound movements: squats, deadlifts, presses. Aim for 0.8-1g protein per lb bodyweight.",
            "general_fitness": f"Hello {name}! 🎯 A well-rounded routine includes strength training, cardio, and flexibility work. Start with 2-3 days strength + 2-3 days cardio. Listen to your body and progress gradually!"
        }

        return responses.get(goal, responses["general_fitness"])

    def _detect_memory_command(self, query: str) -> Dict:
        """
        Detect 'Remember ...' commands and extract what to save.
        Returns {"is_memory": True/False, "key": ..., "value": ..., "health_condition": ...}
        """
        query_stripped = query.strip()
        query_lower = query_stripped.lower()

        is_memory = (
            query_lower.startswith("remember") or
            "remember that" in query_lower or
            "remember i " in query_lower or
            "remember my " in query_lower
        )
        if not is_memory:
            return {"is_memory": False}

        # Strip the remember prefix to get the actual content
        for prefix in ["remember that i ", "remember that ", "remember i ", "remember my ", "remember "]:
            if query_lower.startswith(prefix):
                content = query_stripped[len(prefix):]
                break
        else:
            content = query_stripped

        content_lower = content.lower()

        # Detect health conditions — check longer/more-specific phrases first
        # to avoid "knee pain" matching inside "no knee pain" or "back pain"
        # being shadowed by an earlier hit on a shorter phrase.
        health_condition = None
        health_map = [
            # (phrase_to_look_for, canonical_key)
            ("knee pain",         "knee_pain"),
            ("knee injury",       "knee_pain"),
            ("back pain",         "back_pain"),
            ("lower back",        "back_pain"),
            ("back injury",       "back_pain"),
            ("shoulder pain",     "shoulder_pain"),
            ("shoulder injury",   "shoulder_pain"),
            ("blood pressure",    "blood_pressure"),
            ("hypertension",      "blood_pressure"),
            ("heart disease",     "heart_disease"),
            ("heart problem",     "heart_disease"),
            ("heart condition",   "heart_disease"),
            ("diabetes",          "diabetes"),
            ("diabetic",          "diabetes"),
            ("thyroid",           "thyroid"),
            ("pregnancy",         "pregnancy"),
            ("pregnant",          "pregnancy"),
            ("arthritis",         "arthritis"),
            ("bp",                "blood_pressure"),
        ]
        for phrase, cond_key in health_map:
            if phrase in content_lower:
                health_condition = cond_key
                break

        # Determine a key for the memory
        if "allerg" in content_lower:
            key = "allergy"
        elif "vegetarian" in content_lower:
            key = "diet"
        elif "vegan" in content_lower:
            key = "diet"
        elif "goal" in content_lower:
            key = "goal_note"
        elif health_condition:
            key = "health_condition"
        else:
            # Use first 2 words as key
            words = re.findall(r"\w+", content_lower)
            key = "_".join(words[:2]) if words else "note"

        return {
            "is_memory": True,
            "key": key,
            "value": content,
            "health_condition": health_condition,
        }

    async def process_request(self, user_query: str, user_context: Dict, tools: Any) -> Dict:
        response = {
            "response": "",
            "planning_steps": [],
            "status": "processing",
            "image_url": None,
            "nutrition_data": None,
            "memories_updated": [],
            "memory_saved": None,  # new field for memory confirmation
        }

        if not self._is_fitness_query(user_query):
            return self._get_domain_restriction_response()

        # ── MEMORY COMMAND DETECTION ──────────────────────────────────────────
        mem_cmd = self._detect_memory_command(user_query)
        if mem_cmd["is_memory"]:
            key = mem_cmd["key"]
            value = mem_cmd["value"]
            health_condition = mem_cmd.get("health_condition")

            # Build a friendly confirmation
            confirmation = (
                f"Got it! ✅ I'll remember that you **{value}** and take it into account "
                f"when creating your workouts and recommendations."
            )
            if health_condition:
                confirmation += (
                    f"\n\nI've also noted this under your health conditions. "
                    f"I'll make sure to suggest exercises that are safe for you."
                )

            response["response"] = confirmation
            response["status"] = "completed"
            response["planning_steps"] = ["Saving memory...", "Memory saved ✅"]
            response["memories_updated"] = [f"{key}: {value}"]
            response["memory_saved"] = {"key": key, "value": value, "health_condition": health_condition}
            return response

        # ── NORMAL FLOW ───────────────────────────────────────────────────────
        planning_steps = self._determine_planning_steps(user_query, user_context)
        response["planning_steps"] = planning_steps

        execution_results = {}
        query_lower = user_query.lower()

        # Inject memory/health context into system prompt
        memory = user_context.get("memory", {})
        if memory:
            execution_results["user_memory"] = memory

        if any(w in query_lower for w in ["calorie", "nutrition", "food", "eat", "ate", "diet", "meal", "rice", "chapati", "roti", "bread", "chicken", "egg", "banana"]):
            nutrition = await self._calculate_nutrition(user_query, tools)
            if nutrition:
                execution_results["nutrition"] = nutrition
                response["nutrition_data"] = nutrition

        if any(w in query_lower for w in ["workout", "exercise", "plan", "routine", "training"]):
            execution_results["workout"] = await self._create_workout_plan(user_query, user_context)

        if any(w in query_lower for w in ["show", "image", "picture", "how to perform", "form"]):
            image_url = await self._generate_image(user_query, tools)
            if image_url:
                execution_results["image"] = image_url
                response["image_url"] = image_url

        ai_response = await self._call_groq_api(user_query, user_context, execution_results)
        response["response"] = ai_response
        response["status"] = "completed"

        return response

    def _extract_memory_updates(self, query: str, response: str) -> List[str]:
        # This method is intentionally left empty.
        # Memory is now saved ONLY through _detect_memory_command → process_request.
        # No hardcoded or inferred values are inserted here.
        return []

    # ==================== PROGRESS INSIGHTS (additive) ====================
    # New method only. Does not alter any existing chatbot behavior above.
    # Reuses the same Groq API key/client pattern as _call_groq_api, and
    # falls back to rule-based insights the same way the chatbot does when
    # no API key is configured or the request fails.

    async def generate_progress_insights(self, summary: Dict[str, Any]) -> List[str]:
        """Generate 3-5 short personalized fitness insights from a progress summary dict."""
        if not self.groq_api_key or self.groq_api_key == "your_groq_api_key_here":
            return self._fallback_progress_insights(summary)

        system_prompt = """You are FitBuddy, a motivating AI fitness coach.
Given a short JSON summary of a user's recent fitness progress (weight trend,
workout streaks, weekly activity, and goal), write 3 to 5 short, distinct,
encouraging insights. Each insight should be one sentence, specific to the
data given, and end with a relevant emoji. Return ONLY a JSON array of
strings, nothing else."""

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.groq_api_url,
                    headers={
                        "Authorization": f"Bearer {self.groq_api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": "llama-3.1-8b-instant",
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": json.dumps(summary)}
                        ],
                        "max_tokens": 400,
                        "temperature": 0.7
                    },
                    timeout=30
                )

                if response.status_code == 200:
                    data = response.json()
                    content = data["choices"][0]["message"]["content"]
                    # Try to parse a JSON array out of the response; fall back gracefully.
                    try:
                        match = re.search(r"\[.*\]", content, re.DOTALL)
                        parsed = json.loads(match.group(0) if match else content)
                        if isinstance(parsed, list) and parsed:
                            return [str(item) for item in parsed][:5]
                    except Exception:
                        pass
                else:
                    print(f"Groq API error (insights): {response.status_code} {response.text}")
        except Exception as e:
            print(f"Error calling Groq API for insights: {e}")

        return self._fallback_progress_insights(summary)

    def _fallback_progress_insights(self, summary: Dict[str, Any]) -> List[str]:
        name = summary.get("name", "Friend").split()[0] if summary.get("name") else "Friend"
        insights = []

        weight_trend = summary.get("weight_trend", "no data yet")
        if weight_trend and weight_trend != "no data yet":
            insights.append(f"{name}, you've {weight_trend} recently — keep up the consistency! 📈")
        else:
            insights.append(f"Log a few body measurements, {name}, so we can start tracking your trend! 📏")

        streak = summary.get("current_streak", 0)
        if streak >= 7:
            insights.append(f"You're on a {streak}-day workout streak — that's serious momentum! 🔥")
        elif streak >= 1:
            insights.append(f"You're {streak} day(s) into your streak — keep it going! 💪")
        else:
            insights.append("No active streak right now — a quick workout today restarts your momentum! ⚡")

        week_workouts = summary.get("workouts_this_week", 0)
        if week_workouts >= 5:
            insights.append("Excellent consistency this week — you've hit your workout target! 🏆")
        elif week_workouts > 0:
            insights.append(f"You've logged {week_workouts} workout(s) this week — a couple more to hit your target! 🎯")
        else:
            insights.append("No workouts logged this week yet — even a short session counts! 🏃")

        goal = summary.get("goal", "general_fitness")
        if goal == "weight_loss":
            insights.append("Stay in your calorie deficit and prioritize protein to preserve muscle while losing fat. 🥗")
        elif goal == "muscle_gain":
            insights.append("Keep prioritizing progressive overload and adequate protein intake for steady gains. 🍗")
        else:
            insights.append("A balanced mix of strength, cardio, and recovery will keep your progress steady. 🧘")

        return insights[:5]

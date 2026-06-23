import httpx
import os
from typing import List, Dict, Any
from dotenv import load_dotenv
import urllib.parse

load_dotenv()

class ToolManager:
    """Manager for external tools and APIs"""
    
    def __init__(self):
        self.api_ninjas_key = os.getenv("API_NINJAS_API_KEY")
        self.pollinations_base_url = "https://image.pollinations.ai/prompt"
    
    async def get_nutrition_info(self, foods: List[str]) -> List[Dict[str, Any]]:
        """
        Get nutrition information for foods using API Ninjas
        Fallback to estimated values if API fails
        """
        nutrition_data = []
        
        for food in foods:
            try:
                async with httpx.AsyncClient() as client:
                    response = await client.get(
                        "https://api.api-ninjas.com/v1/nutrition",
                        params={"query": food},
                        headers={"X-Api-Key": self.api_ninjas_key or ""},
                        timeout=10
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        if data:
                            item = data[0]
                            nutrition_data.append({
                                "food": food,
                                "calories": round(item.get("calories", 0)),
                                "protein": round(item.get("protein_g", 0), 1),
                                "carbs": round(item.get("carbohydrates_g", 0), 1),
                                "fat": round(item.get("fat_total_g", 0), 1),
                                "fiber": round(item.get("fiber_g", 0), 1),
                                "sugar": round(item.get("sugar_g", 0), 1),
                            })
                        else:
                            nutrition_data.append(self._get_estimated_nutrition(food))
                    else:
                        nutrition_data.append(self._get_estimated_nutrition(food))
            except Exception as e:
                print(f"Error getting nutrition for {food}: {e}")
                nutrition_data.append(self._get_estimated_nutrition(food))
        
        return nutrition_data
    
    def _get_estimated_nutrition(self, food: str) -> Dict[str, Any]:
        """Fallback estimated nutrition values"""
        food_lower = food.lower()
        
        estimates = {
            "egg": {"calories": 78, "protein": 6, "carbs": 1, "fat": 5, "fiber": 0, "sugar": 0},
            "banana": {"calories": 105, "protein": 1, "carbs": 27, "fat": 0, "fiber": 3, "sugar": 14},
            "milk": {"calories": 61, "protein": 3, "carbs": 5, "fat": 3, "fiber": 0, "sugar": 5},
            "chicken": {"calories": 165, "protein": 31, "carbs": 0, "fat": 4, "fiber": 0, "sugar": 0},
            "rice": {"calories": 130, "protein": 3, "carbs": 28, "fat": 0, "fiber": 0, "sugar": 0},
            "broccoli": {"calories": 34, "protein": 4, "carbs": 7, "fat": 0, "fiber": 3, "sugar": 1},
            "salmon": {"calories": 280, "protein": 25, "carbs": 0, "fat": 17, "fiber": 0, "sugar": 0},
            "almonds": {"calories": 579, "protein": 21, "carbs": 22, "fat": 50, "fiber": 13, "sugar": 5},
            "olive_oil": {"calories": 884, "protein": 0, "carbs": 0, "fat": 100, "fiber": 0, "sugar": 0},
            "spinach": {"calories": 23, "protein": 3, "carbs": 4, "fat": 0, "fiber": 1, "sugar": 0},
        }
        
        for key, value in estimates.items():
            if key in food_lower:
                return {
                    "food": food,
                    "calories": value["calories"],
                    "protein": value["protein"],
                    "carbs": value["carbs"],
                    "fat": value["fat"],
                    "fiber": value["fiber"],
                    "sugar": value["sugar"],
                    "estimated": True
                }
        
        return {
            "food": food,
            "calories": 200,
            "protein": 15,
            "carbs": 20,
            "fat": 5,
            "fiber": 2,
            "sugar": 5,
            "estimated": True,
            "note": "Using estimated values. Please verify actual nutrition information."
        }
    
    async def generate_fitness_image(self, prompt: str) -> str:
        """
        Generate fitness image using Pollinations AI (free, no API key needed)
        Returns URL directly without HEAD check — Pollinations generates on GET request
        """
        try:
            enhanced_prompt = f"professional fitness photo: {prompt}, high quality, detailed, realistic, gym setting"
            encoded_prompt = urllib.parse.quote(enhanced_prompt)
            image_url = f"{self.pollinations_base_url}/{encoded_prompt}?width=512&height=512&nologo=true"
            return image_url
        except Exception as e:
            print(f"Error generating image URL: {e}")
            return ""
    
    async def validate_nutrition_values(self, nutrition: Dict[str, float]) -> Dict[str, str]:
        """Validate nutrition values and provide recommendations"""
        recommendations = {}
        
        calories = nutrition.get("calories", 0)
        protein = nutrition.get("protein", 0)
        carbs = nutrition.get("carbs", 0)
        fat = nutrition.get("fat", 0)
        
        total = calories if calories > 0 else 1
        protein_percent = (protein * 4 / total * 100) if total > 0 else 0
        carbs_percent = (carbs * 4 / total * 100) if total > 0 else 0
        fat_percent = (fat * 9 / total * 100) if total > 0 else 0
        
        if protein_percent < 20:
            recommendations["protein"] = "Low protein content. Consider adding protein sources."
        elif protein_percent > 40:
            recommendations["protein"] = "High protein content. Good for muscle building."
        
        if carbs_percent > 60:
            recommendations["carbs"] = "High carbohydrate content. Good for energy."
        
        if fat_percent > 40:
            recommendations["fat"] = "High fat content. Monitor intake for calorie goals."
        
        return recommendations

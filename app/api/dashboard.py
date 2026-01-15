from fastapi import APIRouter, Depends, HTTPException, status
from typing import Dict, Any
from datetime import datetime, timedelta
import random

router = APIRouter()

@router.get("/summary", response_model=Dict[str, Any])
async def get_dashboard_summary():
    """
    Get an enhanced summary of the user's progress for the dashboard.
    In a production app, this would fetch data from the database based on the current user.
    This version includes more realistic data with trends, achievements, and recommendations.
    """
    
    today = datetime.now()
    
    # Weekly calories with more realistic variation
    weekly_calories = []
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    base_calories = [2100, 1950, 2250, 2000, 2300, 1800, 2050]
    
    for i, day in enumerate(days):
        variation = random.randint(-100, 100)
        weekly_calories.append({
            "day": day,
            "calories": base_calories[i] + variation,
            "protein": random.randint(100, 160),
            "carbs": random.randint(200, 280),
            "fat": random.randint(50, 85)
        })
    
    # Calculate streak (consecutive days meeting goal)
    streak_days = random.randint(3, 15)
    
    # Today's meals with timestamps
    todays_meals = [
        {
            "id": 1,
            "name": "Oatmeal with Berries",
            "type": "breakfast",
            "time": "08:30",
            "calories": 350,
            "protein": 12,
            "carbs": 58,
            "fat": 8
        },
        {
            "id": 2,
            "name": "Grilled Chicken Salad",
            "type": "lunch",
            "time": "13:00",
            "calories": 450,
            "protein": 45,
            "carbs": 35,
            "fat": 15
        },
        {
            "id": 3,
            "name": "Greek Yogurt & Almonds",
            "type": "snack",
            "time": "16:30",
            "calories": 280,
            "protein": 18,
            "carbs": 25,
            "fat": 12
        }
    ]
    
    # Calculate totals from meals
    total_calories = sum(meal["calories"] for meal in todays_meals)
    total_protein = sum(meal["protein"] for meal in todays_meals)
    total_carbs = sum(meal["carbs"] for meal in todays_meals)
    total_fat = sum(meal["fat"] for meal in todays_meals)
    
    # Achievements
    achievements = [
        {
            "id": 1,
            "title": "Week Warrior",
            "description": "7 days streak!",
            "icon": "🔥",
            "unlocked": streak_days >= 7
        },
        {
            "id": 2,
            "title": "Protein Pro",
            "description": "Met protein goal 5 days in a row",
            "icon": "💪",
            "unlocked": True
        },
        {
            "id": 3,
            "title": "Hydration Hero",
            "description": "Drink 2.5L of water daily for a week",
            "icon": "💧",
            "unlocked": False
        }
    ]
    
    # Smart recommendations
    recommendations = []
    remaining_calories = 2200 - total_calories
    
    if remaining_calories > 400:
        recommendations.append({
            "type": "meal",
            "title": "Add a healthy dinner",
            "message": f"You have {remaining_calories} calories remaining for today",
            "icon": "🍽️"
        })
    
    if total_protein < 140:
        recommendations.append({
            "type": "nutrition",
            "title": "Boost your protein",
            "message": f"Add {140 - total_protein}g more protein to meet your goal",
            "icon": "🥩"
        })

    return {
        "daily_summary": {
            "calories_consumed": total_calories,
            "calories_goal": 2200,
            "calories_remaining": max(0, 2200 - total_calories),
            "protein_consumed": total_protein,
            "protein_goal": 140,
            "carbs_consumed": total_carbs,
            "carbs_goal": 250,
            "fat_consumed": total_fat,
            "fat_goal": 70,
            "water_intake": random.randint(1500, 2200),
            "water_goal": 2500,
            "steps": random.randint(5000, 9500),
            "steps_goal": 10000
        },
        "weekly_progress": weekly_calories,
        "streak_days": streak_days,
        "best_streak": max(streak_days, random.randint(streak_days, streak_days + 5)),
        "weight_current": 75.5,
        "weight_start": 80.0,
        "weight_goal": 70.0,
        "weight_change": -4.5,
        "todays_meals": todays_meals,
        "next_meal": {
            "name": "Salmon with Quinoa",
            "time": "19:30",
            "calories": 520,
            "type": "dinner"
        },
        "achievements": achievements,
        "recommendations": recommendations,
        "last_updated": today.isoformat()
    }

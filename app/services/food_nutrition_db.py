"""
Food Nutrition Database
Maps food names to their nutrition values per 100g
"""
from typing import Dict, Optional

class FoodNutritionDB:
    """Database of food nutrition information per 100g"""
    
    # Nutrition data per 100g for each food
    NUTRITION_DATA: Dict[str, Dict[str, float]] = {
        "apple": {
            "calories": 52,
            "protein": 0.3,
            "carbohydrates": 14,
            "fat": 0.2,
            "fiber": 2.4,
            "sugar": 10.4,
            "sodium": 1,
        },
        "banana": {
            "calories": 89,
            "protein": 1.1,
            "carbohydrates": 23,
            "fat": 0.3,
            "fiber": 2.6,
            "sugar": 12.2,
            "sodium": 1,
        },
        "beetroot": {
            "calories": 43,
            "protein": 1.6,
            "carbohydrates": 10,
            "fat": 0.2,
            "fiber": 2.8,
            "sugar": 7,
            "sodium": 78,
        },
        "bell pepper": {
            "calories": 31,
            "protein": 1,
            "carbohydrates": 7,
            "fat": 0.3,
            "fiber": 2.5,
            "sugar": 4.2,
            "sodium": 4,
        },
        "cabbage": {
            "calories": 25,
            "protein": 1.3,
            "carbohydrates": 6,
            "fat": 0.1,
            "fiber": 2.5,
            "sugar": 3.2,
            "sodium": 18,
        },
        "capsicum": {
            "calories": 31,
            "protein": 1,
            "carbohydrates": 7,
            "fat": 0.3,
            "fiber": 2.5,
            "sugar": 4.2,
            "sodium": 4,
        },
        "carrot": {
            "calories": 41,
            "protein": 0.9,
            "carbohydrates": 10,
            "fat": 0.2,
            "fiber": 2.8,
            "sugar": 4.7,
            "sodium": 69,
        },
        "cauliflower": {
            "calories": 25,
            "protein": 1.9,
            "carbohydrates": 5,
            "fat": 0.3,
            "fiber": 2,
            "sugar": 1.9,
            "sodium": 30,
        },
        "chilli pepper": {
            "calories": 40,
            "protein": 1.9,
            "carbohydrates": 9,
            "fat": 0.4,
            "fiber": 1.5,
            "sugar": 5.3,
            "sodium": 7,
        },
        "corn": {
            "calories": 86,
            "protein": 3.3,
            "carbohydrates": 19,
            "fat": 1.2,
            "fiber": 2.7,
            "sugar": 3.2,
            "sodium": 15,
        },
        "cucumber": {
            "calories": 16,
            "protein": 0.7,
            "carbohydrates": 4,
            "fat": 0.1,
            "fiber": 0.5,
            "sugar": 1.7,
            "sodium": 2,
        },
        "eggplant": {
            "calories": 25,
            "protein": 1,
            "carbohydrates": 6,
            "fat": 0.2,
            "fiber": 3,
            "sugar": 3.5,
            "sodium": 2,
        },
        "garlic": {
            "calories": 149,
            "protein": 6.4,
            "carbohydrates": 33,
            "fat": 0.5,
            "fiber": 2.1,
            "sugar": 1,
            "sodium": 17,
        },
        "ginger": {
            "calories": 80,
            "protein": 1.8,
            "carbohydrates": 18,
            "fat": 0.8,
            "fiber": 2,
            "sugar": 1.7,
            "sodium": 13,
        },
        "grapes": {
            "calories": 69,
            "protein": 0.7,
            "carbohydrates": 18,
            "fat": 0.2,
            "fiber": 0.9,
            "sugar": 16,
            "sodium": 3,
        },
        "jalepeno": {
            "calories": 29,
            "protein": 1.3,
            "carbohydrates": 7,
            "fat": 0.4,
            "fiber": 2.8,
            "sugar": 4.1,
            "sodium": 3,
        },
        "kiwi": {
            "calories": 61,
            "protein": 1.1,
            "carbohydrates": 15,
            "fat": 0.5,
            "fiber": 3,
            "sugar": 9,
            "sodium": 3,
        },
        "lemon": {
            "calories": 29,
            "protein": 1.1,
            "carbohydrates": 9,
            "fat": 0.3,
            "fiber": 2.8,
            "sugar": 2.5,
            "sodium": 2,
        },
        "lettuce": {
            "calories": 15,
            "protein": 1.4,
            "carbohydrates": 3,
            "fat": 0.2,
            "fiber": 1.3,
            "sugar": 0.8,
            "sodium": 28,
        },
        "mango": {
            "calories": 60,
            "protein": 0.8,
            "carbohydrates": 15,
            "fat": 0.4,
            "fiber": 1.6,
            "sugar": 14,
            "sodium": 1,
        },
        "onion": {
            "calories": 40,
            "protein": 1.1,
            "carbohydrates": 9,
            "fat": 0.1,
            "fiber": 1.7,
            "sugar": 4.2,
            "sodium": 4,
        },
        "orange": {
            "calories": 47,
            "protein": 0.9,
            "carbohydrates": 12,
            "fat": 0.1,
            "fiber": 2.4,
            "sugar": 9.4,
            "sodium": 0,
        },
        "paprika": {
            "calories": 282,
            "protein": 14,
            "carbohydrates": 54,
            "fat": 13,
            "fiber": 35,
            "sugar": 10,
            "sodium": 28,
        },
        "pear": {
            "calories": 57,
            "protein": 0.4,
            "carbohydrates": 15,
            "fat": 0.1,
            "fiber": 3.1,
            "sugar": 10,
            "sodium": 1,
        },
        "peas": {
            "calories": 81,
            "protein": 5.4,
            "carbohydrates": 14,
            "fat": 0.4,
            "fiber": 5.1,
            "sugar": 6,
            "sodium": 5,
        },
        "pineapple": {
            "calories": 50,
            "protein": 0.5,
            "carbohydrates": 13,
            "fat": 0.1,
            "fiber": 1.4,
            "sugar": 10,
            "sodium": 1,
        },
        "pomegranate": {
            "calories": 83,
            "protein": 1.7,
            "carbohydrates": 19,
            "fat": 1.2,
            "fiber": 4,
            "sugar": 14,
            "sodium": 3,
        },
        "potato": {
            "calories": 77,
            "protein": 2,
            "carbohydrates": 17,
            "fat": 0.1,
            "fiber": 2.2,
            "sugar": 0.8,
            "sodium": 6,
        },
        "raddish": {
            "calories": 16,
            "protein": 0.7,
            "carbohydrates": 3,
            "fat": 0.1,
            "fiber": 1.6,
            "sugar": 1.9,
            "sodium": 39,
        },
        "soy beans": {
            "calories": 173,
            "protein": 17,
            "carbohydrates": 10,
            "fat": 9,
            "fiber": 6,
            "sugar": 3,
            "sodium": 2,
        },
        "spinach": {
            "calories": 23,
            "protein": 2.9,
            "carbohydrates": 4,
            "fat": 0.4,
            "fiber": 2.2,
            "sugar": 0.4,
            "sodium": 79,
        },
        "sweetcorn": {
            "calories": 86,
            "protein": 3.3,
            "carbohydrates": 19,
            "fat": 1.2,
            "fiber": 2.7,
            "sugar": 3.2,
            "sodium": 15,
        },
        "sweetpotato": {
            "calories": 86,
            "protein": 1.6,
            "carbohydrates": 20,
            "fat": 0.1,
            "fiber": 3,
            "sugar": 4.2,
            "sodium": 54,
        },
        "tomato": {
            "calories": 18,
            "protein": 0.9,
            "carbohydrates": 4,
            "fat": 0.2,
            "fiber": 1.2,
            "sugar": 2.6,
            "sodium": 5,
        },
        "turnip": {
            "calories": 28,
            "protein": 0.9,
            "carbohydrates": 6,
            "fat": 0.1,
            "fiber": 1.8,
            "sugar": 3.8,
            "sodium": 67,
        },
        "watermelon": {
            "calories": 30,
            "protein": 0.6,
            "carbohydrates": 8,
            "fat": 0.2,
            "fiber": 0.4,
            "sugar": 6,
            "sodium": 1,
        },
    }
    
    @classmethod
    def get_nutrition(cls, food_name: str, quantity: float = 100.0) -> Optional[Dict[str, float]]:
        """
        Get nutrition information for a food item.
        
        Args:
            food_name: Name of the food (normalized to lowercase)
            quantity: Quantity in grams (default 100g)
        
        Returns:
            Dictionary with nutrition values scaled by quantity, or None if food not found
        """
        # Normalize food name
        food_key = food_name.lower().strip()
        
        # Handle variations
        food_mappings = {
            "bell pepper": "bell pepper",
            "capsicum": "bell pepper",  # Same as bell pepper
            "chilli pepper": "chilli pepper",
            "jalepeno": "jalepeno",
            "jalapeño": "jalepeno",
            "sweetpotato": "sweetpotato",
            "sweet potato": "sweetpotato",
            "soy beans": "soy beans",
            "soybeans": "soy beans",
            "soy bean": "soy beans",
        }
        
        food_key = food_mappings.get(food_key, food_key)
        
        if food_key not in cls.NUTRITION_DATA:
            return None
        
        # Get base nutrition (per 100g)
        base_nutrition = cls.NUTRITION_DATA[food_key].copy()
        
        # Scale by quantity
        scale = quantity / 100.0
        scaled_nutrition = {
            key: round(value * scale, 2) if value is not None else None
            for key, value in base_nutrition.items()
        }
        
        return scaled_nutrition
    
    @classmethod
    def get_all_food_names(cls) -> list:
        """Get list of all available food names"""
        return list(cls.NUTRITION_DATA.keys())


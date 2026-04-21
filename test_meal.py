#!/usr/bin/env python3
"""Test meal generation"""

import os
from app import generate_meal_plan_spoonacular

def test_meal_generation():
    print("Testing meal generation...")
    print("=" * 50)
    
    # Test with different diet types
    diet_types = ['veg', 'vegan', 'non-veg']
    
    for diet in diet_types:
        print(f"\nTesting {diet.upper()} diet:")
        print("-" * 30)
        
        try:
            result = generate_meal_plan_spoonacular(diet, 2000)
            print(f"✅ SUCCESS: Generated {len(result['meals'])} meals")
            
            for i, meal in enumerate(result['meals'], 1):
                print(f"{i}. {meal['title']} ({meal['type']})")
                print(f"   Ingredients: {len(meal['ingredients'])} items")
                print(f"   Steps: {len(meal['steps'])} steps")
                print(f"   Source: {meal['sourceUrl']}")
                print()
                
        except Exception as e:
            print(f"❌ ERROR: {e}")
            print()

if __name__ == "__main__":
    test_meal_generation()



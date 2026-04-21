#!/usr/bin/env python3
"""
Diet Planner Application Test Script
Tests all major functionality to ensure everything works correctly
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test all required imports"""
    try:
        import flask
        from flask import Flask, render_template, request, session
        import mysql.connector
        from werkzeug.security import generate_password_hash, check_password_hash
        from dotenv import load_dotenv
        import openai
        import requests
        print("✅ All imports successful")
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def test_database_connection():
    """Test database connection"""
    try:
        from dotenv import load_dotenv
        load_dotenv()

        import mysql.connector
        db = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "diet_planner")
        )

        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT 1 as test")
        result = cursor.fetchone()
        cursor.close()
        db.close()

        if result and result['test'] == 1:
            print("✅ Database connection successful")
            return True
        else:
            print("❌ Database query failed")
            return False
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

def test_api_keys():
    """Test API keys are configured"""
    from dotenv import load_dotenv
    load_dotenv()

    spoonacular_key = os.getenv("SPOONACULAR_API_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")

    if spoonacular_key and len(spoonacular_key) > 10:
        print("✅ Spoonacular API key configured")
    else:
        print("⚠️ Spoonacular API key not configured or too short")

    if openai_key and len(openai_key) > 10:
        print("✅ OpenAI API key configured")
    else:
        print("⚠️ OpenAI API key not configured or too short")

    return True

def test_fallback_meal_generation():
    """Test fallback meal plan generation"""
    try:
        from app import generate_fallback_meal_plan

        result = generate_fallback_meal_plan("veg", 2000, None, "normal")

        if result and "meals" in result and "nutrients" in result:
            print(f"✅ Fallback meal generation successful - {len(result['meals'])} meals generated")
            return True
        else:
            print("❌ Fallback meal generation failed")
            return False
    except Exception as e:
        print(f"❌ Fallback meal generation error: {e}")
        return False

def main():
    """Run all tests"""
    print("🔍 Running Diet Planner Application Tests...\n")

    tests = [
        ("Import Test", test_imports),
        ("Database Connection", test_database_connection),
        ("API Keys", test_api_keys),
        ("Fallback Meal Generation", test_fallback_meal_generation),
    ]

    results = []
    for test_name, test_func in tests:
        print(f"\n📋 {test_name}:")
        success = test_func()
        results.append((test_name, success))

    print("\n" + "="*50)
    print("📊 TEST RESULTS SUMMARY:")
    all_passed = True
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"  {test_name}: {status}")
        if not success:
            all_passed = False

    print("="*50)
    if all_passed:
        print("🎉 All tests passed! Your application should work correctly.")
        print("\n🚀 You can now:")
        print("   • Login to your application")
        print("   • Generate meal plans (will use fallback if API fails)")
        print("   • Use the AI chatbot for diet advice")
        print("   • Track your progress")
    else:
        print("⚠️ Some tests failed. Please check the errors above.")

    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

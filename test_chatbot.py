#!/usr/bin/env python3
"""
Simple test script to verify chatbot functionality
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_openai_connection():
    """Test OpenAI API connection"""
    try:
        import openai
        openai.api_key = os.getenv("OPENAI_API_KEY")
        
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "Say hello"}
            ],
            max_tokens=50,
        )
        
        print("✅ OpenAI API connection successful!")
        print(f"Response: {response.choices[0].message.content}")
        return True
        
    except Exception as e:
        print(f"❌ OpenAI API Error: {e}")
        return False

def test_fallback_responses():
    """Test fallback response system"""
    # Import the function from our app
    import sys
    sys.path.append('.')
    
    try:
        from app import get_ai_chatbot_response
        
        test_messages = [
            "hey",
            "tell me about today's diet", 
            "weight loss tips",
            "what should I eat for breakfast"
        ]
        
        print("\n🧪 Testing fallback responses:")
        for msg in test_messages:
            result = get_ai_chatbot_response(msg)
            print(f"Q: {msg}")
            print(f"A: {result['response'][:100]}...")
            print(f"Type: {result['type']}\n")
            
    except Exception as e:
        print(f"❌ Fallback test error: {e}")

if __name__ == "__main__":
    print("🔍 Testing Chatbot Functionality\n")
    
    # Test OpenAI connection
    api_works = test_openai_connection()
    
    # Test fallback system
    test_fallback_responses()
    
    if api_works:
        print("✅ All systems working!")
    else:
        print("⚠️  OpenAI API not working, but fallbacks should handle requests")

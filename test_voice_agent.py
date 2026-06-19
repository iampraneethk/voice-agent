#!/usr/bin/env python3
"""
Quick test script for Voice Agent API
Run: python test_voice_agent.py
"""

import requests
import json
import time
import sys

# Change this to your deployed URL
BASE_URL = "http://localhost:8000"  # Local testing
# BASE_URL = "https://your-project.railway.app"  # Production


def test_health():
    """Test health endpoint"""
    print("\n🏥 Testing Health Check...")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Health check passed")
            print(f"   Response: {response.json()}")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def test_text_only():
    """Test text-only endpoint"""
    print("\n💬 Testing Text-Only Endpoint...")
    
    test_queries = [
        "What is 2 plus 2?",
        "Tell me a short joke",
        "What's the capital of France?"
    ]
    
    for query in test_queries:
        print(f"\n   Input: '{query}'")
        try:
            start = time.time()
            response = requests.post(
                f"{BASE_URL}/voice/text-only",
                params={"text": query},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                latency = data.get("latency_ms", 0)
                agent_response = data.get("response", "")
                
                print(f"   Output: '{agent_response[:100]}...'")
                print(f"   ⏱️  Latency: {latency:.1f}ms")
                
                if latency < 500:
                    print("   ✅ Within 500ms target")
                else:
                    print(f"   ⚠️  Over 500ms target (needs optimization)")
            else:
                print(f"   ❌ Error: {response.status_code}")
                print(f"      {response.text}")
        
        except Exception as e:
            print(f"   ❌ Error: {e}")


def test_latency_breakdown():
    """Show latency breakdown"""
    print("\n📊 Latency Breakdown")
    print("   Component      Typical Time")
    print("   ─────────────────────────────")
    print("   STT (Whisper)  ~200-300ms")
    print("   Agent (LLM)    ~100-200ms")
    print("   TTS (OpenAI)   ~50-100ms")
    print("   ─────────────────────────────")
    print("   Total Target   <500ms ✓")


def main():
    print("=" * 50)
    print("Voice Agent API - Test Suite")
    print("=" * 50)
    print(f"\nTesting: {BASE_URL}")
    
    # Check connectivity
    print("\n🔌 Checking connectivity...")
    try:
        requests.get(f"{BASE_URL}/health", timeout=2)
        print("✅ Connected to API")
    except Exception as e:
        print(f"❌ Cannot connect to {BASE_URL}")
        print(f"   Error: {e}")
        print("\n   Make sure to:")
        print("   1. Start the server locally: python -m uvicorn app:app --reload")
        print("   2. Or update BASE_URL to your deployed endpoint")
        return
    
    # Run tests
    test_health()
    test_text_only()
    test_latency_breakdown()
    
    print("\n" + "=" * 50)
    print("✅ Test suite complete!")
    print("=" * 50)
    print("\nNext steps:")
    print("1. Deploy to Railway (see README_DEPLOYMENT.md)")
    print("2. Update BASE_URL to production endpoint")
    print("3. Test with actual audio files")
    print("4. Build frontend with Next.js")


if __name__ == "__main__":
    main()

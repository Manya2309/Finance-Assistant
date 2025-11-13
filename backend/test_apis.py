#!/usr/bin/env python3
"""
Simple API Testing Script for AI Finance Assistant
Run this script to test if your APIs are working correctly.
"""

import requests
import json
import time
from datetime import datetime

# Configuration
BASE_URL = "http://localhost:8000"
TEST_USER_ID = "test_user"

def print_header(title):
    """Print a formatted header"""
    print("\n" + "="*60)
    print(f"🧪 {title}")
    print("="*60)

def print_success(message):
    """Print success message"""
    print(f"✅ {message}")

def print_error(message):
    """Print error message"""
    print(f"❌ {message}")

def print_info(message):
    """Print info message"""
    print(f"ℹ️  {message}")

def test_health_endpoint():
    """Test the health endpoint"""
    print_header("Testing Health Endpoint")
    
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            print_success(f"Health check passed!")
            print_info(f"Status: {data.get('status', 'unknown')}")
            print_info(f"Timestamp: {data.get('timestamp', 'unknown')}")
            return True
        else:
            print_error(f"Health check failed with status code: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print_error("Cannot connect to the server. Make sure the backend is running on port 8000.")
        return False
    except requests.exceptions.Timeout:
        print_error("Request timed out. Server might be slow to respond.")
        return False
    except Exception as e:
        print_error(f"Unexpected error: {str(e)}")
        return False

def test_chat_endpoint(message):
    """Test the chat endpoint with a specific message"""
    print_header(f"Testing Chat Endpoint: '{message}'")
    
    try:
        data = {
            "user_id": TEST_USER_ID,
            "message": message
        }
        
        response = requests.post(
            f"{BASE_URL}/api/chat", 
            json=data, 
            timeout=30  # Longer timeout for AI processing
        )
        
        if response.status_code == 200:
            result = response.json()
            print_success("Chat request successful!")
            print_info(f"User ID: {result.get('user_id', 'unknown')}")
            print_info(f"Timestamp: {result.get('timestamp', 'unknown')}")
            print_info(f"Response: {result.get('response', 'No response')[:100]}...")
            return True
        else:
            print_error(f"Chat request failed with status code: {response.status_code}")
            try:
                error_data = response.json()
                print_error(f"Error details: {error_data}")
            except:
                print_error(f"Error response: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print_error("Cannot connect to the server. Make sure the backend is running on port 8000.")
        return False
    except requests.exceptions.Timeout:
        print_error("Request timed out. AI processing might be taking too long.")
        return False
    except Exception as e:
        print_error(f"Unexpected error: {str(e)}")
        return False

def test_fi_mcp_connection():
    """Test connection to Fi MCP server"""
    print_header("Testing Fi MCP Server Connection")
    
    try:
        # Test if Fi MCP server is running
        response = requests.get("http://localhost:8080/health", timeout=5)
        
        if response.status_code == 200:
            print_success("Fi MCP server is running!")
            return True
        else:
            print_error(f"Fi MCP server responded with status code: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print_error("Cannot connect to Fi MCP server. Make sure it's running on port 8080.")
        print_info("To start Fi MCP server: cd fi-mcp-dev && set FI_MCP_PORT=8080 && go run .")
        return False
    except Exception as e:
        print_error(f"Unexpected error: {str(e)}")
        return False

def run_comprehensive_tests():
    """Run all tests"""
    print_header("🚀 AI Finance Assistant - API Testing Suite")
    print_info(f"Testing server at: {BASE_URL}")
    print_info(f"Test user ID: {TEST_USER_ID}")
    print_info(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Track test results
    test_results = []
    
    # Test 1: Health endpoint
    test_results.append(("Health Endpoint", test_health_endpoint()))
    
    # Test 2: Fi MCP connection
    test_results.append(("Fi MCP Connection", test_fi_mcp_connection()))
    
    # Test 3: Chat endpoint with different messages
    test_messages = [
        "What's my net worth?",
        "How are my investments performing?",
        "Give me budget advice",
        "What should I do with my savings?"
    ]
    
    for message in test_messages:
        test_results.append((f"Chat: {message[:30]}...", test_chat_endpoint(message)))
        time.sleep(1)  # Small delay between requests
    
    # Print summary
    print_header("📊 Test Results Summary")
    
    passed = 0
    total = len(test_results)
    
    for test_name, result in test_results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
        if result:
            passed += 1
    
    print(f"\n📈 Results: {passed}/{total} tests passed")
    
    if passed == total:
        print_success("🎉 All tests passed! Your AI Finance Assistant is working correctly.")
    else:
        print_error(f"⚠️  {total - passed} test(s) failed. Check the errors above.")
        
    return passed == total

def main():
    """Main function"""
    try:
        success = run_comprehensive_tests()
        
        if success:
            print("\n🎯 Next Steps:")
            print("1. Open http://localhost:3000 to use the web interface")
            print("2. Open http://localhost:8000/docs to explore the API")
            print("3. Try the test scripts in API_TESTING_GUIDE.md")
        else:
            print("\n🔧 Troubleshooting:")
            print("1. Make sure all servers are running")
            print("2. Check the error messages above")
            print("3. Refer to BEGINNER_GUIDE.md for setup instructions")
            
    except KeyboardInterrupt:
        print("\n\n⏹️  Testing interrupted by user.")
    except Exception as e:
        print_error(f"Unexpected error in main: {str(e)}")

if __name__ == "__main__":
    main()

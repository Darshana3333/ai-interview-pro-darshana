import requests
import time
import sys

BASE_URL = "http://localhost:8000"

def test_signup_and_verify():
    print("Step 1: Signing up...")
    signup_data = {
        "username": f"testuser_{int(time.time())}",
        "email": f"test_{int(time.time())}@example.com",
        "password": "testpassword123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/signup", json=signup_data)
        if response.status_code != 200:
            print(f"Signup failed: {response.json()}")
            return
        
        print("Signup successful. Please check the backend console for the 6-digit code.")
        print("Note: In a mock environment, we can't easily programmatically 'read' the console output.")
        print("Please enter the code from the console here to proceed with verification:")
        
        code = input("> ")
        
        print(f"Step 2: Verifying with code {code}...")
        verify_response = requests.get(f"{BASE_URL}/verify-email?token={code}")
        
        if verify_response.status_code == 200:
            print(f"Verification successful: {verify_response.json()}")
        else:
            print(f"Verification failed: {verify_response.json()}")
            
    except Exception as e:
        print(f"Error during test: {e}")

if __name__ == "__main__":
    test_signup_and_verify()

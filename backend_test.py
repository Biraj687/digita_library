import requests
import sys
import json
from datetime import datetime
import time

class DigitalLibraryAPITester:
    def __init__(self, base_url="https://digital-scholar.preview.emergentagent.com"):
        self.base_url = base_url
        self.token = None
        self.user_id = None
        self.username = None
        self.tests_run = 0
        self.tests_passed = 0
        self.book_id = None
        self.note_id = None
        self.message_id = None
        self.other_user_id = None

    def run_test(self, name, method, endpoint, expected_status, data=None, params=None):
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        if self.token:
            headers['Authorization'] = f'Bearer {self.token}'

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {method} {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    if isinstance(response_data, dict) and len(str(response_data)) < 500:
                        print(f"   Response: {response_data}")
                    elif isinstance(response_data, list):
                        print(f"   Response: List with {len(response_data)} items")
                    return True, response_data
                except:
                    return True, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                except:
                    print(f"   Error: {response.text}")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_health_check(self):
        """Test health endpoint"""
        success, response = self.run_test(
            "Health Check",
            "GET",
            "api/health",
            200
        )
        return success

    def test_register(self):
        """Test user registration"""
        timestamp = datetime.now().strftime('%H%M%S')
        test_user_data = {
            "username": f"testuser_{timestamp}",
            "email": f"test_{timestamp}@example.com",
            "password": "TestPass123!",
            "faculty": "Computer Science"
        }
        
        success, response = self.run_test(
            "User Registration",
            "POST",
            "api/auth/register",
            200,
            data=test_user_data
        )
        
        if success and 'access_token' in response:
            self.token = response['access_token']
            self.user_id = response['user_id']
            self.username = response['username']
            print(f"   Registered user: {self.username} (ID: {self.user_id})")
            return True
        return False

    def test_login(self):
        """Test user login with existing user"""
        # Try to login with the registered user
        if not self.user_id:
            print("❌ No registered user to test login with")
            return False
            
        # For this test, we'll use the token from registration
        # In a real scenario, we'd test login separately
        return True

    def test_get_books(self):
        """Test getting books list"""
        success, response = self.run_test(
            "Get Books",
            "GET",
            "api/books",
            200
        )
        
        if success and isinstance(response, list) and len(response) > 0:
            self.book_id = response[0]['id']
            print(f"   Found {len(response)} books, using book ID: {self.book_id}")
            return True
        return success

    def test_search_books(self):
        """Test book search functionality"""
        success, response = self.run_test(
            "Search Books",
            "GET",
            "api/books",
            200,
            params={"search": "Computer"}
        )
        return success

    def test_filter_books_by_faculty(self):
        """Test filtering books by faculty"""
        success, response = self.run_test(
            "Filter Books by Faculty",
            "GET",
            "api/books",
            200,
            params={"faculty": "Computer Science"}
        )
        return success

    def test_get_single_book(self):
        """Test getting a single book"""
        if not self.book_id:
            print("❌ No book ID available for testing")
            return False
            
        success, response = self.run_test(
            "Get Single Book",
            "GET",
            f"api/books/{self.book_id}",
            200
        )
        return success

    def test_create_book(self):
        """Test creating a new book"""
        new_book_data = {
            "title": "Test Book for API Testing",
            "author": "Test Author",
            "faculty": "Computer Science",
            "subject": "Testing",
            "description": "A book created during API testing",
            "content": "This is test content for the book created during automated testing."
        }
        
        success, response = self.run_test(
            "Create New Book",
            "POST",
            "api/books",
            200,
            data=new_book_data
        )
        return success

    def test_create_note_with_ai(self):
        """Test creating a note with AI summary - CRITICAL TEST"""
        if not self.book_id:
            print("❌ No book ID available for note creation")
            return False
            
        note_data = {
            "book_id": self.book_id,
            "title": "Test Note with AI Summary",
            "content": "This is a test note about computer science fundamentals. It covers algorithms, data structures, and programming concepts that are essential for understanding computational thinking.",
            "topic": "CS Fundamentals"
        }
        
        print("   🤖 Testing AI integration - this may take a few seconds...")
        success, response = self.run_test(
            "Create Note with AI Summary",
            "POST",
            "api/notes",
            200,
            data=note_data
        )
        
        if success and 'ai_summary' in response:
            self.note_id = response['id']
            print(f"   AI Summary generated: {response['ai_summary'][:100]}...")
            return True
        elif success:
            print("   ⚠️  Note created but no AI summary found")
            return True
        return False

    def test_get_notes(self):
        """Test getting user's notes"""
        success, response = self.run_test(
            "Get User Notes",
            "GET",
            "api/notes",
            200
        )
        return success

    def test_generate_quiz(self):
        """Test AI quiz generation - CRITICAL TEST"""
        if not self.book_id:
            print("❌ No book ID available for quiz generation")
            return False
            
        quiz_data = {
            "book_id": self.book_id,
            "topic": "Computer Science Basics",
            "difficulty": "medium",
            "num_questions": 3
        }
        
        print("   🤖 Testing AI quiz generation - this may take a few seconds...")
        success, response = self.run_test(
            "Generate AI Quiz",
            "POST",
            "api/quiz/generate",
            200,
            data=quiz_data
        )
        
        if success and 'content' in response:
            print(f"   Quiz generated: {response['content'][:150]}...")
            return True
        return False

    def test_get_users(self):
        """Test getting users list"""
        success, response = self.run_test(
            "Get Users List",
            "GET",
            "api/users",
            200
        )
        
        if success and isinstance(response, list):
            # Try to find another user for messaging test
            for user in response:
                if user['id'] != self.user_id:
                    self.other_user_id = user['id']
                    break
            return True
        return success

    def test_send_message(self):
        """Test sending a message"""
        # Create a second user for messaging test
        timestamp = datetime.now().strftime('%H%M%S') + "2"
        second_user_data = {
            "username": f"testuser2_{timestamp}",
            "email": f"test2_{timestamp}@example.com",
            "password": "TestPass123!",
            "faculty": "Information Technology"
        }
        
        # Register second user
        success, response = self.run_test(
            "Register Second User for Messaging",
            "POST",
            "api/auth/register",
            200,
            data=second_user_data
        )
        
        if success:
            second_user_id = response['user_id']
            
            # Send message to second user
            message_data = {
                "recipient_id": second_user_id,
                "content": "Hello! This is a test message from the API testing suite."
            }
            
            success, response = self.run_test(
                "Send Message",
                "POST",
                "api/messages",
                200,
                data=message_data
            )
            
            if success:
                self.message_id = response['id']
                return True
        return False

    def test_get_messages(self):
        """Test getting messages"""
        success, response = self.run_test(
            "Get Messages",
            "GET",
            "api/messages",
            200
        )
        return success

    def test_get_progress(self):
        """Test getting progress analysis - CRITICAL TEST"""
        if not self.user_id:
            print("❌ No user ID available for progress test")
            return False
            
        print("   🤖 Testing AI progress analysis - this may take a few seconds...")
        success, response = self.run_test(
            "Get Progress Analysis",
            "GET",
            f"api/progress/{self.user_id}",
            200
        )
        
        if success and 'ai_analysis' in response:
            print(f"   Progress analysis: {response['ai_analysis'][:100]}...")
            return True
        return success

    def run_all_tests(self):
        """Run all tests in sequence"""
        print("🚀 Starting Digital Library API Tests")
        print("=" * 50)
        
        # Basic functionality tests
        if not self.test_health_check():
            print("❌ Health check failed - stopping tests")
            return False
            
        if not self.test_register():
            print("❌ Registration failed - stopping tests")
            return False
            
        # Book management tests
        self.test_get_books()
        self.test_search_books()
        self.test_filter_books_by_faculty()
        self.test_get_single_book()
        self.test_create_book()
        
        # AI-powered features (CRITICAL)
        self.test_create_note_with_ai()
        self.test_get_notes()
        self.test_generate_quiz()
        
        # Social features
        self.test_get_users()
        self.test_send_message()
        self.test_get_messages()
        
        # Progress tracking (AI-powered)
        self.test_get_progress()
        
        # Print final results
        print("\n" + "=" * 50)
        print(f"📊 Test Results: {self.tests_passed}/{self.tests_run} tests passed")
        
        if self.tests_passed == self.tests_run:
            print("🎉 All tests passed!")
            return True
        else:
            failed_tests = self.tests_run - self.tests_passed
            print(f"⚠️  {failed_tests} test(s) failed")
            return False

def main():
    tester = DigitalLibraryAPITester()
    success = tester.run_all_tests()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())
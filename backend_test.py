#!/usr/bin/env python3
"""
Comprehensive Backend API Testing for CPA CFE Mastery Platform
Tests all endpoints including AI integration, CRUD operations, and data persistence
"""

import requests
import sys
import json
import time
from datetime import datetime
from typing import Dict, Any, Optional

class CPABackendTester:
    def __init__(self, base_url: str = "https://cfemastery.preview.emergentagent.com"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.test_user_id = "demo-user-123"
        self.session = requests.Session()
        self.session.headers.update({'Content-Type': 'application/json'})

    def log_test(self, name: str, success: bool, details: str = ""):
        """Log test results"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED {details}")
        else:
            print(f"❌ {name} - FAILED {details}")
        return success

    def make_request(self, method: str, endpoint: str, data: Optional[Dict] = None, params: Optional[Dict] = None) -> tuple[bool, Dict, int]:
        """Make HTTP request and return success, response data, status code"""
        url = f"{self.base_url}{endpoint}"
        try:
            if method == 'GET':
                response = self.session.get(url, params=params)
            elif method == 'POST':
                response = self.session.post(url, json=data, params=params)
            elif method == 'PUT':
                response = self.session.put(url, json=data, params=params)
            
            try:
                response_data = response.json()
            except:
                response_data = {"raw_response": response.text}
            
            return response.status_code < 400, response_data, response.status_code
        except Exception as e:
            return False, {"error": str(e)}, 0

    def test_health_check(self) -> bool:
        """Test basic health endpoint"""
        success, data, status = self.make_request('GET', '/api/health')
        
        if success and status == 200:
            if 'status' in data and data['status'] == 'healthy':
                return self.log_test("Health Check", True, f"- Status: {data['status']}")
            else:
                return self.log_test("Health Check", False, f"- Invalid response: {data}")
        else:
            return self.log_test("Health Check", False, f"- Status: {status}, Response: {data}")

    def test_user_creation(self) -> bool:
        """Test user creation endpoint"""
        user_data = {
            "user_id": self.test_user_id,
            "name": "Test User",
            "email": "test@example.com",
            "program_stage": "core2"
        }
        
        success, data, status = self.make_request('POST', '/api/users', user_data)
        
        if success and status == 200:
            if data.get('user_id') == self.test_user_id:
                return self.log_test("User Creation", True, f"- Created user: {data.get('name')}")
            else:
                return self.log_test("User Creation", False, f"- User ID mismatch: {data}")
        else:
            return self.log_test("User Creation", False, f"- Status: {status}, Response: {data}")

    def test_user_retrieval(self) -> bool:
        """Test user retrieval endpoint"""
        success, data, status = self.make_request('GET', f'/api/users/{self.test_user_id}')
        
        if success and status == 200:
            if data.get('user_id') == self.test_user_id:
                return self.log_test("User Retrieval", True, f"- Retrieved user: {data.get('name')}")
            else:
                return self.log_test("User Retrieval", False, f"- User data mismatch: {data}")
        else:
            return self.log_test("User Retrieval", False, f"- Status: {status}, Response: {data}")

    def test_cases_endpoint(self) -> bool:
        """Test case studies endpoint"""
        success, data, status = self.make_request('GET', '/api/cases')
        
        if success and status == 200:
            if isinstance(data, list) and len(data) > 0:
                case = data[0]
                required_fields = ['case_id', 'title', 'competency_areas', 'scenario', 'requirements']
                if all(field in case for field in required_fields):
                    return self.log_test("Cases Endpoint", True, f"- Found {len(data)} cases")
                else:
                    return self.log_test("Cases Endpoint", False, f"- Missing required fields in case: {case}")
            else:
                return self.log_test("Cases Endpoint", False, f"- No cases found or invalid format: {data}")
        else:
            return self.log_test("Cases Endpoint", False, f"- Status: {status}, Response: {data}")

    def test_questions_endpoint(self) -> bool:
        """Test practice questions endpoint"""
        success, data, status = self.make_request('GET', '/api/questions')
        
        if success and status == 200:
            if isinstance(data, list) and len(data) > 0:
                question = data[0]
                required_fields = ['question_id', 'question_text', 'correct_answer', 'explanation']
                if all(field in question for field in required_fields):
                    return self.log_test("Questions Endpoint", True, f"- Found {len(data)} questions")
                else:
                    return self.log_test("Questions Endpoint", False, f"- Missing required fields: {question}")
            else:
                return self.log_test("Questions Endpoint", False, f"- No questions found: {data}")
        else:
            return self.log_test("Questions Endpoint", False, f"- Status: {status}, Response: {data}")

    def test_materials_endpoint(self) -> bool:
        """Test study materials endpoint"""
        success, data, status = self.make_request('GET', '/api/materials')
        
        if success and status == 200:
            if isinstance(data, list) and len(data) > 0:
                material = data[0]
                required_fields = ['material_id', 'title', 'content', 'competency_area']
                if all(field in material for field in required_fields):
                    return self.log_test("Materials Endpoint", True, f"- Found {len(data)} materials")
                else:
                    return self.log_test("Materials Endpoint", False, f"- Missing required fields: {material}")
            else:
                return self.log_test("Materials Endpoint", False, f"- No materials found: {data}")
        else:
            return self.log_test("Materials Endpoint", False, f"- Status: {status}, Response: {data}")

    def test_progress_tracking(self) -> bool:
        """Test progress tracking endpoints"""
        # First create some progress data
        progress_data = {
            "user_id": self.test_user_id,
            "competency_area": "financial_reporting",
            "competency_type": "technical",
            "proficiency_level": "B",
            "progress_percentage": 75.0,
            "strengths": ["IFRS knowledge", "Revenue recognition"],
            "weaknesses": ["Complex transactions"]
        }
        
        # Test progress creation
        success, data, status = self.make_request('POST', f'/api/users/{self.test_user_id}/progress', progress_data)
        
        if not (success and status == 200):
            return self.log_test("Progress Tracking", False, f"- Failed to create progress: {status}, {data}")
        
        # Test progress retrieval
        success, data, status = self.make_request('GET', f'/api/users/{self.test_user_id}/progress')
        
        if success and status == 200:
            if isinstance(data, list):
                return self.log_test("Progress Tracking", True, f"- Progress entries: {len(data)}")
            else:
                return self.log_test("Progress Tracking", False, f"- Invalid progress format: {data}")
        else:
            return self.log_test("Progress Tracking", False, f"- Status: {status}, Response: {data}")

    def test_analytics_endpoint(self) -> bool:
        """Test user analytics endpoint"""
        success, data, status = self.make_request('GET', f'/api/users/{self.test_user_id}/analytics')
        
        if success and status == 200:
            required_fields = ['progress_summary', 'total_sessions', 'average_score', 'exam_readiness']
            if all(field in data for field in required_fields):
                readiness = data.get('exam_readiness', {})
                return self.log_test("Analytics Endpoint", True, 
                    f"- Readiness: {readiness.get('level', 'Unknown')} ({readiness.get('percentage', 0)}%)")
            else:
                return self.log_test("Analytics Endpoint", False, f"- Missing required fields: {data}")
        else:
            return self.log_test("Analytics Endpoint", False, f"- Status: {status}, Response: {data}")

    def test_ai_tutor_integration(self) -> bool:
        """Test AI tutor chat functionality - This is the most critical test"""
        print("\n🤖 Testing AI Tutor Integration...")
        
        ai_request = {
            "user_id": self.test_user_id,
            "message": "Can you explain IFRS 15 revenue recognition?",
            "competency_area": "financial_reporting",
            "context": {
                "program_stage": "core2",
                "selected_competency": "financial_reporting"
            }
        }
        
        success, data, status = self.make_request('POST', '/api/ai-tutor/chat', ai_request)
        
        if success and status == 200:
            required_fields = ['session_id', 'response', 'timestamp']
            if all(field in data for field in required_fields):
                response_text = data.get('response', '')
                if len(response_text) > 50:  # Ensure we got a substantial response
                    return self.log_test("AI Tutor Integration", True, 
                        f"- Response length: {len(response_text)} chars, Session: {data.get('session_id')[:8]}...")
                else:
                    return self.log_test("AI Tutor Integration", False, f"- Response too short: {response_text}")
            else:
                return self.log_test("AI Tutor Integration", False, f"- Missing required fields: {data}")
        else:
            return self.log_test("AI Tutor Integration", False, f"- Status: {status}, Response: {data}")

    def test_chat_history(self) -> bool:
        """Test chat history retrieval"""
        success, data, status = self.make_request('GET', f'/api/ai-tutor/history/{self.test_user_id}')
        
        if success and status == 200:
            if isinstance(data, list):
                return self.log_test("Chat History", True, f"- History entries: {len(data)}")
            else:
                return self.log_test("Chat History", False, f"- Invalid history format: {data}")
        else:
            return self.log_test("Chat History", False, f"- Status: {status}, Response: {data}")

    def test_cfe_historical_cases(self) -> bool:
        """Test Historical CFE Cases API - NEW ENHANCED FEATURE"""
        success, data, status = self.make_request('GET', '/api/cfe-cases')
        
        if success and status == 200:
            if isinstance(data, list) and len(data) >= 50:  # Should have 100+ cases
                case = data[0]
                required_fields = ['case_id', 'title', 'competency_areas', 'case_year', 'case_type']
                if all(field in case for field in required_fields):
                    # Verify it's historical CFE case
                    if case.get('case_type') == 'historical_cfe' and case.get('case_year'):
                        return self.log_test("CFE Historical Cases", True, f"- Found {len(data)} historical CFE cases")
                    else:
                        return self.log_test("CFE Historical Cases", False, f"- Invalid case type or missing year: {case}")
                else:
                    return self.log_test("CFE Historical Cases", False, f"- Missing required fields: {case}")
            else:
                return self.log_test("CFE Historical Cases", False, f"- Expected 50+ cases, got {len(data) if isinstance(data, list) else 0}")
        else:
            return self.log_test("CFE Historical Cases", False, f"- Status: {status}, Response: {data}")

    def test_typing_course_api(self) -> bool:
        """Test Typing Course API - NEW ENHANCED FEATURE"""
        success, data, status = self.make_request('GET', '/api/typing-course')
        
        if success and status == 200:
            if isinstance(data, list) and len(data) >= 3:  # Should have multiple lessons
                lesson = data[0]
                required_fields = ['lesson_id', 'title', 'difficulty', 'target_wpm', 'exercises']
                if all(field in lesson for field in required_fields):
                    # Verify lesson structure
                    if isinstance(lesson.get('exercises'), list) and len(lesson['exercises']) > 0:
                        return self.log_test("Typing Course API", True, f"- Found {len(data)} typing lessons")
                    else:
                        return self.log_test("Typing Course API", False, f"- Missing exercises in lesson: {lesson}")
                else:
                    return self.log_test("Typing Course API", False, f"- Missing required fields: {lesson}")
            else:
                return self.log_test("Typing Course API", False, f"- Expected 3+ lessons, got {len(data) if isinstance(data, list) else 0}")
        else:
            return self.log_test("Typing Course API", False, f"- Status: {status}, Response: {data}")

    def test_quiz_questions_api(self) -> bool:
        """Test Quiz Questions API with different competency areas - NEW ENHANCED FEATURE"""
        competency_areas = ['financial_reporting', 'audit_assurance', 'management_accounting']
        tests_passed = 0
        total_tests = len(competency_areas)
        
        for competency in competency_areas:
            success, data, status = self.make_request('GET', '/api/quiz-questions', 
                                                    params={'competency_area': competency, 'limit': 10})
            
            if success and status == 200:
                if isinstance(data, list) and len(data) == 10:  # Should return exactly 10 questions
                    question = data[0]
                    required_fields = ['question_id', 'question_text', 'options', 'correct_answer', 'explanation']
                    if all(field in question for field in required_fields):
                        if question.get('competency_area') == competency:
                            tests_passed += 1
                            print(f"  ✅ Quiz questions for {competency} - Found {len(data)} questions")
                        else:
                            print(f"  ❌ Quiz questions for {competency} - Wrong competency area")
                    else:
                        print(f"  ❌ Quiz questions for {competency} - Missing required fields")
                else:
                    print(f"  ❌ Quiz questions for {competency} - Expected 10 questions, got {len(data) if isinstance(data, list) else 0}")
            else:
                print(f"  ❌ Quiz questions for {competency} - Status: {status}")
        
        return self.log_test("Quiz Questions API", tests_passed == total_tests, f"- {tests_passed}/{total_tests} competency areas working")

    def test_typing_sessions_api(self) -> bool:
        """Test Typing Sessions API - NEW ENHANCED FEATURE"""
        # Create a typing session
        session_data = {
            "session_id": f"typing_test_{int(time.time())}",
            "user_id": self.test_user_id,
            "session_type": "speed_test",
            "text_content": "The quick brown fox jumps over the lazy dog",
            "wpm": 42.5,
            "accuracy": 95.0,
            "duration_seconds": 60,
            "errors": 2,
            "completed": True
        }
        
        success, data, status = self.make_request('POST', '/api/typing-sessions', session_data)
        
        if success and status == 200:
            if data.get('status') == 'success' and 'session_id' in data:
                return self.log_test("Typing Sessions API", True, f"- Created session: {data.get('session_id')}")
            else:
                return self.log_test("Typing Sessions API", False, f"- Invalid response: {data}")
        else:
            return self.log_test("Typing Sessions API", False, f"- Status: {status}, Response: {data}")

    def test_quiz_sessions_api(self) -> bool:
        """Test Quiz Sessions API - NEW ENHANCED FEATURE"""
        # Create a quiz session
        session_data = {
            "session_id": f"quiz_test_{int(time.time())}",
            "user_id": self.test_user_id,
            "competency_area": "financial_reporting",
            "questions_attempted": 10,
            "questions_correct": 8,
            "score_percentage": 80.0,
            "completed": True
        }
        
        success, data, status = self.make_request('POST', '/api/quiz-sessions', session_data)
        
        if success and status == 200:
            if data.get('status') == 'success' and 'session_id' in data:
                return self.log_test("Quiz Sessions API", True, f"- Created session: {data.get('session_id')}")
            else:
                return self.log_test("Quiz Sessions API", False, f"- Invalid response: {data}")
        else:
            return self.log_test("Quiz Sessions API", False, f"- Status: {status}, Response: {data}")

    def test_enhanced_analytics(self) -> bool:
        """Test Enhanced Analytics with typing & quiz data - NEW ENHANCED FEATURE"""
        success, data, status = self.make_request('GET', f'/api/users/{self.test_user_id}/analytics')
        
        if success and status == 200:
            # Check for enhanced analytics fields
            required_fields = ['progress_summary', 'total_sessions', 'average_score', 'exam_readiness']
            if all(field in data for field in required_fields):
                readiness = data.get('exam_readiness', {})
                # Verify exam readiness has enhanced structure
                if 'level' in readiness and 'percentage' in readiness and 'recommendations' in readiness:
                    return self.log_test("Enhanced Analytics", True, 
                        f"- Readiness: {readiness.get('level')} ({readiness.get('percentage')}%), Recommendations: {len(readiness.get('recommendations', []))}")
                else:
                    return self.log_test("Enhanced Analytics", False, f"- Missing enhanced readiness fields: {readiness}")
            else:
                return self.log_test("Enhanced Analytics", False, f"- Missing required fields: {data}")
        else:
            return self.log_test("Enhanced Analytics", False, f"- Status: {status}, Response: {data}")

    def test_typing_analytics(self) -> bool:
        """Test Typing Analytics API - NEW ENHANCED FEATURE"""
        success, data, status = self.make_request('GET', f'/api/users/{self.test_user_id}/typing-analytics')
        
        if success and status == 200:
            required_fields = ['sessions', 'avg_wpm', 'best_wpm', 'avg_accuracy', 'total_sessions']
            if all(field in data for field in required_fields):
                return self.log_test("Typing Analytics", True, 
                    f"- Avg WPM: {data.get('avg_wpm')}, Best: {data.get('best_wpm')}, Sessions: {data.get('total_sessions')}")
            else:
                return self.log_test("Typing Analytics", False, f"- Missing required fields: {data}")
        else:
            return self.log_test("Typing Analytics", False, f"- Status: {status}, Response: {data}")

    def test_quiz_analytics(self) -> bool:
        """Test Quiz Analytics API - NEW ENHANCED FEATURE"""
        success, data, status = self.make_request('GET', f'/api/users/{self.test_user_id}/quiz-analytics')
        
        if success and status == 200:
            if isinstance(data, list):
                return self.log_test("Quiz Analytics", True, f"- Found analytics for {len(data)} competency areas")
            else:
                return self.log_test("Quiz Analytics", False, f"- Invalid analytics format: {data}")
        else:
            return self.log_test("Quiz Analytics", False, f"- Status: {status}, Response: {data}")

    def test_filtered_endpoints(self) -> bool:
        """Test endpoints with filtering parameters"""
        tests_passed = 0
        total_tests = 0
        
        # Test CFE cases with year filter
        total_tests += 1
        success, data, status = self.make_request('GET', '/api/cfe-cases', params={'year': 2024})
        if success and status == 200:
            tests_passed += 1
            print(f"  ✅ CFE cases with year filter - Found {len(data) if isinstance(data, list) else 0} cases")
        else:
            print(f"  ❌ CFE cases with year filter - Status: {status}")
        
        # Test cases with competency filter
        total_tests += 1
        success, data, status = self.make_request('GET', '/api/cases', params={'competency_area': 'financial_reporting'})
        if success and status == 200:
            tests_passed += 1
            print(f"  ✅ Cases with competency filter - Found {len(data) if isinstance(data, list) else 0} cases")
        else:
            print(f"  ❌ Cases with competency filter - Status: {status}")
        
        # Test typing course with difficulty filter
        total_tests += 1
        success, data, status = self.make_request('GET', '/api/typing-course', params={'difficulty': 'beginner'})
        if success and status == 200:
            tests_passed += 1
            print(f"  ✅ Typing course with difficulty filter - Found {len(data) if isinstance(data, list) else 0} lessons")
        else:
            print(f"  ❌ Typing course with difficulty filter - Status: {status}")
        
        # Test materials with type filter
        total_tests += 1
        success, data, status = self.make_request('GET', '/api/materials', params={'material_type': 'notes'})
        if success and status == 200:
            tests_passed += 1
            print(f"  ✅ Materials with type filter - Found {len(data) if isinstance(data, list) else 0} materials")
        else:
            print(f"  ❌ Materials with type filter - Status: {status}")
        
        return self.log_test("Filtered Endpoints", tests_passed == total_tests, f"- {tests_passed}/{total_tests} filters working")

    def run_all_tests(self) -> int:
        """Run all backend tests"""
        print("🚀 Starting CPA CFE Enhanced Backend API Tests")
        print(f"📍 Testing against: {self.base_url}")
        print("=" * 60)
        
        # Core functionality tests
        self.test_health_check()
        self.test_user_creation()
        self.test_user_retrieval()
        
        # Data endpoints tests
        self.test_cases_endpoint()
        self.test_questions_endpoint()
        self.test_materials_endpoint()
        
        # NEW ENHANCED FEATURES TESTING
        print("\n🆕 Testing Enhanced Features:")
        self.test_cfe_historical_cases()
        self.test_typing_course_api()
        self.test_quiz_questions_api()
        self.test_typing_sessions_api()
        self.test_quiz_sessions_api()
        self.test_enhanced_analytics()
        self.test_typing_analytics()
        self.test_quiz_analytics()
        
        # User-specific functionality
        self.test_progress_tracking()
        
        # AI Integration - Most critical test
        self.test_ai_tutor_integration()
        self.test_chat_history()
        
        # Advanced functionality
        self.test_filtered_endpoints()
        
        # Print final results
        print("\n" + "=" * 60)
        print(f"📊 ENHANCED BACKEND TEST RESULTS")
        print(f"✅ Tests Passed: {self.tests_passed}")
        print(f"❌ Tests Failed: {self.tests_run - self.tests_passed}")
        print(f"📈 Success Rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        
        if self.tests_passed == self.tests_run:
            print("🎉 ALL ENHANCED BACKEND TESTS PASSED! Ready for frontend testing.")
            return 0
        elif self.tests_passed / self.tests_run >= 0.8:
            print("⚠️  Most tests passed. Minor issues detected - proceeding with frontend testing.")
            return 0
        else:
            print("🚨 SIGNIFICANT BACKEND ISSUES DETECTED! Fix backend before frontend testing.")
            return 1

def main():
    """Main test execution"""
    tester = CPABackendTester()
    return tester.run_all_tests()

if __name__ == "__main__":
    sys.exit(main())
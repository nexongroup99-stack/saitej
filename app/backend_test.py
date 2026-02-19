import requests
import sys
import json
from datetime import datetime
from typing import Dict, Any

class SaitejLodgingAPITester:
    def __init__(self, base_url="https://saitej-explore.preview.emergentagent.com"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.api_url = f"{base_url}/api"

    def run_test(self, name: str, method: str, endpoint: str, expected_status: int, data: Dict[Any, Any] = None, headers: Dict[str, str] = None) -> tuple:
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        
        if headers is None:
            headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=30)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers, timeout=30)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=30)

            success = response.status_code == expected_status
            
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    print(f"   Response: {json.dumps(response_data, indent=2)[:200]}...")
                except:
                    print(f"   Response: {response.text[:200]}...")
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                print(f"   Response: {response.text[:300]}")

            return success, response.json() if success and response.text else {}

        except requests.exceptions.Timeout:
            print(f"❌ Failed - Request timed out")
            return False, {}
        except requests.exceptions.ConnectionError:
            print(f"❌ Failed - Connection error")
            return False, {}
        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_root_endpoint(self):
        """Test API root endpoint"""
        success, response = self.run_test(
            "API Root",
            "GET", 
            "",
            200
        )
        return success

    def test_create_inquiry(self):
        """Test creating an inquiry"""
        inquiry_data = {
            "name": f"Test User {datetime.now().strftime('%H%M%S')}",
            "phone": "9876543210",
            "email": "test@example.com",
            "check_in": "2024-12-15",
            "check_out": "2024-12-17",
            "guests": 2,
            "message": "Test inquiry for room booking"
        }
        
        success, response = self.run_test(
            "Create Inquiry",
            "POST",
            "inquiries",
            200,
            data=inquiry_data
        )
        
        if success:
            return response.get('id')
        return None

    def test_get_inquiries(self):
        """Test fetching all inquiries"""
        success, response = self.run_test(
            "Get All Inquiries",
            "GET",
            "inquiries",
            200
        )
        
        if success and isinstance(response, list):
            print(f"   Found {len(response)} inquiries")
            return True
        return success

    def test_create_testimonial(self):
        """Test creating a testimonial"""
        testimonial_data = {
            "name": f"Test Customer {datetime.now().strftime('%H%M%S')}",
            "location": "Mumbai",
            "rating": 5,
            "comment": "Excellent stay! Great location and friendly staff.",
            "avatar": None
        }
        
        success, response = self.run_test(
            "Create Testimonial",
            "POST",
            "testimonials",
            200,
            data=testimonial_data
        )
        
        if success:
            return response.get('id')
        return None

    def test_get_testimonials(self):
        """Test fetching all testimonials"""
        success, response = self.run_test(
            "Get All Testimonials",
            "GET",
            "testimonials",
            200
        )
        
        if success and isinstance(response, list):
            print(f"   Found {len(response)} testimonials")
            return True
        return success

    def test_get_testimonial_by_id(self, testimonial_id):
        """Test fetching specific testimonial by ID"""
        if not testimonial_id:
            print("   Skipping - no testimonial ID available")
            return True
            
        success, response = self.run_test(
            "Get Testimonial by ID",
            "GET",
            f"testimonials/{testimonial_id}",
            200
        )
        return success

    def test_invalid_endpoints(self):
        """Test invalid endpoints return proper error codes"""
        success, _ = self.run_test(
            "Invalid Endpoint",
            "GET",
            "invalid-endpoint",
            404
        )
        return success

    def test_inquiry_validation(self):
        """Test inquiry validation - missing required fields"""
        invalid_data = {
            "email": "test@example.com"
            # Missing required name and phone
        }
        
        success, _ = self.run_test(
            "Inquiry Validation - Missing Fields",
            "POST",
            "inquiries",
            422  # Validation error
        )
        return success

def main():
    print("🚀 Starting Saitej Lodging API Tests")
    print("="*50)
    
    tester = SaitejLodgingAPITester()
    
    # Track test results
    test_results = {
        "api_root": False,
        "create_inquiry": False,
        "get_inquiries": False,
        "create_testimonial": False,
        "get_testimonials": False,
        "get_testimonial_by_id": False,
        "invalid_endpoint": False,
        "inquiry_validation": False
    }
    
    # Run tests
    test_results["api_root"] = tester.test_root_endpoint()
    
    inquiry_id = tester.test_create_inquiry()
    test_results["create_inquiry"] = inquiry_id is not None
    
    test_results["get_inquiries"] = tester.test_get_inquiries()
    
    testimonial_id = tester.test_create_testimonial()
    test_results["create_testimonial"] = testimonial_id is not None
    
    test_results["get_testimonials"] = tester.test_get_testimonials()
    test_results["get_testimonial_by_id"] = tester.test_get_testimonial_by_id(testimonial_id)
    
    test_results["invalid_endpoint"] = tester.test_invalid_endpoints()
    
    # Print summary
    print(f"\n📊 Test Results:")
    print(f"Tests passed: {tester.tests_passed}/{tester.tests_run}")
    print(f"Success rate: {(tester.tests_passed/tester.tests_run)*100:.1f}%")
    
    print("\n📋 Detailed Results:")
    for test_name, result in test_results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"   {test_name}: {status}")
    
    # Return proper exit code
    return 0 if tester.tests_passed == tester.tests_run else 1

if __name__ == "__main__":
    sys.exit(main())
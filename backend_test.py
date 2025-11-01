#!/usr/bin/env python3
"""
Comprehensive Backend Testing for Electricity Billing System
Tests all API endpoints and calculation logic
"""

import requests
import json
import sys
from datetime import datetime
import os

# Load backend URL from frontend .env
def load_backend_url():
    try:
        with open('/app/frontend/.env', 'r') as f:
            for line in f:
                if line.startswith('REACT_APP_BACKEND_URL='):
                    return line.split('=', 1)[1].strip()
    except Exception as e:
        print(f"Error loading backend URL: {e}")
        return None

BASE_URL = load_backend_url()
if not BASE_URL:
    print("ERROR: Could not load REACT_APP_BACKEND_URL from frontend/.env")
    sys.exit(1)

API_BASE = f"{BASE_URL}/api"

print(f"Testing backend at: {API_BASE}")

# Test data from requirements
TEST_READING_DATA = {
    "billing_period_start": "2025-07-02",
    "billing_period_end": "2025-08-01",
    "main_meter_gf_initial": 4950,
    "main_meter_gf_final": 5733,
    "sub_meter_ground_initial": 2620,
    "sub_meter_ground_final": 3044,
    "main_meter_23_initial": 1265,
    "main_meter_23_final": 1446,
    "sub_meter_third_initial": 499,
    "sub_meter_third_final": 570,
    "per_unit_charge": 6.0,
    "water_charges": 200.0
}

# Expected calculations
EXPECTED_CALCULATIONS = {
    "ground": {"units": 424, "electricity": 2544, "water": 200, "total": 2744},
    "first": {"units": 359, "electricity": 2154, "water": 200, "total": 2354},
    "second": {"units": 110, "electricity": 660, "water": 200, "total": 860},
    "third": {"units": 71, "electricity": 426, "water": 200, "total": 626}
}

class TestResults:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.errors = []
        
    def add_pass(self, test_name):
        self.passed += 1
        print(f"✅ PASS: {test_name}")
        
    def add_fail(self, test_name, error):
        self.failed += 1
        self.errors.append(f"{test_name}: {error}")
        print(f"❌ FAIL: {test_name} - {error}")
        
    def summary(self):
        total = self.passed + self.failed
        print(f"\n{'='*60}")
        print(f"TEST SUMMARY: {self.passed}/{total} tests passed")
        if self.errors:
            print(f"\nFAILED TESTS:")
            for error in self.errors:
                print(f"  - {error}")
        print(f"{'='*60}")
        return self.failed == 0

results = TestResults()

def test_health_check():
    """Test GET /api/ - Basic health check"""
    try:
        response = requests.get(f"{API_BASE}/")
        if response.status_code == 200:
            data = response.json()
            if "message" in data:
                results.add_pass("Health Check API")
                return True
            else:
                results.add_fail("Health Check API", "Missing message in response")
        else:
            results.add_fail("Health Check API", f"Status code: {response.status_code}")
    except Exception as e:
        results.add_fail("Health Check API", f"Request failed: {str(e)}")
    return False

def test_auto_population_empty():
    """Test auto-population when no readings exist (should return zeros)"""
    try:
        response = requests.get(f"{API_BASE}/readings/latest/initial-values")
        if response.status_code == 200:
            data = response.json()
            expected_keys = ["main_meter_gf_initial", "sub_meter_ground_initial", 
                           "main_meter_23_initial", "sub_meter_third_initial"]
            
            if all(key in data for key in expected_keys):
                # For first call, should return zeros or default values
                results.add_pass("Auto-population API (empty state)")
                return data
            else:
                results.add_fail("Auto-population API (empty state)", "Missing required keys")
        else:
            results.add_fail("Auto-population API (empty state)", f"Status code: {response.status_code}")
    except Exception as e:
        results.add_fail("Auto-population API (empty state)", f"Request failed: {str(e)}")
    return None

def test_create_reading():
    """Test POST /api/readings - Create new meter reading"""
    try:
        response = requests.post(f"{API_BASE}/readings", json=TEST_READING_DATA)
        if response.status_code == 200:
            data = response.json()
            if "id" in data and data["billing_period_start"] == TEST_READING_DATA["billing_period_start"]:
                results.add_pass("Create Reading API")
                return data["id"]
            else:
                results.add_fail("Create Reading API", "Invalid response format")
        else:
            error_detail = ""
            try:
                error_detail = response.json().get("detail", "")
            except:
                pass
            results.add_fail("Create Reading API", f"Status code: {response.status_code}, Detail: {error_detail}")
    except Exception as e:
        results.add_fail("Create Reading API", f"Request failed: {str(e)}")
    return None

def test_duplicate_reading():
    """Test duplicate reading prevention"""
    try:
        response = requests.post(f"{API_BASE}/readings", json=TEST_READING_DATA)
        if response.status_code == 400:
            data = response.json()
            if "already exists" in data.get("detail", "").lower():
                results.add_pass("Duplicate Reading Prevention")
                return True
            else:
                results.add_fail("Duplicate Reading Prevention", "Wrong error message")
        else:
            results.add_fail("Duplicate Reading Prevention", f"Expected 400, got {response.status_code}")
    except Exception as e:
        results.add_fail("Duplicate Reading Prevention", f"Request failed: {str(e)}")
    return False

def test_get_all_readings():
    """Test GET /api/readings - Get all readings"""
    try:
        response = requests.get(f"{API_BASE}/readings")
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, list) and len(data) > 0:
                results.add_pass("Get All Readings API")
                return data
            else:
                results.add_fail("Get All Readings API", "Empty or invalid response")
        else:
            results.add_fail("Get All Readings API", f"Status code: {response.status_code}")
    except Exception as e:
        results.add_fail("Get All Readings API", f"Request failed: {str(e)}")
    return None

def test_get_reading_by_id(reading_id):
    """Test GET /api/readings/{id} - Get specific reading"""
    try:
        response = requests.get(f"{API_BASE}/readings/{reading_id}")
        if response.status_code == 200:
            data = response.json()
            if data["id"] == reading_id:
                results.add_pass("Get Reading by ID API")
                return data
            else:
                results.add_fail("Get Reading by ID API", "ID mismatch")
        else:
            results.add_fail("Get Reading by ID API", f"Status code: {response.status_code}")
    except Exception as e:
        results.add_fail("Get Reading by ID API", f"Request failed: {str(e)}")
    return None

def test_auto_population_with_data():
    """Test auto-population after creating a reading (should return previous final readings)"""
    try:
        response = requests.get(f"{API_BASE}/readings/latest/initial-values")
        if response.status_code == 200:
            data = response.json()
            expected_values = {
                "main_meter_gf_initial": TEST_READING_DATA["main_meter_gf_final"],
                "sub_meter_ground_initial": TEST_READING_DATA["sub_meter_ground_final"],
                "main_meter_23_initial": TEST_READING_DATA["main_meter_23_final"],
                "sub_meter_third_initial": TEST_READING_DATA["sub_meter_third_final"]
            }
            
            if all(data.get(key) == expected_values[key] for key in expected_values):
                results.add_pass("Auto-population API (with data)")
                return True
            else:
                results.add_fail("Auto-population API (with data)", f"Values mismatch. Expected: {expected_values}, Got: {data}")
        else:
            results.add_fail("Auto-population API (with data)", f"Status code: {response.status_code}")
    except Exception as e:
        results.add_fail("Auto-population API (with data)", f"Request failed: {str(e)}")
    return False

def test_full_calculation(reading_id):
    """Test GET /api/calculations/{reading_id} - Get full billing calculation"""
    try:
        response = requests.get(f"{API_BASE}/calculations/{reading_id}")
        if response.status_code == 200:
            data = response.json()
            
            # Verify structure
            required_fields = ["ground_floor", "first_floor", "second_floor", "third_floor", 
                             "total_electricity_bill", "total_water_charges", "grand_total"]
            
            if not all(field in data for field in required_fields):
                results.add_fail("Full Calculation API", "Missing required fields")
                return None
                
            # Verify calculations
            calculation_errors = []
            
            for floor in ["ground", "first", "second", "third"]:
                floor_data = data[f"{floor}_floor"]
                expected = EXPECTED_CALCULATIONS[floor]
                
                if floor_data["units_consumed"] != expected["units"]:
                    calculation_errors.append(f"{floor} units: expected {expected['units']}, got {floor_data['units_consumed']}")
                
                if floor_data["electricity_bill"] != expected["electricity"]:
                    calculation_errors.append(f"{floor} electricity: expected {expected['electricity']}, got {floor_data['electricity_bill']}")
                
                if floor_data["total_amount"] != expected["total"]:
                    calculation_errors.append(f"{floor} total: expected {expected['total']}, got {floor_data['total_amount']}")
            
            if calculation_errors:
                results.add_fail("Full Calculation API", f"Calculation errors: {'; '.join(calculation_errors)}")
            else:
                results.add_pass("Full Calculation API")
                
            return data
        else:
            results.add_fail("Full Calculation API", f"Status code: {response.status_code}")
    except Exception as e:
        results.add_fail("Full Calculation API", f"Request failed: {str(e)}")
    return None

def test_floor_specific_calculations(reading_id):
    """Test GET /api/calculations/{reading_id}/floor/{floor} - Get calculation for specific floors"""
    floors = ["ground", "first", "second", "third"]
    
    for floor in floors:
        try:
            response = requests.get(f"{API_BASE}/calculations/{reading_id}/floor/{floor}")
            if response.status_code == 200:
                data = response.json()
                expected = EXPECTED_CALCULATIONS[floor]
                
                errors = []
                if data["units_consumed"] != expected["units"]:
                    errors.append(f"units: expected {expected['units']}, got {data['units_consumed']}")
                
                if data["electricity_bill"] != expected["electricity"]:
                    errors.append(f"electricity: expected {expected['electricity']}, got {data['electricity_bill']}")
                
                if data["total_amount"] != expected["total"]:
                    errors.append(f"total: expected {expected['total']}, got {data['total_amount']}")
                
                if errors:
                    results.add_fail(f"Floor Calculation API ({floor})", f"Calculation errors: {'; '.join(errors)}")
                else:
                    results.add_pass(f"Floor Calculation API ({floor})")
            else:
                results.add_fail(f"Floor Calculation API ({floor})", f"Status code: {response.status_code}")
        except Exception as e:
            results.add_fail(f"Floor Calculation API ({floor})", f"Request failed: {str(e)}")

def test_invalid_reading_id():
    """Test error handling for invalid reading ID"""
    try:
        response = requests.get(f"{API_BASE}/readings/invalid-id-123")
        if response.status_code == 404:
            results.add_pass("Invalid Reading ID Error Handling")
        else:
            results.add_fail("Invalid Reading ID Error Handling", f"Expected 404, got {response.status_code}")
    except Exception as e:
        results.add_fail("Invalid Reading ID Error Handling", f"Request failed: {str(e)}")

def main():
    """Run all backend tests"""
    print("🔧 Starting Electricity Billing System Backend Tests")
    print(f"Backend URL: {API_BASE}")
    print("="*60)
    
    # Test 1: Health Check
    if not test_health_check():
        print("❌ Health check failed - backend may not be running")
        return False
    
    # Test 2: Auto-population (empty state)
    test_auto_population_empty()
    
    # Test 3: Create Reading
    reading_id = test_create_reading()
    if not reading_id:
        print("❌ Cannot continue tests without a valid reading ID")
        return False
    
    # Test 4: Duplicate Reading Prevention
    test_duplicate_reading()
    
    # Test 5: Get All Readings
    test_get_all_readings()
    
    # Test 6: Get Reading by ID
    test_get_reading_by_id(reading_id)
    
    # Test 7: Auto-population (with data)
    test_auto_population_with_data()
    
    # Test 8: Full Calculation
    calculation_data = test_full_calculation(reading_id)
    
    # Test 9: Floor-specific Calculations
    test_floor_specific_calculations(reading_id)
    
    # Test 10: Error Handling
    test_invalid_reading_id()
    
    # Summary
    success = results.summary()
    
    if success:
        print("\n🎉 All backend tests passed!")
    else:
        print(f"\n⚠️  {results.failed} test(s) failed")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
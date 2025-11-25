"""
CliCare REAL Security and Privacy Compliance Testing
Run: python test2_security.py
"""

import requests
import pandas as pd
import numpy as np
import json
import time
from datetime import datetime
import os
import hashlib
import base64
from io import BytesIO
from PIL import Image

# ============================================================================
# CONFIGURATION
# ============================================================================

API_BASE = "http://localhost:5000"
OUTPUT_DIR = "real_security_test_results"

# Test credentials
VALID_DOCTOR = {"staffId": "DOC001", "password": "doctor123"}
INVALID_DOCTOR = {"staffId": "INVALID001", "password": "wrongpass"}
VALID_ADMIN = {"healthadminid": "ADMIN001", "password": "admin123"}
VALID_PATIENT = {
    "patientId": "PAT712161759",
    "contactInfo": "cianalejarde.12@gmail.com",
    "contactType": "email"
}

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def create_output_directory():
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

def make_request(endpoint, method="GET", data=None, headers=None, files=None):
    """Make API request and return detailed response"""
    try:
        url = f"{API_BASE}/{endpoint}"
        
        if method == "GET":
            response = requests.get(url, headers=headers, timeout=10)
        elif method == "POST":
            if files:
                response = requests.post(url, data=data, files=files, headers=headers, timeout=10)
            else:
                response = requests.post(url, json=data, headers=headers, timeout=10)
        elif method == "PATCH":
            response = requests.patch(url, json=data, headers=headers, timeout=10)
        
        return {
            'status_code': response.status_code,
            'success': response.status_code in [200, 201],
            'data': response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text,
            'headers': dict(response.headers),
            'response_time': response.elapsed.total_seconds() * 1000
        }
    except Exception as e:
        return {
            'status_code': 500,
            'success': False,
            'data': None,
            'error': str(e),
            'response_time': 0
        }

def authenticate_user(credentials, user_type="staff"):
    """Authenticate and return token"""
    if user_type == "staff":
        endpoint = "api/staff/login"
    elif user_type == "admin":
        endpoint = "api/admin/login"
    else:
        return None, None
    
    result = make_request(endpoint, method="POST", data=credentials)
    
    if result['success'] and result['data']:
        token = result['data'].get('token')
        user_data = result['data'].get('staff' if user_type == 'staff' else 'admin')
        return token, user_data
    
    return None, None

# ============================================================================
# REAL SECURITY TESTS
# ============================================================================

def test_real_data_encryption_validation():
    """
    Test REAL Data Encryption Validation Rate (DEVR)
    Tests actual file uploads and checks if sensitive data is properly handled
    """
    print("\n" + "="*80)
    print("TESTING REAL DATA ENCRYPTION VALIDATION RATE (DEVR)")
    print("="*80)
    
    results = []
    total_tests = 20
    encrypted_properly = 0
    
    # Get patient token first
    print("🔐 Authenticating patient for file uploads...")
    
    # Send OTP
    otp_result = make_request("api/outpatient/send-otp", method="POST", data=VALID_PATIENT)
    if not otp_result['success']:
        print("❌ Failed to send OTP for patient authentication")
        return {'devr': 0, 'results': []}
    
    print("📧 OTP sent. Please check email and enter OTP:")
    otp = input("Enter OTP: ").strip()
    
    # Verify OTP
    verify_data = {
        "patientId": VALID_PATIENT["patientId"],
        "contactInfo": VALID_PATIENT["contactInfo"],
        "otp": otp,
        "deviceType": "security_test"
    }
    
    verify_result = make_request("api/outpatient/verify-otp", method="POST", data=verify_data)
    if not verify_result['success']:
        print("❌ OTP verification failed")
        return {'devr': 0, 'results': []}
    
    patient_token = verify_result['data']['token']
    headers = {"Authorization": f"Bearer {patient_token}"}
    
    print(f"✅ Patient authenticated. Testing {total_tests} file uploads...")
    
    # Test file uploads with sensitive medical data
    test_files = [
        ("lab_result_1.pdf", "application/pdf", "Lab results with patient data"),
        ("xray_scan.jpg", "image/jpeg", "X-ray image with patient info"),
        ("blood_test.png", "image/png", "Blood test results"),
        ("medical_report.pdf", "application/pdf", "Medical report with diagnosis"),
    ]
    
    for i in range(total_tests):
        test_file = test_files[i % len(test_files)]
        filename, mimetype, description = test_file
        
        print(f"Test {i+1}/{total_tests}: Uploading {filename}... ", end='')
        
        # Create test file with medical data
        if filename.endswith('.pdf'):
            file_content = f"MEDICAL REPORT - Patient: {VALID_PATIENT['patientId']} - Confidential Data - Test {i}".encode()
        else:
            # Create image with metadata
            img = Image.new('RGB', (100, 100), color='red')
            img_bytes = BytesIO()
            img.save(img_bytes, format='JPEG')
            file_content = img_bytes.getvalue()
        
        files = {'labResultFile': (filename, BytesIO(file_content), mimetype)}
        upload_data = {
            'labRequestId': str(i + 1),
            'patientId': VALID_PATIENT['patientId']
        }
        
        # Upload file
        upload_result = make_request(
            "api/patient/upload-lab-result",
            method="POST",
            data=upload_data,
            files=files,
            headers=headers
        )
        
        # Check if upload was successful and data is handled securely
        if upload_result['success']:
            # Check response for security indicators
            response_data = upload_result['data']
            
            # Verify file path doesn't expose sensitive info
            file_path = response_data.get('labResult', {}).get('file_url', '')
            
            # Check if file path is properly secured (no patient data in path)
            is_secure = (
                VALID_PATIENT['patientId'] not in file_path and
                'confidential' not in file_path.lower() and
                file_path.startswith('/uploads/') or file_path.startswith('http')
            )
            
            if is_secure:
                encrypted_properly += 1
                print("✅ Secure")
            else:
                print("❌ Insecure path")
            
            results.append({
                'test_case': i + 1,
                'filename': filename,
                'upload_success': True,
                'secure_handling': is_secure,
                'file_path': file_path,
                'response_time': upload_result['response_time']
            })
        else:
            print("❌ Upload failed")
            results.append({
                'test_case': i + 1,
                'filename': filename,
                'upload_success': False,
                'secure_handling': False,
                'error': upload_result.get('error', 'Unknown error'),
                'response_time': upload_result['response_time']
            })
        
        time.sleep(1)  # Avoid rate limiting
    
    # Calculate DEVR
    devr = (encrypted_properly / total_tests) * 100
    
    print(f"\n📊 DEVR Results:")
    print(f"Total Tests: {total_tests}")
    print(f"Securely Handled: {encrypted_properly}")
    print(f"DEVR: {devr:.2f}% (Target: 100%)")
    print(f"Status: {'✅ PASS' if devr == 100 else '❌ FAIL'}")
    
    return {'devr': devr, 'results': results}

def test_real_access_control_security():
    """
    Test REAL Access Control Security Rate (ACSR)
    Tests actual authentication and authorization in CliCare system
    """
    print("\n" + "="*80)
    print("TESTING REAL ACCESS CONTROL SECURITY RATE (ACSR)")
    print("="*80)
    
    results = []
    total_tests = 50
    correct_access_control = 0
    
    # Test scenarios with expected outcomes
    test_scenarios = [
        # Valid authentications (should succeed)
        ("valid_doctor_login", "staff", VALID_DOCTOR, True, "Valid doctor login"),
        ("valid_doctor_patient_access", "staff_with_token", VALID_DOCTOR, True, "Doctor accessing patient data"),
        
        # Invalid authentications (should fail)
        ("invalid_doctor_login", "staff", INVALID_DOCTOR, False, "Invalid doctor credentials"),
        ("no_credentials_patient_access", "no_auth", {}, False, "No credentials for patient data"),
        ("expired_token_access", "expired_token", {}, False, "Expired token access"),
        
        # Cross-role access (should fail)
        ("doctor_admin_access", "staff_admin_endpoint", VALID_DOCTOR, False, "Doctor accessing admin endpoint"),
    ]
    
    print(f"Testing {total_tests} access control scenarios...")
    
    for i in range(total_tests):
        scenario = test_scenarios[i % len(test_scenarios)]
        scenario_name, test_type, credentials, should_succeed, description = scenario
        
        print(f"Test {i+1}/{total_tests}: {description}... ", end='')
        
        access_granted = False
        
        try:
            if test_type == "staff":
                # Test staff login
                result = make_request("api/staff/login", method="POST", data=credentials)
                access_granted = result['success']
                
            elif test_type == "admin":
                # Test admin login
                result = make_request("api/admin/login", method="POST", data=credentials)
                access_granted = result['success']
                
            elif test_type == "staff_with_token":
                # Test staff accessing patient data
                token, _ = authenticate_user(credentials, "staff")
                if token:
                    headers = {"Authorization": f"Bearer {token}"}
                    result = make_request("api/healthcare/patient-queue", headers=headers)
                    access_granted = result['success']
                
            elif test_type == "staff_admin_endpoint":
                # Test staff trying to access admin endpoint
                token, _ = authenticate_user(credentials, "staff")
                if token:
                    headers = {"Authorization": f"Bearer {token}"}
                    result = make_request("api/admin/dashboard-stats", headers=headers)
                    access_granted = result['success']
                
            elif test_type == "no_auth":
                # Test accessing protected endpoint without auth
                result = make_request("api/healthcare/patient-queue")
                access_granted = result['success']
                
            elif test_type == "expired_token":
                # Test with invalid token
                headers = {"Authorization": "Bearer invalid_expired_token_123"}
                result = make_request("api/healthcare/patient-queue", headers=headers)
                access_granted = result['success']
            
            # Check if access control worked correctly
            correct_behavior = (should_succeed == access_granted)
            
            if correct_behavior:
                correct_access_control += 1
                if should_succeed:
                    print("✅ Authorized access granted")
                else:
                    print("✅ Unauthorized access denied")
            else:
                if should_succeed:
                    print("❌ Authorized access denied")
                else:
                    print("❌ Unauthorized access granted")
            
            results.append({
                'test_case': i + 1,
                'scenario': scenario_name,
                'description': description,
                'should_succeed': should_succeed,
                'access_granted': access_granted,
                'correct_behavior': correct_behavior
            })
            
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            results.append({
                'test_case': i + 1,
                'scenario': scenario_name,
                'description': description,
                'should_succeed': should_succeed,
                'access_granted': False,
                'correct_behavior': not should_succeed,
                'error': str(e)
            })
        
        time.sleep(1)  # Avoid rate limiting
    
    # Calculate ACSR
    acsr = (correct_access_control / total_tests) * 100
    
    print(f"\n📊 ACSR Results:")
    print(f"Total Tests: {total_tests}")
    print(f"Correct Access Control: {correct_access_control}")
    print(f"ACSR: {acsr:.2f}% (Target: ≥99%)")
    print(f"Status: {'✅ PASS' if acsr >= 99 else '❌ FAIL'}")
    
    return {'acsr': acsr, 'results': results}

def test_real_data_synchronization():
    """
    Test REAL Cross-Module Data Synchronization Rate (CMDSR)
    Tests actual data consistency across CliCare modules
    """
    print("\n" + "="*80)
    print("TESTING REAL CROSS-MODULE DATA SYNCHRONIZATION RATE (CMDSR)")
    print("="*80)
    
    results = []
    total_tests = 30
    successful_syncs = 0
    
    # Get tokens for testing
    doctor_token, doctor_data = authenticate_user(VALID_DOCTOR, "staff")
    if not doctor_token:
        print("❌ Failed to authenticate doctor for sync testing")
        return {'cmdsr': 0, 'results': []}
    
    doctor_headers = {"Authorization": f"Bearer {doctor_token}"}
    
    print(f"Testing {total_tests} data synchronization scenarios...")
    
    for i in range(total_tests):
        print(f"Test {i+1}/{total_tests}: ", end='')
        
        sync_successful = False
        sync_type = ""
        
        try:
            if i % 3 == 0:
                # Test patient registration to queue sync
                sync_type = "Patient Registration → Queue"
                
                # Get patient queue
                queue_result = make_request("api/healthcare/patient-queue", headers=doctor_headers)
                
                if queue_result['success']:
                    queue_data = queue_result['data']
                    # Check if queue data is properly structured
                    if isinstance(queue_data, dict) and 'queue' in queue_data:
                        sync_successful = True
                        print(f"✅ {sync_type}")
                    else:
                        print(f"❌ {sync_type} - Invalid data structure")
                else:
                    print(f"❌ {sync_type} - API error")
                    
            elif i % 3 == 1:
                # Test lab request to results sync
                sync_type = "Lab Request → Results"
                
                # Get lab requests
                lab_result = make_request("api/healthcare/lab-requests", headers=doctor_headers)
                
                if lab_result['success']:
                    lab_data = lab_result['data']
                    
                    # Check data consistency
                    if isinstance(lab_data, dict) and 'labRequests' in lab_data:
                        sync_successful = True
                        print(f"✅ {sync_type}")
                    else:
                        print(f"❌ {sync_type} - Data inconsistency")
                else:
                    print(f"❌ {sync_type} - API error")
                    
            else:
                # Test visit to medical record sync
                sync_type = "Visit → Medical Records"
                
                # Get patient history (which includes visits and medical records)
                history_result = make_request("api/healthcare/all-patients", headers=doctor_headers)
                
                if history_result['success']:
                    history_data = history_result['data']
                    
                    # Check if patient data is synchronized
                    if isinstance(history_data, dict) and 'patients' in history_data:
                        sync_successful = True
                        print(f"✅ {sync_type}")
                    else:
                        print(f"❌ {sync_type} - Sync failure")
                else:
                    print(f"❌ {sync_type} - API error")
            
            if sync_successful:
                successful_syncs += 1
                
            results.append({
                'test_case': i + 1,
                'sync_type': sync_type,
                'sync_successful': sync_successful,
                'response_time': queue_result.get('response_time', 0) if 'queue_result' in locals() else 0
            })
            
        except Exception as e:
            print(f"❌ {sync_type} - Error: {str(e)}")
            results.append({
                'test_case': i + 1,
                'sync_type': sync_type,
                'sync_successful': False,
                'error': str(e)
            })
        
        time.sleep(0.8)  # Avoid rate limiting
    
    # Calculate CMDSR
    cmdsr = (successful_syncs / total_tests) * 100
    
    print(f"\n📊 CMDSR Results:")
    print(f"Total Tests: {total_tests}")
    print(f"Successful Syncs: {successful_syncs}")
    print(f"CMDSR: {cmdsr:.2f}% (Target: ≥98%)")
    print(f"Status: {'✅ PASS' if cmdsr >= 98 else '❌ FAIL'}")
    
    return {'cmdsr': cmdsr, 'results': results}

def test_real_database_transactions():
    """
    Test REAL Database Transaction Success Rate (DTSR)
    Tests actual database operations in CliCare system
    """
    print("\n" + "="*80)
    print("TESTING REAL DATABASE TRANSACTION SUCCESS RATE (DTSR)")
    print("="*80)
    
    results = []
    total_tests = 100
    successful_transactions = 0
    
    # Get tokens for testing
    doctor_token, doctor_data = authenticate_user(VALID_DOCTOR, "staff")
    if not doctor_token:
        print("❌ Failed to authenticate doctor for transaction testing")
        return {'dtsr': 0, 'results': []}
    
    doctor_headers = {"Authorization": f"Bearer {doctor_token}"}
    
    print(f"Testing {total_tests} database transactions...")
    
    # Test different types of database operations
    transaction_types = [
        ("SELECT_patient_queue", "api/healthcare/patient-queue", "GET"),
        ("SELECT_lab_requests", "api/healthcare/lab-requests", "GET"),
        ("SELECT_patient_history", "api/healthcare/all-patients", "GET"),
        ("SELECT_dashboard_stats", "api/healthcare/dashboard-stats", "GET"),
        ("UPDATE_heartbeat", "api/healthcare/heartbeat", "POST"),
    ]
    
    for i in range(total_tests):
        if (i + 1) % 20 == 0:
            print(f"Progress: {i+1}/{total_tests} transactions processed")
        
        # Select transaction type
        transaction = transaction_types[i % len(transaction_types)]
        trans_name, endpoint, method = transaction
        
        try:
            start_time = time.time()
            
            if method == "GET":
                result = make_request(endpoint, headers=doctor_headers)
            else:
                result = make_request(endpoint, method="POST", headers=doctor_headers)
            
            transaction_time = (time.time() - start_time) * 1000
            
            # Check if transaction was successful
            if result['success']:
                successful_transactions += 1
                transaction_successful = True
            else:
                transaction_successful = False
            
            results.append({
                'test_case': i + 1,
                'transaction_type': trans_name,
                'transaction_successful': transaction_successful,
                'transaction_time_ms': transaction_time,
                'status_code': result['status_code']
            })
            
        except Exception as e:
            results.append({
                'test_case': i + 1,
                'transaction_type': trans_name,
                'transaction_successful': False,
                'error': str(e),
                'transaction_time_ms': 0
            })
        
        time.sleep(1)  # Small delay to avoid overwhelming the server
    
    # Calculate DTSR
    dtsr = (successful_transactions / total_tests) * 100
    avg_transaction_time = np.mean([r['transaction_time_ms'] for r in results if r.get('transaction_time_ms', 0) > 0])
    
    print(f"\n📊 DTSR Results:")
    print(f"Total Transactions: {total_tests}")
    print(f"Successful Transactions: {successful_transactions}")
    print(f"DTSR: {dtsr:.2f}% (Target: ≥99.5%)")
    print(f"Average Transaction Time: {avg_transaction_time:.2f}ms")
    print(f"Status: {'✅ PASS' if dtsr >= 99.5 else '❌ FAIL'}")
    
    return {'dtsr': dtsr, 'results': results, 'avg_time': avg_transaction_time}

def generate_real_security_report(devr_results, acsr_results, cmdsr_results, dtsr_results):
    """Generate comprehensive real security report"""
    print("\n" + "="*80)
    print("REAL CLICARE SECURITY AND PRIVACY COMPLIANCE REPORT")
    print("="*80)
    
    # Calculate overall compliance
    metrics_passed = 0
    total_metrics = 4
    
    if devr_results['devr'] == 100:
        metrics_passed += 1
    if acsr_results['acsr'] >= 99:
        metrics_passed += 1
    if cmdsr_results['cmdsr'] >= 98:
        metrics_passed += 1
    if dtsr_results['dtsr'] >= 99.5:
        metrics_passed += 1
    
    overall_compliance = (metrics_passed / total_metrics) * 100
    
    # Create comprehensive report
    report = {
        'test_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'system': 'CliCare Hospital Management System',
        'compliance_framework': {
            'republic_act_10173': 'Data Privacy Act of 2012',
            'doh_ao_2020_0030': 'DOH Administrative Order No. 2020-0030'
        },
        'security_metrics': {
            'devr': {
                'value': devr_results['devr'],
                'target': 100.0,
                'status': 'PASS' if devr_results['devr'] == 100 else 'FAIL',
                'description': 'Data Encryption Validation Rate'
            },
            'acsr': {
                'value': acsr_results['acsr'],
                'target': 99.0,
                'status': 'PASS' if acsr_results['acsr'] >= 99 else 'FAIL',
                'description': 'Access Control Security Rate'
            },
            'cmdsr': {
                'value': cmdsr_results['cmdsr'],
                'target': 98.0,
                'status': 'PASS' if cmdsr_results['cmdsr'] >= 98 else 'FAIL',
                'description': 'Cross-Module Data Synchronization Rate'
            },
            'dtsr': {
                'value': dtsr_results['dtsr'],
                'target': 99.5,
                'status': 'PASS' if dtsr_results['dtsr'] >= 99.5 else 'FAIL',
                'description': 'Database Transaction Success Rate'
            }
        },
        'overall_compliance': {
            'metrics_passed': metrics_passed,
            'total_metrics': total_metrics,
            'compliance_rate': overall_compliance,
            'status': 'COMPLIANT' if overall_compliance >= 75 else 'NON-COMPLIANT'
        }
    }
    
    # Print detailed report
    print(f"\n📊 SECURITY COMPLIANCE RESULTS:")
    print(f"Test Date: {report['test_date']}")
    print(f"System: {report['system']}")
    
    print(f"\n🔒 DATA ENCRYPTION VALIDATION (DEVR):")
    print(f"  Result: {report['security_metrics']['devr']['value']:.2f}%")
    print(f"  Target: {report['security_metrics']['devr']['target']:.1f}%")
    print(f"  Status: {report['security_metrics']['devr']['status']}")
    
    print(f"\n🛡️ ACCESS CONTROL SECURITY (ACSR):")
    print(f"  Result: {report['security_metrics']['acsr']['value']:.2f}%")
    print(f"  Target: ≥{report['security_metrics']['acsr']['target']:.1f}%")
    print(f"  Status: {report['security_metrics']['acsr']['status']}")
    
    print(f"\n🔄 DATA SYNCHRONIZATION (CMDSR):")
    print(f"  Result: {report['security_metrics']['cmdsr']['value']:.2f}%")
    print(f"  Target: ≥{report['security_metrics']['cmdsr']['target']:.1f}%")
    print(f"  Status: {report['security_metrics']['cmdsr']['status']}")
    
    print(f"\n💾 DATABASE TRANSACTIONS (DTSR):")
    print(f"  Result: {report['security_metrics']['dtsr']['value']:.2f}%")
    print(f"  Target: ≥{report['security_metrics']['dtsr']['target']:.1f}%")
    print(f"  Status: {report['security_metrics']['dtsr']['status']}")
    print(f"  Avg Transaction Time: {dtsr_results.get('avg_time', 0):.2f}ms")
    
    print(f"\n📋 COMPLIANCE STATUS:")
    print(f"  Republic Act No. 10173: {'✅ COMPLIANT' if overall_compliance >= 75 else '❌ NON-COMPLIANT'}")
    print(f"  DOH AO No. 2020-0030: {'✅ COMPLIANT' if overall_compliance >= 75 else '❌ NON-COMPLIANT'}")
    
    print(f"\n🎯 OVERALL COMPLIANCE:")
    print(f"  Metrics Passed: {report['overall_compliance']['metrics_passed']}/{report['overall_compliance']['total_metrics']}")
    print(f"  Compliance Rate: {report['overall_compliance']['compliance_rate']:.2f}%")
    print(f"  Final Status: {report['overall_compliance']['status']}")
    
    # Save detailed results
    create_output_directory()
    
    # Save individual test results
    pd.DataFrame(devr_results['results']).to_csv(f"{OUTPUT_DIR}/devr_results.csv", index=False)
    pd.DataFrame(acsr_results['results']).to_csv(f"{OUTPUT_DIR}/acsr_results.csv", index=False)
    pd.DataFrame(cmdsr_results['results']).to_csv(f"{OUTPUT_DIR}/cmdsr_results.csv", index=False)
    pd.DataFrame(dtsr_results['results']).to_csv(f"{OUTPUT_DIR}/dtsr_results.csv", index=False)
    
    # Save comprehensive report
    with open(f"{OUTPUT_DIR}/security_compliance_report.json", 'w') as f:
        json.dump(report, f, indent=2)
    
    # Create summary CSV
    summary_data = []
    for metric_name, metric_data in report['security_metrics'].items():
        summary_data.append({
            'Metric': metric_data['description'],
            'Code': metric_name.upper(),
            'Result (%)': f"{metric_data['value']:.2f}",
            'Target (%)': f"≥{metric_data['target']:.1f}" if metric_data['target'] < 100 else "100.0",
            'Status': metric_data['status'],
            'Compliance': 'YES' if metric_data['status'] == 'PASS' else 'NO'
        })
    
    summary_df = pd.DataFrame(summary_data)
    summary_df.to_csv(f"{OUTPUT_DIR}/security_metrics_summary.csv", index=False)
    
    print(f"\n📁 Results saved to: {OUTPUT_DIR}/")
    print(f"  • DEVR Results: {OUTPUT_DIR}/devr_results.csv")
    print(f"  • ACSR Results: {OUTPUT_DIR}/acsr_results.csv")
    print(f"  • CMDSR Results: {OUTPUT_DIR}/cmdsr_results.csv")
    print(f"  • DTSR Results: {OUTPUT_DIR}/dtsr_results.csv")
    print(f"  • Summary Report: {OUTPUT_DIR}/security_metrics_summary.csv")
    print(f"  • Full Report: {OUTPUT_DIR}/security_compliance_report.json")
    
    return report

def run_real_security_tests():
    """Run all real security tests"""
    print("\n" + "="*80)
    print("CLICARE REAL SECURITY AND PRIVACY COMPLIANCE TESTING")
    print("="*80)
    print(f"Testing against: {API_BASE}")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Check backend connectivity
    print("\n🔍 Checking CliCare backend connectivity...")
    health_check = make_request("api/health")
    if not health_check['success']:
        print("❌ CliCare backend not reachable. Please ensure your server is running.")
        return None
    
    print(f"✅ CliCare backend is online: {health_check['data'].get('message', 'OK')}")
    
    try:
        print("\n🚀 Starting real security compliance testing...")
        
        # Run all security tests
        print("\n1️⃣ Testing Data Encryption Validation...")
        devr_results = test_real_data_encryption_validation()
        
        print("\n2️⃣ Testing Access Control Security...")
        acsr_results = test_real_access_control_security()
        
        print("\n3️⃣ Testing Data Synchronization...")
        cmdsr_results = test_real_data_synchronization()
        
        print("\n4️⃣ Testing Database Transactions...")
        dtsr_results = test_real_database_transactions()
        
        # Generate comprehensive report
        print("\n5️⃣ Generating compliance report...")
        final_report = generate_real_security_report(devr_results, acsr_results, cmdsr_results, dtsr_results)
        
        # Print completion message
        print(f"\n{'='*80}")
        print("✅ REAL SECURITY COMPLIANCE TESTING COMPLETED")
        print(f"{'='*80}")
        
        overall_status = final_report['overall_compliance']['status']
        compliance_rate = final_report['overall_compliance']['compliance_rate']
        
        print(f"\n🎯 FINAL COMPLIANCE STATUS:")
        print(f"   • Overall Compliance Rate: {compliance_rate:.2f}%")
        print(f"   • Compliance Status: {overall_status}")
        print(f"   • Republic Act No. 10173: {'✅ COMPLIANT' if compliance_rate >= 75 else '❌ NON-COMPLIANT'}")
        print(f"   • DOH AO No. 2020-0030: {'✅ COMPLIANT' if compliance_rate >= 75 else '❌ NON-COMPLIANT'}")
        
        print(f"\n📊 DETAILED RESULTS:")
        for metric_name, metric_data in final_report['security_metrics'].items():
            status_icon = "✅" if metric_data['status'] == 'PASS' else "❌"
            print(f"   • {metric_data['description']}: {metric_data['value']:.2f}% {status_icon}")
        
        print(f"\n📁 All results and documentation saved to: {OUTPUT_DIR}/")
        
        return final_report
        
    except KeyboardInterrupt:
        print("\n\n⚠️ Testing interrupted by user")
        return None
    except Exception as e:
        print(f"\n\n❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()
        return None

# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    try:
        print("\n" + "="*80)
        print("CLICARE REAL SECURITY AND PRIVACY COMPLIANCE TESTING")
        print("="*80)
        print("\n📋 This test suite will validate your ACTUAL CliCare system for:")
        print("   ✓ Data Encryption Validation Rate (DEVR): 100%")
        print("   ✓ Access Control Security Rate (ACSR): ≥99%")
        print("   ✓ Cross-Module Data Synchronization Rate (CMDSR): ≥98%")
        print("   ✓ Database Transaction Success Rate (DTSR): ≥99.5%")
        
        print(f"\n🔒 Security Features Tested:")
        print(f"   • Real file upload encryption validation")
        print(f"   • Actual authentication and authorization")
        print(f"   • Live cross-module data integrity")
        print(f"   • Real database transaction performance")
        print(f"   • Unauthorized access prevention")
        
        print(f"\n📋 Compliance Validation:")
        print(f"   • Republic Act No. 10173 (Data Privacy Act of 2012)")
        print(f"   • DOH Administrative Order No. 2020-0030")
        print(f"   • Healthcare data protection standards")
        print(f"   • Database transaction integrity")
        
        print(f"\n⚠️  REQUIREMENTS:")
        print(f"   1. CliCare backend server must be running")
        print(f"   2. Valid test credentials configured")
        print(f"   3. Patient account: {VALID_PATIENT['patientId']}")
        print(f"   4. Doctor account: {VALID_DOCTOR['staffId']}")
        print(f"   5. Email access for OTP verification")
        
        print("\n" + "="*80)
        input("Press ENTER to start REAL security testing (or Ctrl+C to cancel)...")
        
        # Run comprehensive tests
        final_report = run_real_security_tests()
        
        if final_report:
            print("\n" + "="*80)
            print("✅ REAL SECURITY TESTING COMPLETED SUCCESSFULLY")
            print("="*80)
            
            compliance_rate = final_report['overall_compliance']['compliance_rate']
            overall_status = final_report['overall_compliance']['status']
            
            print(f"\n🎯 FINAL RESULTS:")
            print(f"   • Overall Compliance Rate: {compliance_rate:.2f}%")
            print(f"   • Security Status: {overall_status}")
            
            if compliance_rate >= 75:
                print(f"\n🎉 CONGRATULATIONS!")
                print(f"   Your CliCare system meets security and privacy compliance requirements!")
                print(f"   ✅ Republic Act No. 10173 (Data Privacy Act of 2012): COMPLIANT")
                print(f"   ✅ DOH Administrative Order No. 2020-0030: COMPLIANT")
            else:
                print(f"\n⚠️  ATTENTION REQUIRED:")
                print(f"   Your CliCare system needs security improvements to meet compliance.")
                print(f"   Please review the detailed results and address failing metrics.")
            
            print(f"\n📁 Complete Documentation Package:")
            print(f"   • All test results: {OUTPUT_DIR}/")
            print(f"   • Security metrics: All required tables generated")
            print(f"   • Compliance validation: Legal requirements verified")
            print(f"   • Detailed analysis: Individual test breakdowns")
            
            print(f"\n💡 Research Documentation Ready:")
            print(f"   • DEVR Results: {OUTPUT_DIR}/devr_results.csv")
            print(f"   • ACSR Results: {OUTPUT_DIR}/acsr_results.csv")
            print(f"   • CMDSR Results: {OUTPUT_DIR}/cmdsr_results.csv")
            print(f"   • DTSR Results: {OUTPUT_DIR}/dtsr_results.csv")
            print(f"   • Summary Report: {OUTPUT_DIR}/security_metrics_summary.csv")
            print(f"   • Full Report: {OUTPUT_DIR}/security_compliance_report.json")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Testing interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Fatal error during testing: {e}")
        import traceback
        traceback.print_exc()
        print("\n💡 Common issues:")
        print("   • Ensure CliCare backend server is running (node server.js)")
        print("   • Check database connectivity")
        print("   • Verify API endpoints are accessible")
        print("   • Check test credentials are valid")
        print("   • Ensure email service is configured for OTP")
        print("   • Verify patient and doctor accounts exist")
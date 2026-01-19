"""
Phase 3 Verification Script
Tests the Flask web application and API endpoints
"""

import sys
import os
import json
import traceback

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Import Flask test client
try:
    from app import app
    print("✅ Successfully imported Flask app")
except Exception as e:
    print(f"❌ Failed to import Flask app: {str(e)}")
    traceback.print_exc()
    sys.exit(1)


def test_phase_3():
    """Run Phase 3 tests"""
    
    print("=" * 60)
    print("🧪 PHASE 3 VERIFICATION TEST")
    print("=" * 60)
    
    # Create Flask test client
    app.config['TESTING'] = True
    client = app.test_client()
    
    # Test 1: Health Check
    print("\n" + "=" * 60)
    print("TEST 1: Health Check Endpoint")
    print("=" * 60)
    
    try:
        response = client.get('/health')
        data = json.loads(response.data)
        
        if response.status_code == 200 and data.get('status') == 'healthy':
            print("✅ Health check passed")
            print(f"   Status: {data['status']}")
        else:
            print("❌ Health check failed")
            return False
    except Exception as e:
        print(f"❌ Health check error: {str(e)}")
        return False
    
    # Test 2: Homepage
    print("\n" + "=" * 60)
    print("TEST 2: Homepage (index.html)")
    print("=" * 60)
    
    try:
        response = client.get('/')
        
        if response.status_code == 200:
            html_content = response.data.decode('utf-8')
            
            # Validate HTML content
            required_elements = [
                'Risk Analysis Dashboard',
                'Run Risk Analysis',
                'analyzeBtn'
            ]
            
            all_present = all(elem in html_content for elem in required_elements)
            
            if all_present:
                print("✅ Homepage loaded successfully")
                print("   ✓ Title present")
                print("   ✓ Button present")
                print("   ✓ JavaScript present")
            else:
                print("❌ Homepage missing required elements")
                return False
        else:
            print(f"❌ Homepage returned status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Homepage error: {str(e)}")
        return False
    
    # Test 3: Analyze Endpoint
    print("\n" + "=" * 60)
    print("TEST 3: /analyze Endpoint")
    print("=" * 60)
    
    try:
        print("🚀 Running analysis (this may take 30-60 seconds)...\n")
        
        response = client.post('/analyze', 
                               json={},
                               content_type='application/json')
        
        if response.status_code != 200:
            print(f"❌ Request failed with status {response.status_code}")
            print(f"   Response: {response.data.decode('utf-8')}")
            return False
        
        data = json.loads(response.data)
        
        # Validate response structure
        print("\n📊 Validating response structure...")
        
        if not data.get('success'):
            print(f"❌ Analysis failed: {data.get('error', 'Unknown error')}")
            return False
        
        # Check required fields
        required_fields = ['success', 'risk_count', 'risks']
        for field in required_fields:
            if field not in data:
                print(f"❌ Missing field: {field}")
                return False
        
        print("✅ Response structure valid")
        
        # Validate risks
        risks = data['risks']
        risk_count = data['risk_count']
        
        print(f"\n✅ Analysis successful!")
        print(f"   Risks found: {risk_count}")
        
        if risks and len(risks) > 0:
            # Validate first risk structure
            sample_risk = risks[0]
            required_risk_fields = ['risk_type', 'severity', 'description', 'evidence', 'source']
            
            print("\n📋 Validating risk structure...")
            for field in required_risk_fields:
                if field in sample_risk:
                    print(f"   ✓ {field}: {sample_risk[field][:50] if isinstance(sample_risk[field], str) else sample_risk[field]}...")
                else:
                    print(f"   ❌ Missing field: {field}")
                    return False
            
            # Group by severity
            high_risks = [r for r in risks if r.get('severity') == 'high']
            medium_risks = [r for r in risks if r.get('severity') == 'medium']
            low_risks = [r for r in risks if r.get('severity') == 'low']
            
            print("\n📊 Risk Distribution:")
            print(f"   🔴 HIGH: {len(high_risks)}")
            print(f"   🟡 MEDIUM: {len(medium_risks)}")
            print(f"   🟢 LOW: {len(low_risks)}")
            
            # Show sample risk
            if len(risks) > 0:
                print("\n📋 Sample Risk:")
                r = risks[0]
                severity_emoji = {"high": "🔴", "medium": "🟡", "low": "🟢"}
                type_emoji = {"timeline": "⏰", "scope": "🎯", "technical": "⚙️", "resource": "👥"}
                
                print(f"   {severity_emoji.get(r['severity'], '⚪')} {type_emoji.get(r['risk_type'], '❓')} [{r['risk_type'].upper()}]")
                print(f"   {r['description'][:80]}...")
                print(f"   Source: {r['source']}")
        else:
            print("⚠️  No risks found (this might be expected for some projects)")
        
    except Exception as e:
        print(f"❌ Analysis endpoint error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    
    # Final Summary
    print("\n" + "=" * 60)
    print("✅ PHASE 3 VERIFICATION COMPLETE")
    print("=" * 60)
    print("\n✅ All systems operational:")
    print("  ✓ Flask app initialized")
    print("  ✓ Health endpoint working")
    print("  ✓ Frontend HTML served correctly")
    print("  ✓ /analyze endpoint functional")
    print("  ✓ JSON response structure valid")
    print(f"  ✓ {risk_count if risk_count else 0} risks extracted via API")
    
    print("\n💡 Phase 3 Architecture:")
    print("  • Backend: Flask (Python)")
    print("  • Frontend: HTML + Bootstrap + Vanilla JS")
    print("  • API: RESTful JSON endpoint")
    print("  • Agent: Cached initialization (no re-indexing)")
    
    print("\n🎉 Phase 3 Complete!")
    print("="*60)
    print("\n🚀 To run the web app:")
    print("   python app.py")
    print("\n🌐 Then open: http://localhost:5000")
    print("="*60)
    
    return True


if __name__ == "__main__":
    success = test_phase_3()
    sys.exit(0 if success else 1)

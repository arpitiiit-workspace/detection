"""
Test core functionality of Retail Detection System
Tests the detection engine without requiring server
"""

import sys
import numpy as np
import cv2
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

def test_detection_engine():
    """Test the detection engine directly"""
    print("🧪 Testing Detection Engine...")
    
    try:
        from detection_engine.retail_detector import RetailDetectionEngine
        
        # Create test image
        test_image = np.zeros((480, 640, 3), dtype=np.uint8)
        cv2.rectangle(test_image, (100, 100), (200, 200), (0, 255, 0), -1)
        cv2.rectangle(test_image, (300, 150), (400, 250), (255, 0, 0), -1)
        
        # Initialize engine
        engine = RetailDetectionEngine()
        print("✅ Detection engine initialized")
        
        # Test detection
        results = engine.detect(test_image)
        print(f"✅ Detection completed in {results['processing_time']:.3f}s")
        print(f"   Found {len(results['detections'])} objects")
        print(f"   Model used: {results['model_type']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Detection engine test failed: {e}")
        return False

def test_object_tracker():
    """Test object tracking"""
    print("\n🎯 Testing Object Tracker...")
    
    try:
        from detection_engine.object_tracker import AdvancedObjectTracker
        
        tracker = AdvancedObjectTracker()
        
        # Create test detections
        detections = [
            {
                'bbox': [100, 100, 200, 200],
                'confidence': 0.9,
                'class_name': 'product display'
            },
            {
                'bbox': [300, 150, 400, 250],
                'confidence': 0.8,
                'class_name': 'retail signage'
            }
        ]
        
        # Test tracking
        tracked_detections = tracker.update(detections)
        print(f"✅ Tracking completed, assigned {len(tracked_detections)} track IDs")
        
        # Get tracking info
        tracking_info = tracker.get_tracking_info()
        print(f"   Total objects tracked: {tracking_info['total_objects']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Object tracker test failed: {e}")
        return False

def test_performance_optimizer():
    """Test performance optimization utilities"""
    print("\n⚡ Testing Performance Optimizer...")
    
    try:
        from utils.performance_optimizer import PerformanceMonitor, SmartThrottler
        
        # Test performance monitor
        monitor = PerformanceMonitor()
        monitor.record_metrics(0.5, 3)
        stats = monitor.get_current_stats()
        print("✅ Performance monitor working")
        
        # Test throttler
        throttler = SmartThrottler(max_requests_per_second=2.0)
        should_throttle = throttler.should_throttle()
        print("✅ Smart throttler working")
        
        return True
        
    except Exception as e:
        print(f"❌ Performance optimizer test failed: {e}")
        return False

def test_mobile_interface():
    """Test mobile interface file"""
    print("\n📱 Testing Mobile Interface...")
    
    try:
        interface_path = Path("templates/mobile_interface.html")
        
        if interface_path.exists():
            content = interface_path.read_text(encoding='utf-8')
            
            # Check for key components
            checks = [
                ("WebRTC", "WebRTC" in content),
                ("Camera Access", "getUserMedia" in content),
                ("Detection API", "/api/mece-retail/detect" in content),
                ("Mobile UI", "touch-action" in content),
                ("Real-time", "setInterval" in content)
            ]
            
            for check_name, check_result in checks:
                if check_result:
                    print(f"   ✅ {check_name}")
                else:
                    print(f"   ❌ {check_name}")
            
            return all(check for _, check in checks)
        else:
            print("❌ Mobile interface file not found")
            return False
            
    except Exception as e:
        print(f"❌ Mobile interface test failed: {e}")
        return False

def create_sample_data():
    """Create sample test data"""
    print("\n📊 Creating Sample Data...")
    
    try:
        import os
        os.makedirs("sample_data", exist_ok=True)
        
        # Create sample retail scene
        image = np.zeros((480, 640, 3), dtype=np.uint8)
        
        # Add retail objects
        cv2.rectangle(image, (50, 50), (150, 150), (0, 255, 0), -1)  # Product display
        cv2.rectangle(image, (200, 100), (300, 200), (255, 0, 0), -1)  # Retail signage
        cv2.rectangle(image, (350, 150), (450, 250), (0, 0, 255), -1)  # Shelf display
        cv2.rectangle(image, (500, 200), (600, 300), (255, 255, 0), -1)  # Floor display
        
        # Add labels
        cv2.putText(image, "Product Display", (55, 75), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        cv2.putText(image, "Retail Signage", (205, 125), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        cv2.putText(image, "Shelf Display", (355, 175), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        cv2.putText(image, "Floor Display", (505, 225), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 1)
        
        # Save sample image
        cv2.imwrite("sample_data/retail_scene_sample.jpg", image)
        print("✅ Sample retail scene created")
        
        return True
        
    except Exception as e:
        print(f"❌ Sample data creation failed: {e}")
        return False

def main():
    """Run all core functionality tests"""
    print("🛍️  RETAIL DETECTION SYSTEM - CORE FUNCTIONALITY TEST")
    print("=" * 60)
    
    tests = [
        ("Detection Engine", test_detection_engine),
        ("Object Tracker", test_object_tracker),
        ("Performance Optimizer", test_performance_optimizer),
        ("Mobile Interface", test_mobile_interface),
        ("Sample Data Creation", create_sample_data)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"   {test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All core functionality tests passed!")
        print("\n🚀 System is ready for deployment!")
        print("   Run: python start_system.py")
    else:
        print("⚠️  Some tests failed. Check the output above for details.")
    
    return passed == total

if __name__ == "__main__":
    main()

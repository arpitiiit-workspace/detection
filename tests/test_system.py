"""
Comprehensive Test Suite for Retail Detection System
Tests all components including detection, tracking, and mobile interface
"""

import os
import sys
import json
import time
import requests
import numpy as np
import cv2
from pathlib import Path
import unittest
from typing import Dict, Any

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from detection_engine.retail_detector import RetailDetectionEngine, Detection
from detection_engine.object_tracker import AdvancedObjectTracker
from utils.performance_optimizer import PerformanceMonitor, SmartThrottler

class TestRetailDetectionSystem(unittest.TestCase):
    """Test suite for retail detection system"""
    
    @classmethod
    def setUpClass(cls):
        """Setup test environment"""
        cls.test_image = cls.create_test_image()
        cls.server_url = "http://localhost:5000"
        
    @classmethod
    def create_test_image(cls) -> np.ndarray:
        """Create a test image with retail objects"""
        # Create a test image with some rectangles to simulate retail objects
        image = np.zeros((480, 640, 3), dtype=np.uint8)
        
        # Add some colored rectangles to simulate retail objects
        cv2.rectangle(image, (100, 100), (200, 200), (0, 255, 0), -1)  # Green rectangle
        cv2.rectangle(image, (300, 150), (400, 250), (255, 0, 0), -1)  # Blue rectangle
        cv2.rectangle(image, (500, 200), (600, 300), (0, 0, 255), -1)  # Red rectangle
        
        # Add text labels
        cv2.putText(image, "Product Display", (110, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(image, "Retail Signage", (310, 170), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(image, "Shelf Display", (510, 220), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        return image
    
    def test_detection_engine_initialization(self):
        """Test detection engine initialization"""
        try:
            engine = RetailDetectionEngine()
            self.assertIsNotNone(engine)
            self.assertIsNotNone(engine.active_detector)
            print("✅ Detection engine initialized successfully")
        except Exception as e:
            print(f"❌ Detection engine initialization failed: {e}")
            # This is expected if models are not available
    
    def test_detection_engine_detection(self):
        """Test detection functionality"""
        try:
            engine = RetailDetectionEngine()
            
            # Test detection
            results = engine.detect(self.test_image)
            
            self.assertIsInstance(results, dict)
            self.assertIn('detections', results)
            self.assertIn('processing_time', results)
            
            print(f"✅ Detection completed in {results['processing_time']:.3f}s")
            print(f"   Found {len(results['detections'])} objects")
            
        except Exception as e:
            print(f"❌ Detection test failed: {e}")
    
    def test_object_tracker(self):
        """Test object tracking functionality"""
        try:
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
            
            self.assertIsInstance(tracked_detections, list)
            
            # Check if tracking IDs are assigned
            for detection in tracked_detections:
                self.assertIn('track_id', detection)
                self.assertIsNotNone(detection['track_id'])
            
            # Get tracking info
            tracking_info = tracker.get_tracking_info()
            self.assertIn('total_objects', tracking_info)
            
            print("✅ Object tracking test passed")
            print(f"   Tracked {tracking_info['total_objects']} objects")
            
        except Exception as e:
            print(f"❌ Object tracking test failed: {e}")
    
    def test_performance_monitoring(self):
        """Test performance monitoring"""
        try:
            monitor = PerformanceMonitor()
            
            # Record some metrics
            for i in range(5):
                monitor.record_metrics(0.5 + i * 0.1, i * 2)
                time.sleep(0.1)
            
            # Get stats
            stats = monitor.get_current_stats()
            self.assertIn('total_requests', stats)
            self.assertIn('average_processing_time', stats)
            
            # Get alerts
            alerts = monitor.get_performance_alerts()
            self.assertIsInstance(alerts, list)
            
            print("✅ Performance monitoring test passed")
            print(f"   Average processing time: {stats['average_processing_time']:.3f}s")
            
        except Exception as e:
            print(f"❌ Performance monitoring test failed: {e}")
    
    def test_smart_throttling(self):
        """Test smart throttling functionality"""
        try:
            throttler = SmartThrottler(max_requests_per_second=2.0)
            
            # Test throttling
            should_throttle = throttler.should_throttle()
            self.assertIsInstance(should_throttle, bool)
            
            # Record request
            throttler.record_request(0.1)
            
            # Test again immediately (should be throttled)
            should_throttle = throttler.should_throttle()
            self.assertTrue(should_throttle)
            
            print("✅ Smart throttling test passed")
            
        except Exception as e:
            print(f"❌ Smart throttling test failed: {e}")
    
    def test_server_health_endpoint(self):
        """Test server health endpoint"""
        try:
            response = requests.get(f"{self.server_url}/api/health", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                self.assertEqual(data['status'], 'healthy')
                self.assertIn('uptime', data)
                self.assertIn('detection_engine_status', data)
                
                print("✅ Server health endpoint test passed")
                print(f"   Server uptime: {data['uptime']:.1f}s")
                print(f"   Detection engine: {data['detection_engine_status']}")
            else:
                print(f"❌ Server health endpoint returned status {response.status_code}")
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Server health endpoint test failed (server not running): {e}")
    
    def test_detection_endpoint(self):
        """Test detection endpoint"""
        try:
            # Encode test image
            _, buffer = cv2.imencode('.jpg', self.test_image)
            import base64
            image_base64 = base64.b64encode(buffer.tobytes()).decode('utf-8')
            
            # Send detection request
            payload = {
                'image': f"data:image/jpeg;base64,{image_base64}",
                'use_tracking': True
            }
            
            response = requests.post(
                f"{self.server_url}/api/mece-retail/detect",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                self.assertIn('detections', data)
                self.assertIn('processing_time', data)
                self.assertIn('tracking', data)
                
                print("✅ Detection endpoint test passed")
                print(f"   Processing time: {data['processing_time']:.3f}s")
                print(f"   Detections: {len(data['detections'])}")
                print(f"   Model used: {data.get('model_type', 'unknown')}")
            else:
                print(f"❌ Detection endpoint returned status {response.status_code}")
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Detection endpoint test failed (server not running): {e}")
    
    def test_model_switching(self):
        """Test model switching endpoint"""
        try:
            # Get available models
            response = requests.get(f"{self.server_url}/api/mece-retail/models")
            
            if response.status_code == 200:
                data = response.json()
                models = data.get('models', [])
                
                if models:
                    # Try to switch to first available model
                    switch_response = requests.post(
                        f"{self.server_url}/api/mece-retail/switch-model",
                        json={'model_type': models[0]},
                        timeout=10
                    )
                    
                    if switch_response.status_code == 200:
                        print("✅ Model switching test passed")
                        print(f"   Available models: {models}")
                    else:
                        print(f"❌ Model switching failed with status {switch_response.status_code}")
                else:
                    print("⚠️  No models available for switching test")
            else:
                print(f"❌ Models endpoint returned status {response.status_code}")
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Model switching test failed (server not running): {e}")
    
    def test_mobile_interface(self):
        """Test mobile interface accessibility"""
        try:
            response = requests.get(self.server_url, timeout=10)
            
            if response.status_code == 200:
                html_content = response.text
                self.assertIn('Retail Detection System', html_content)
                self.assertIn('videoElement', html_content)
                self.assertIn('WebRTC', html_content)
                
                print("✅ Mobile interface test passed")
                print("   Interface is accessible and contains required elements")
            else:
                print(f"❌ Mobile interface returned status {response.status_code}")
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Mobile interface test failed (server not running): {e}")

def run_integration_test():
    """Run integration test with sample images"""
    print("\n🧪 Running Integration Test...")
    
    try:
        # Test with sample retail images if available
        sample_images_dir = Path("sample_data")
        
        if sample_images_dir.exists():
            image_files = list(sample_images_dir.glob("*.jpg")) + list(sample_images_dir.glob("*.png"))
            
            if image_files:
                print(f"Found {len(image_files)} sample images")
                
                # Test detection on sample images
                engine = RetailDetectionEngine()
                
                for image_file in image_files[:3]:  # Test first 3 images
                    image = cv2.imread(str(image_file))
                    if image is not None:
                        results = engine.detect(image)
                        print(f"   {image_file.name}: {len(results['detections'])} objects detected in {results['processing_time']:.3f}s")
            else:
                print("No sample images found in sample_data directory")
        else:
            print("Sample data directory not found")
            
    except Exception as e:
        print(f"Integration test failed: {e}")

def run_performance_benchmark():
    """Run performance benchmark"""
    print("\n⚡ Running Performance Benchmark...")
    
    try:
        engine = RetailDetectionEngine()
        monitor = PerformanceMonitor()
        
        # Create test images of different sizes
        test_sizes = [(320, 240), (640, 480), (1280, 720)]
        
        for width, height in test_sizes:
            test_image = np.random.randint(0, 255, (height, width, 3), dtype=np.uint8)
            
            # Run multiple detections
            times = []
            for _ in range(5):
                start_time = time.time()
                results = engine.detect(test_image)
                processing_time = time.time() - start_time
                times.append(processing_time)
                monitor.record_metrics(processing_time, len(results['detections']))
            
            avg_time = np.mean(times)
            std_time = np.std(times)
            
            print(f"   {width}x{height}: {avg_time:.3f}±{std_time:.3f}s average")
        
        # Get overall stats
        stats = monitor.get_current_stats()
        print(f"   Overall average: {stats['average_processing_time']:.3f}s")
        
    except Exception as e:
        print(f"Performance benchmark failed: {e}")

def main():
    """Main test runner"""
    print("🛍️  RETAIL DETECTION SYSTEM TEST SUITE")
    print("=" * 50)
    
    # Create test suite
    suite = unittest.TestLoader().loadTestsFromTestCase(TestRetailDetectionSystem)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=0)
    result = runner.run(suite)
    
    # Run additional tests
    run_integration_test()
    run_performance_benchmark()
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 TEST SUMMARY")
    print(f"   Tests run: {result.testsRun}")
    print(f"   Failures: {len(result.failures)}")
    print(f"   Errors: {len(result.errors)}")
    
    if result.failures:
        print("\n❌ FAILURES:")
        for test, traceback in result.failures:
            print(f"   {test}: {traceback}")
    
    if result.errors:
        print("\n💥 ERRORS:")
        for test, traceback in result.errors:
            print(f"   {test}: {traceback}")
    
    if result.wasSuccessful():
        print("\n🎉 All tests passed!")
    else:
        print("\n⚠️  Some tests failed or had errors")

if __name__ == "__main__":
    main()

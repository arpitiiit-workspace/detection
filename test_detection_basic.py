"""
Test basic detection functionality before advanced tracking
"""

import sys
import os
import cv2
import numpy as np
import time
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

def test_basic_detection():
    """Test basic detection on sample images"""
    print("🔍 Testing Basic Detection Functionality...")
    
    try:
        from detection_engine.retail_detector import RetailDetectionEngine
        
        # Initialize detection engine
        engine = RetailDetectionEngine()
        print("✅ Detection engine initialized")
        
        # Test with one of the sample images
        image_file = "51542564_product_2.jpg"
        image_path = f"sample_data/{image_file}"
        image = cv2.imread(image_path)
        
        if image is None:
            print(f"❌ Failed to load image: {image_file}")
            return
        
        print(f"📸 Testing detection on: {image_file}")
        print(f"   Image shape: {image.shape}")
        
        # Test detection WITHOUT tracking first
        print("\n🔍 Testing detection WITHOUT tracking:")
        start_time = time.time()
        results_no_tracking = engine.detect(image, use_tracking=False)
        processing_time = time.time() - start_time
        
        print(f"   Processing time: {processing_time:.3f}s")
        print(f"   Objects detected: {len(results_no_tracking['detections'])}")
        
        for i, detection in enumerate(results_no_tracking['detections']):
            print(f"      {i+1}. {detection['class_name']} - Conf:{detection['confidence']:.2f} - Bbox:{detection['bbox']}")
        
        # Test detection WITH tracking
        print("\n🎯 Testing detection WITH advanced tracking:")
        start_time = time.time()
        results_with_tracking = engine.detect(image, use_tracking=True)
        processing_time = time.time() - start_time
        
        print(f"   Processing time: {processing_time:.3f}s")
        print(f"   Objects detected: {len(results_with_tracking['detections'])}")
        print(f"   Tracking info: {results_with_tracking['tracking']}")
        
        for i, detection in enumerate(results_with_tracking['detections']):
            track_id = detection.get('track_id', 'None')
            age = detection.get('age', 0)
            hits = detection.get('hits', 0)
            state = detection.get('state', 'Unknown')
            print(f"      {i+1}. ID:{track_id} - {detection['class_name']} - Conf:{detection['confidence']:.2f}")
            print(f"         Age:{age}s - Hits:{hits} - State:{state}")
        
        # Test multiple detections to see tracking persistence
        print("\n🔄 Testing tracking persistence across multiple detections:")
        for i in range(5):
            print(f"\n   Detection {i+1}:")
            start_time = time.time()
            results = engine.detect(image, use_tracking=True)
            processing_time = time.time() - start_time
            
            print(f"      Processing time: {processing_time:.3f}s")
            print(f"      Objects: {len(results['detections'])}")
            
            for j, detection in enumerate(results['detections']):
                track_id = detection.get('track_id', 'None')
                age = detection.get('age', 0)
                hits = detection.get('hits', 0)
                state = detection.get('state', 'Unknown')
                print(f"         {j+1}. ID:{track_id} - {detection['class_name']} - Age:{age}s - Hits:{hits} - State:{state}")
        
        return True
        
    except Exception as e:
        print(f"❌ Basic detection test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_detection_with_different_thresholds():
    """Test detection with different confidence thresholds"""
    print("\n🎚️ Testing Detection with Different Confidence Thresholds...")
    
    try:
        from detection_engine.retail_detector import RetailDetectionEngine
        
        engine = RetailDetectionEngine()
        
        # Test image
        image_file = "51542564_product_2.jpg"
        image_path = f"sample_data/{image_file}"
        image = cv2.imread(image_path)
        
        if image is None:
            print(f"❌ Failed to load image: {image_file}")
            return
        
        # Test different thresholds
        thresholds = [0.1, 0.3, 0.5, 0.7, 0.9]
        
        for threshold in thresholds:
            print(f"\n   Testing with confidence threshold: {threshold}")
            
            # Modify the active detector's confidence threshold
            if hasattr(engine.active_detector, 'config'):
                original_threshold = engine.active_detector.config.confidence_threshold
                engine.active_detector.config.confidence_threshold = threshold
                
                # Test detection
                start_time = time.time()
                results = engine.detect(image, use_tracking=False)
                processing_time = time.time() - start_time
                
                print(f"      Processing time: {processing_time:.3f}s")
                print(f"      Objects detected: {len(results['detections'])}")
                
                for i, detection in enumerate(results['detections']):
                    print(f"         {i+1}. {detection['class_name']} - Conf:{detection['confidence']:.2f}")
                
                # Restore original threshold
                engine.active_detector.config.confidence_threshold = original_threshold
        
        return True
        
    except Exception as e:
        print(f"❌ Threshold testing failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main test function"""
    print("🔍 BASIC DETECTION FUNCTIONALITY TEST")
    print("=" * 50)
    
    # Test basic detection
    basic_success = test_basic_detection()
    
    # Test different thresholds
    threshold_success = test_detection_with_different_thresholds()
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 BASIC DETECTION TEST SUMMARY")
    print(f"   Basic detection: {'✅ PASSED' if basic_success else '❌ FAILED'}")
    print(f"   Threshold testing: {'✅ PASSED' if threshold_success else '❌ FAILED'}")
    
    if basic_success and threshold_success:
        print("\n🎉 Basic detection functionality is working!")
        print("   - Detection engine is functional")
        print("   - Advanced tracking is integrated")
        print("   - Ready for video testing")
    else:
        print("\n⚠️  Some basic detection tests failed")

if __name__ == "__main__":
    main()

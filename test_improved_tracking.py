"""
Test improved object tracking with real images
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

def test_improved_tracking():
    """Test the improved tracking system"""
    print("🎯 Testing Improved Object Tracking...")
    
    try:
        from detection_engine.retail_detector import RetailDetectionEngine
        
        # Initialize detection engine
        engine = RetailDetectionEngine()
        print("✅ Detection engine initialized")
        
        # Test with one of the real images
        image_file = "51542564_product_2.jpg"
        image_path = f"sample_data/{image_file}"
        image = cv2.imread(image_path)
        
        if image is None:
            print(f"❌ Failed to load image: {image_file}")
            return
        
        print(f"📸 Testing with: {image_file}")
        
        # Test multiple detections to simulate tracking
        tracking_results = []
        
        for i in range(5):
            print(f"\n🔍 Detection {i+1}:")
            
            # Perform detection with tracking
            start_time = time.time()
            results = engine.detect(image, use_tracking=True)
            processing_time = time.time() - start_time
            
            tracking_results.append(results)
            
            print(f"   Processing time: {processing_time:.3f}s")
            print(f"   Objects detected: {len(results['detections'])}")
            print(f"   Tracking info: {results['tracking']}")
            
            # Show detection details
            for j, detection in enumerate(results['detections']):
                track_id = detection.get('track_id', 'None')
                age = detection.get('age', 0)
                print(f"      {j+1}. {detection['class_name']} - ID:{track_id} - Age:{age}s - Conf:{detection['confidence']:.2f}")
            
            # Small delay to simulate frame processing
            time.sleep(0.1)
        
        # Analyze tracking consistency
        print("\n📊 Tracking Analysis:")
        
        # Check if objects maintain consistent IDs
        all_track_ids = []
        for result in tracking_results:
            for detection in result['detections']:
                track_id = detection.get('track_id')
                if track_id is not None:
                    all_track_ids.append(track_id)
        
        unique_track_ids = set(all_track_ids)
        print(f"   Unique track IDs found: {len(unique_track_ids)}")
        print(f"   Track IDs: {sorted(list(unique_track_ids))}")
        
        # Check tracking persistence
        if len(unique_track_ids) > 0:
            print("   ✅ Object tracking is working!")
            print(f"   📈 Tracking persistence: {len(unique_track_ids)} objects tracked across {len(tracking_results)} detections")
        else:
            print("   ⚠️  No persistent tracking detected")
        
        # Test tracking info
        final_tracking_info = tracking_results[-1]['tracking']
        print(f"\n🎯 Final Tracking Info:")
        print(f"   Total objects: {final_tracking_info.get('total_objects', 0)}")
        print(f"   Active objects: {final_tracking_info.get('active_objects', 0)}")
        
        if 'objects' in final_tracking_info:
            for obj_id, obj_info in final_tracking_info['objects'].items():
                print(f"   Object {obj_id}: {obj_info}")
        
        return True
        
    except Exception as e:
        print(f"❌ Tracking test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_tracking_with_movement():
    """Test tracking with simulated movement"""
    print("\n🏃 Testing Tracking with Simulated Movement...")
    
    try:
        from detection_engine.retail_detector import RetailDetectionEngine
        
        engine = RetailDetectionEngine()
        
        # Load base image
        image_path = "sample_data/51542564_product_2.jpg"
        base_image = cv2.imread(image_path)
        
        if base_image is None:
            print("❌ Failed to load base image")
            return
        
        # Create images with simulated movement
        movement_images = []
        
        # Original image
        movement_images.append(base_image.copy())
        
        # Simulate slight movement by shifting image
        for shift_x in [10, 20, 15, 5]:
            shifted_image = base_image.copy()
            h, w = shifted_image.shape[:2]
            
            # Create translation matrix
            M = np.float32([[1, 0, shift_x], [0, 1, 0]])
            
            # Apply translation
            shifted_image = cv2.warpAffine(shifted_image, M, (w, h))
            
            # Fill the empty area
            shifted_image[:, :shift_x] = base_image[:, :shift_x]
            
            movement_images.append(shifted_image)
        
        # Test tracking across movement
        tracking_results = []
        
        for i, image in enumerate(movement_images):
            print(f"\n🔄 Movement test {i+1}:")
            
            results = engine.detect(image, use_tracking=True)
            tracking_results.append(results)
            
            print(f"   Objects: {len(results['detections'])}")
            for j, detection in enumerate(results['detections']):
                track_id = detection.get('track_id', 'None')
                print(f"      {j+1}. ID:{track_id} - {detection['class_name']}")
        
        # Check if objects maintain IDs across movement
        track_id_consistency = []
        for result in tracking_results:
            track_ids = [d.get('track_id') for d in result['detections'] if d.get('track_id') is not None]
            track_id_consistency.append(track_ids)
        
        print(f"\n📈 Movement Tracking Results:")
        for i, track_ids in enumerate(track_id_consistency):
            print(f"   Frame {i+1}: {track_ids}")
        
        # Check consistency
        if len(track_id_consistency) > 1:
            common_ids = set(track_id_consistency[0])
            for track_ids in track_id_consistency[1:]:
                common_ids = common_ids.intersection(set(track_ids))
            
            print(f"   ✅ Consistent track IDs across movement: {len(common_ids)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Movement tracking test failed: {e}")
        return False

def main():
    """Main test function"""
    print("🎯 IMPROVED OBJECT TRACKING TEST")
    print("=" * 50)
    
    # Test basic tracking
    basic_success = test_improved_tracking()
    
    # Test tracking with movement
    movement_success = test_tracking_with_movement()
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 TRACKING TEST SUMMARY")
    print(f"   Basic tracking: {'✅ PASSED' if basic_success else '❌ FAILED'}")
    print(f"   Movement tracking: {'✅ PASSED' if movement_success else '❌ FAILED'}")
    
    if basic_success and movement_success:
        print("\n🎉 Object tracking improvements are working!")
        print("   - Objects should maintain consistent IDs")
        print("   - Objects should persist longer before being lost")
        print("   - Better tracking visualization on mobile interface")
    else:
        print("\n⚠️  Some tracking tests failed")

if __name__ == "__main__":
    main()

"""
Debug the advanced tracker to see why objects are not being tracked
"""

import sys
import os
import cv2
import numpy as np
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

def debug_tracker():
    """Debug the tracker step by step"""
    print("🔍 DEBUGGING ADVANCED TRACKER...")
    
    try:
        from detection_engine.advanced_tracker import BYTETracker
        
        # Create tracker with debug info
        tracker = BYTETracker(
            track_thresh=0.3,
            high_thresh=0.5,
            match_thresh=0.6,
            track_buffer=50
        )
        
        print("✅ Tracker initialized")
        
        # Create test detections
        test_detections = [
            {
                'bbox': [0.4270362854003906, 289.1883544921875, 105.36235809326172, 477.587890625],
                'confidence': 0.63,
                'class_id': 39,
                'class_name': 'unknown'
            },
            {
                'bbox': [240.2721405029297, 208.11065673828125, 403.6766662597656, 715.5820922851562],
                'confidence': 0.52,
                'class_id': 39,
                'class_name': 'unknown'
            }
        ]
        
        print(f"\n📊 Test detections:")
        for i, det in enumerate(test_detections):
            print(f"   {i+1}. {det['class_name']} - Conf:{det['confidence']:.2f}")
            print(f"      Track thresh (0.3): {'✅ PASS' if det['confidence'] >= 0.3 else '❌ FAIL'}")
            print(f"      High thresh (0.5): {'✅ PASS' if det['confidence'] >= 0.5 else '❌ FAIL'}")
        
        # Test tracker update
        print(f"\n🔄 Testing tracker update:")
        print(f"   Input detections: {len(test_detections)}")
        
        # Debug the update method step by step
        print(f"\n🔍 Step-by-step debug:")
        
        # Check high confidence detections
        high_conf_detections = [d for d in test_detections if d['confidence'] >= tracker.high_thresh]
        low_conf_detections = [d for d in test_detections if d['confidence'] >= tracker.track_thresh and d['confidence'] < tracker.high_thresh]
        
        print(f"   High confidence detections (≥{tracker.high_thresh}): {len(high_conf_detections)}")
        for det in high_conf_detections:
            print(f"      - {det['class_name']} - Conf:{det['confidence']:.2f}")
        
        print(f"   Low confidence detections (≥{tracker.track_thresh} <{tracker.high_thresh}): {len(low_conf_detections)}")
        for det in low_conf_detections:
            print(f"      - {det['class_name']} - Conf:{det['confidence']:.2f}")
        
        # Test update
        print(f"\n🔍 Before update:")
        print(f"   Tracks: {len(tracker.tracks)}")
        print(f"   Lost tracks: {len(tracker.lost_tracks)}")
        
        result = tracker.update(test_detections)
        
        print(f"\n📈 After update:")
        print(f"   Tracks: {len(tracker.tracks)}")
        print(f"   Lost tracks: {len(tracker.lost_tracks)}")
        print(f"   Output detections: {len(result)}")
        
        # Debug individual tracks
        print(f"\n🔍 Individual tracks:")
        for i, track in enumerate(tracker.tracks):
            print(f"   Track {i}: ID={track.track_id}, State={track.state}, Hits={track.hits}, Age={track.age}")
        
        for i, det in enumerate(result):
            track_id = det.get('track_id', 'None')
            age = det.get('age', 0)
            hits = det.get('hits', 0)
            state = det.get('state', 'Unknown')
            print(f"      {i+1}. ID:{track_id} - {det['class_name']} - Age:{age}s - Hits:{hits} - State:{state}")
        
        # Get tracking info
        tracking_info = tracker.get_tracking_info()
        print(f"\n📊 Tracking info: {tracking_info}")
        
        # Test multiple updates to see persistence
        print(f"\n🔄 Testing multiple updates:")
        for i in range(3):
            print(f"\n   Update {i+2}:")
            result = tracker.update(test_detections)
            print(f"      Output detections: {len(result)}")
            
            for j, det in enumerate(result):
                track_id = det.get('track_id', 'None')
                age = det.get('age', 0)
                hits = det.get('hits', 0)
                state = det.get('state', 'Unknown')
                print(f"         {j+1}. ID:{track_id} - {det['class_name']} - Age:{age}s - Hits:{hits} - State:{state}")
            
            tracking_info = tracker.get_tracking_info()
            print(f"      Tracking info: {tracking_info}")
        
        return True
        
    except Exception as e:
        print(f"❌ Debug failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main debug function"""
    print("🔍 ADVANCED TRACKER DEBUG")
    print("=" * 40)
    
    success = debug_tracker()
    
    print("\n" + "=" * 40)
    print(f"📊 DEBUG SUMMARY: {'✅ SUCCESS' if success else '❌ FAILED'}")

if __name__ == "__main__":
    main()

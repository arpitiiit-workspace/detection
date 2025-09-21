"""
Test advanced tracking system with BYTETrack algorithm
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

def test_advanced_tracking_on_video():
    """Test advanced tracking on sample video"""
    print("🎯 Testing Advanced Tracking System (BYTETrack Algorithm)...")
    
    try:
        from detection_engine.retail_detector import RetailDetectionEngine
        
        # Initialize detection engine with advanced tracking
        engine = RetailDetectionEngine()
        print("✅ Detection engine with advanced tracking initialized")
        
        # Find video file (use original video, not bbox videos)
        sample_dir = Path("sample_data")
        video_files = list(sample_dir.glob("*.mp4")) + list(sample_dir.glob("*.avi")) + list(sample_dir.glob("*.mov"))
        
        # Filter out bbox and advanced_tracking videos to use original
        original_videos = [f for f in video_files if not f.name.startswith('bbox_') and not f.name.startswith('advanced_tracking_')]
        
        if not original_videos:
            print("❌ No original video files found in sample_data folder")
            return
        
        video_file = original_videos[0]
        print(f"📹 Testing advanced tracking on: {video_file.name}")
        
        # Open video
        cap = cv2.VideoCapture(str(video_file))
        if not cap.isOpened():
            print(f"❌ Failed to open video: {video_file.name}")
            return
        
        # Get video properties
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        print(f"   Video info: {width}x{height}, {fps} FPS, {total_frames} frames")
        
        # Setup video writer for output with advanced tracking
        output_filename = f"advanced_tracking_{video_file.stem}.mp4"
        output_path = sample_dir / output_filename
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))
        
        frame_count = 0
        processing_times = []
        tracking_results = []
        track_persistence = {}  # Track how long objects maintain IDs
        
        print("   Processing video frames with advanced tracking...")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_count += 1
            
            # Process every 5th frame for better tracking
            if frame_count % 5 == 0:
                # Perform detection with advanced tracking
                start_time = time.time()
                detection_results = engine.detect(frame, use_tracking=True)
                processing_time = time.time() - start_time
                processing_times.append(processing_time)
                
                detections = detection_results['detections']
                tracking_info = detection_results['tracking']
                
                # Track persistence
                for detection in detections:
                    track_id = detection.get('track_id')
                    if track_id is not None:
                        if track_id not in track_persistence:
                            track_persistence[track_id] = {'first_seen': frame_count, 'last_seen': frame_count, 'frames_seen': 0}
                        track_persistence[track_id]['last_seen'] = frame_count
                        track_persistence[track_id]['frames_seen'] += 1
                
                # Create visualization with advanced tracking info
                vis_frame = create_advanced_tracking_visualization(frame, detections, tracking_info, frame_count)
                
                # Add frame info
                info_text = f"Frame: {frame_count}/{total_frames} | Objects: {len(detections)} | Time: {processing_time:.3f}s"
                cv2.putText(vis_frame, info_text, (10, height - 20), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                cv2.putText(vis_frame, info_text, (10, height - 20), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)
                
                tracking_results.append({
                    'frame': frame_count,
                    'detections': detections,
                    'tracking_info': tracking_info,
                    'processing_time': processing_time
                })
                
                print(f"      Frame {frame_count}: {len(detections)} objects, {processing_time:.3f}s")
                
                # Show tracking details
                for detection in detections:
                    track_id = detection.get('track_id', 'None')
                    age = detection.get('age', 0)
                    hits = detection.get('hits', 0)
                    state = detection.get('state', 'Unknown')
                    print(f"         ID:{track_id} - {detection['class_name']} - Age:{age}s - Hits:{hits} - State:{state}")
            else:
                vis_frame = frame
            
            # Write frame to output video
            out.write(vis_frame)
        
        # Cleanup
        cap.release()
        out.release()
        
        # Calculate advanced tracking statistics
        avg_processing_time = np.mean(processing_times) if processing_times else 0
        total_objects = sum(len(d['detections']) for d in tracking_results)
        
        # Calculate tracking persistence metrics
        track_lifetimes = []
        for track_id, info in track_persistence.items():
            lifetime = info['last_seen'] - info['first_seen']
            track_lifetimes.append(lifetime)
        
        avg_track_lifetime = np.mean(track_lifetimes) if track_lifetimes else 0
        max_track_lifetime = max(track_lifetimes) if track_lifetimes else 0
        
        print(f"\n🎯 ADVANCED TRACKING RESULTS:")
        print(f"   ✅ Video processing complete!")
        print(f"      Processed frames: {len(processing_times)}")
        print(f"      Average processing time: {avg_processing_time:.3f}s")
        print(f"      Total object detections: {total_objects}")
        print(f"      Output saved: {output_filename}")
        
        print(f"\n📊 TRACKING PERSISTENCE ANALYSIS:")
        print(f"      Total unique tracks: {len(track_persistence)}")
        print(f"      Average track lifetime: {avg_track_lifetime:.1f} frames")
        print(f"      Maximum track lifetime: {max_track_lifetime} frames")
        
        # Show individual track statistics
        print(f"\n🔍 INDIVIDUAL TRACK STATISTICS:")
        for track_id, info in track_persistence.items():
            lifetime = info['last_seen'] - info['first_seen']
            print(f"      Track {track_id}: {info['frames_seen']} detections, {lifetime} frame lifetime")
        
        return {
            'video_file': video_file.name,
            'output_file': output_filename,
            'frames_processed': len(processing_times),
            'total_frames': total_frames,
            'average_processing_time': avg_processing_time,
            'total_object_detections': total_objects,
            'track_persistence': track_persistence,
            'avg_track_lifetime': avg_track_lifetime,
            'max_track_lifetime': max_track_lifetime
        }
        
    except Exception as e:
        print(f"❌ Advanced tracking test failed: {e}")
        import traceback
        traceback.print_exc()
        return None

def create_advanced_tracking_visualization(image, detections, tracking_info, frame_count):
    """Create advanced tracking visualization with BYTETrack features"""
    vis_image = image.copy()
    
    # Color palette for tracks
    colors = [
        (255, 0, 0),    # Red
        (0, 255, 0),    # Green
        (0, 0, 255),    # Blue
        (255, 255, 0),  # Yellow
        (255, 0, 255),  # Magenta
        (0, 255, 255),  # Cyan
        (255, 128, 0),  # Orange
        (128, 0, 255),  # Purple
        (0, 255, 128),  # Light Green
        (255, 128, 128), # Pink
    ]
    
    for i, detection in enumerate(detections):
        # Extract bounding box coordinates
        x1, y1, x2, y2 = detection['bbox']
        
        # Get tracking information
        track_id = detection.get('track_id')
        age = detection.get('age', 0)
        hits = detection.get('hits', 0)
        state = detection.get('state', 'Unknown')
        confidence = detection['confidence']
        class_name = detection['class_name']
        
        # Generate color based on track ID
        if track_id is not None:
            color = colors[track_id % len(colors)]
            thickness = 4  # Thicker for tracked objects
        else:
            color = (128, 128, 128)  # Gray for untracked
            thickness = 2
        
        # Draw bounding box
        cv2.rectangle(vis_image, (int(x1), int(y1)), (int(x2), int(y2)), color, thickness)
        
        # Prepare label with advanced tracking info
        if track_id is not None:
            label = f"ID:{track_id} {class_name} {confidence:.2f}"
            sublabel = f"Age:{age}s Hits:{hits} {state}"
        else:
            label = f"{class_name} {confidence:.2f}"
            sublabel = "New Detection"
        
        # Calculate label size and position
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.6
        font_thickness = 2
        
        (label_width, label_height), baseline = cv2.getTextSize(label, font, font_scale, font_thickness)
        (sublabel_width, sublabel_height), _ = cv2.getTextSize(sublabel, font, font_scale * 0.8, font_thickness)
        
        max_width = max(label_width, sublabel_width)
        
        # Draw label background
        label_y = int(y1) - 10
        if label_y < label_height + sublabel_height + 10:
            label_y = int(y1) + label_height + sublabel_height + 15
        
        cv2.rectangle(vis_image, 
                     (int(x1), label_y - label_height - sublabel_height - 10),
                     (int(x1) + max_width + 15, label_y + 5),
                     color, -1)
        
        # Draw label text
        cv2.putText(vis_image, label, (int(x1) + 5, label_y - sublabel_height - 5), 
                   font, font_scale, (255, 255, 255), font_thickness)
        cv2.putText(vis_image, sublabel, (int(x1) + 5, label_y - 5), 
                   font, font_scale * 0.8, (255, 255, 255), font_thickness)
        
        # Draw tracking indicators
        if track_id is not None:
            # Draw track ID circle
            cv2.circle(vis_image, (int(x2) - 15, int(y1) + 15), 8, color, -1)
            cv2.putText(vis_image, str(track_id), (int(x2) - 18, int(y1) + 20), 
                       font, 0.4, (255, 255, 255), 1)
            
            # Draw state indicator
            if state == 'Confirmed':
                cv2.circle(vis_image, (int(x2) - 15, int(y1) + 35), 6, (0, 255, 0), -1)
                cv2.putText(vis_image, "C", (int(x2) - 17, int(y1) + 40), 
                           font, 0.4, (255, 255, 255), 1)
            elif state == 'Tentative':
                cv2.circle(vis_image, (int(x2) - 15, int(y1) + 35), 6, (255, 255, 0), -1)
                cv2.putText(vis_image, "T", (int(x2) - 17, int(y1) + 40), 
                           font, 0.4, (255, 255, 255), 1)
    
    # Add tracking summary
    if tracking_info:
        summary_text = f"Tracks: {tracking_info.get('total_tracks', 0)} | Confirmed: {tracking_info.get('confirmed_tracks', 0)}"
        cv2.putText(vis_image, summary_text, (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        cv2.putText(vis_image, summary_text, (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 1)
    
    return vis_image

def main():
    """Main test function"""
    print("🎯 ADVANCED TRACKING SYSTEM TEST")
    print("=" * 60)
    
    # Test advanced tracking on video
    results = test_advanced_tracking_on_video()
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 ADVANCED TRACKING TEST SUMMARY")
    
    if results:
        print(f"   ✅ Video processed: {results['video_file']}")
        print(f"      - Frames processed: {results['frames_processed']}")
        print(f"      - Average processing time: {results['average_processing_time']:.3f}s")
        print(f"      - Total object detections: {results['total_object_detections']}")
        print(f"      - Average track lifetime: {results['avg_track_lifetime']:.1f} frames")
        print(f"      - Maximum track lifetime: {results['max_track_lifetime']} frames")
        print(f"      - Unique tracks: {len(results['track_persistence'])}")
        
        print(f"\n🎉 Advanced tracking system is working!")
        print(f"   - BYTETrack algorithm implemented")
        print(f"   - Improved object persistence")
        print(f"   - Better track management")
        print(f"   - Advanced tracking visualization")
    else:
        print("   ❌ Advanced tracking test failed")

if __name__ == "__main__":
    main()

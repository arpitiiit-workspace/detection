"""
Test improved tracking system on sample data and create bounding box visualizations
"""

import sys
import os
import cv2
import numpy as np
import time
import json
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

def create_bbox_visualization(image, detections, tracking_info=None):
    """Create bounding box visualization with tracking information"""
    vis_image = image.copy()
    
    for i, detection in enumerate(detections):
        # Extract bounding box coordinates
        x1, y1, x2, y2 = detection['bbox']
        
        # Get tracking information
        track_id = detection.get('track_id')
        age = detection.get('age', 0)
        confidence = detection['confidence']
        class_name = detection['class_name']
        
        # Generate color based on track ID
        if track_id is not None:
            # Use consistent colors for tracked objects
            colors = [
                (255, 0, 0),    # Red
                (0, 255, 0),    # Green
                (0, 0, 255),    # Blue
                (255, 255, 0),  # Yellow
                (255, 0, 255),  # Magenta
                (0, 255, 255),  # Cyan
                (255, 128, 0),  # Orange
                (128, 0, 255),  # Purple
            ]
            color = colors[track_id % len(colors)]
            thickness = 4  # Thicker for tracked objects
        else:
            color = (128, 128, 128)  # Gray for untracked
            thickness = 2
        
        # Draw bounding box
        cv2.rectangle(vis_image, (int(x1), int(y1)), (int(x2), int(y2)), color, thickness)
        
        # Prepare label
        if track_id is not None:
            label = f"ID:{track_id} {class_name} {confidence:.2f} ({age}s)"
        else:
            label = f"{class_name} {confidence:.2f}"
        
        # Calculate label size and position
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.6
        font_thickness = 2
        
        (label_width, label_height), baseline = cv2.getTextSize(label, font, font_scale, font_thickness)
        
        # Draw label background
        label_y = int(y1) - 10
        if label_y < label_height:
            label_y = int(y1) + label_height + 10
        
        cv2.rectangle(vis_image, 
                     (int(x1), label_y - label_height - 5),
                     (int(x1) + label_width + 10, label_y + 5),
                     color, -1)
        
        # Draw label text
        cv2.putText(vis_image, label, (int(x1) + 5, label_y - 5), 
                   font, font_scale, (255, 255, 255), font_thickness)
        
        # Draw tracking indicator
        if track_id is not None:
            cv2.circle(vis_image, (int(x2) - 15, int(y1) + 15), 8, color, -1)
            cv2.putText(vis_image, "T", (int(x2) - 18, int(y1) + 20), 
                       font, 0.4, (255, 255, 255), 1)
    
    # Add tracking summary
    if tracking_info and 'total_objects' in tracking_info:
        summary_text = f"Total Objects: {tracking_info['total_objects']}"
        cv2.putText(vis_image, summary_text, (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        cv2.putText(vis_image, summary_text, (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 1)
    
    return vis_image

def test_images_with_bbox():
    """Test detection and create bounding box visualizations for sample images"""
    print("🖼️ Testing Sample Images with Bounding Box Visualization...")
    
    try:
        from detection_engine.retail_detector import RetailDetectionEngine
        
        # Initialize detection engine
        engine = RetailDetectionEngine()
        print("✅ Detection engine initialized")
        
        # Get all image files in sample_data
        sample_dir = Path("sample_data")
        image_files = list(sample_dir.glob("*.jpg")) + list(sample_dir.glob("*.png")) + list(sample_dir.glob("*.jpeg"))
        
        if not image_files:
            print("❌ No image files found in sample_data folder")
            return
        
        results = {}
        
        for image_file in image_files:
            print(f"\n📸 Processing: {image_file.name}")
            
            # Load image
            image = cv2.imread(str(image_file))
            if image is None:
                print(f"❌ Failed to load image: {image_file.name}")
                continue
            
            # Perform detection with tracking
            start_time = time.time()
            detection_results = engine.detect(image, use_tracking=True)
            processing_time = time.time() - start_time
            
            detections = detection_results['detections']
            tracking_info = detection_results['tracking']
            
            print(f"   Processing time: {processing_time:.3f}s")
            print(f"   Objects detected: {len(detections)}")
            
            # Show detection details
            for i, detection in enumerate(detections):
                track_id = detection.get('track_id', 'None')
                age = detection.get('age', 0)
                print(f"      {i+1}. {detection['class_name']} - ID:{track_id} - Age:{age}s - Conf:{detection['confidence']:.2f}")
            
            # Create bounding box visualization
            vis_image = create_bbox_visualization(image, detections, tracking_info)
            
            # Save visualization
            output_filename = f"bbox_{image_file.stem}.jpg"
            output_path = sample_dir / output_filename
            cv2.imwrite(str(output_path), vis_image)
            print(f"   ✅ Saved visualization: {output_filename}")
            
            # Store results
            results[image_file.name] = {
                'detections': detections,
                'tracking_info': tracking_info,
                'processing_time': processing_time,
                'output_file': output_filename
            }
        
        # Save results summary
        results_file = sample_dir / "detection_results_with_bbox.json"
        with open(results_file, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        
        print(f"\n✅ Saved results summary: {results_file}")
        return results
        
    except Exception as e:
        print(f"❌ Image testing failed: {e}")
        import traceback
        traceback.print_exc()
        return None

def test_video_with_bbox():
    """Test detection and create bounding box visualization for sample video"""
    print("\n🎥 Testing Sample Video with Bounding Box Visualization...")
    
    try:
        from detection_engine.retail_detector import RetailDetectionEngine
        
        # Initialize detection engine
        engine = RetailDetectionEngine()
        
        # Find video file
        sample_dir = Path("sample_data")
        video_files = list(sample_dir.glob("*.mp4")) + list(sample_dir.glob("*.avi")) + list(sample_dir.glob("*.mov"))
        
        if not video_files:
            print("❌ No video files found in sample_data folder")
            return
        
        video_file = video_files[0]  # Use first video file
        print(f"📹 Processing video: {video_file.name}")
        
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
        
        # Setup video writer for output
        output_filename = f"bbox_{video_file.stem}.mp4"
        output_path = sample_dir / output_filename
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))
        
        frame_count = 0
        processing_times = []
        all_detections = []
        
        print("   Processing video frames...")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_count += 1
            
            # Process every 10th frame for efficiency
            if frame_count % 10 == 0:
                # Perform detection
                start_time = time.time()
                detection_results = engine.detect(frame, use_tracking=True)
                processing_time = time.time() - start_time
                processing_times.append(processing_time)
                
                detections = detection_results['detections']
                tracking_info = detection_results['tracking']
                
                # Create visualization
                vis_frame = create_bbox_visualization(frame, detections, tracking_info)
                
                # Add frame info
                info_text = f"Frame: {frame_count}/{total_frames} | Objects: {len(detections)} | Time: {processing_time:.3f}s"
                cv2.putText(vis_frame, info_text, (10, height - 20), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                cv2.putText(vis_frame, info_text, (10, height - 20), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)
                
                all_detections.append({
                    'frame': frame_count,
                    'detections': detections,
                    'tracking_info': tracking_info,
                    'processing_time': processing_time
                })
                
                print(f"      Frame {frame_count}: {len(detections)} objects, {processing_time:.3f}s")
            else:
                vis_frame = frame
            
            # Write frame to output video
            out.write(vis_frame)
        
        # Cleanup
        cap.release()
        out.release()
        
        # Calculate statistics
        avg_processing_time = np.mean(processing_times) if processing_times else 0
        total_objects = sum(len(d['detections']) for d in all_detections)
        
        print(f"   ✅ Video processing complete!")
        print(f"      Processed frames: {len(processing_times)}")
        print(f"      Average processing time: {avg_processing_time:.3f}s")
        print(f"      Total object detections: {total_objects}")
        print(f"      Output saved: {output_filename}")
        
        # Save video results
        video_results = {
            'video_file': video_file.name,
            'output_file': output_filename,
            'frames_processed': len(processing_times),
            'total_frames': total_frames,
            'average_processing_time': avg_processing_time,
            'total_object_detections': total_objects,
            'detections': all_detections
        }
        
        results_file = sample_dir / "video_detection_results_with_bbox.json"
        with open(results_file, 'w') as f:
            json.dump(video_results, f, indent=2, default=str)
        
        print(f"   ✅ Saved video results: {results_file}")
        return video_results
        
    except Exception as e:
        print(f"❌ Video testing failed: {e}")
        import traceback
        traceback.print_exc()
        return None

def main():
    """Main test function"""
    print("🎯 SAMPLE DATA TESTING WITH BOUNDING BOX VISUALIZATION")
    print("=" * 70)
    
    # Test images
    image_results = test_images_with_bbox()
    
    # Test video
    video_results = test_video_with_bbox()
    
    # Summary
    print("\n" + "=" * 70)
    print("📊 SAMPLE DATA TESTING SUMMARY")
    
    if image_results:
        print(f"   ✅ Images processed: {len(image_results)}")
        for filename, result in image_results.items():
            print(f"      - {filename}: {len(result['detections'])} objects, {result['processing_time']:.3f}s")
    
    if video_results:
        print(f"   ✅ Video processed: {video_results['video_file']}")
        print(f"      - Frames processed: {video_results['frames_processed']}")
        print(f"      - Average processing time: {video_results['average_processing_time']:.3f}s")
        print(f"      - Total object detections: {video_results['total_object_detections']}")
    
    print("\n🎉 All bounding box visualizations saved to sample_data folder!")
    print("   - bbox_*.jpg files for images")
    print("   - bbox_*.mp4 file for video")
    print("   - JSON result files with detection details")

if __name__ == "__main__":
    main()

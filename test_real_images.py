"""
Test Retail Detection System with Real-Life Images and Video
"""

import sys
import os
import cv2
import numpy as np
import base64
import json
import time
from pathlib import Path
import requests

# Add project root to path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

def test_real_images():
    """Test detection on real-life retail images"""
    print("📸 Testing with Real-Life Retail Images...")
    
    # Real images provided by user
    real_images = [
        "51542564_product_2.jpg",
        "51600775_product_1.jpg", 
        "51641035_product_2.jpg"
    ]
    
    try:
        from detection_engine.retail_detector import RetailDetectionEngine
        
        # Initialize detection engine
        engine = RetailDetectionEngine()
        print("✅ Detection engine initialized with real models")
        
        results = []
        
        for image_file in real_images:
            print(f"\n🔍 Processing: {image_file}")
            
            # Load image
            image_path = f"sample_data/{image_file}"
            image = cv2.imread(image_path)
            
            if image is None:
                print(f"   ❌ Failed to load image: {image_file}")
                continue
            
            print(f"   📏 Image size: {image.shape[1]}x{image.shape[0]}")
            
            # Perform detection
            start_time = time.time()
            detection_results = engine.detect(image)
            processing_time = time.time() - start_time
            
            # Store results
            result = {
                'image_file': image_file,
                'processing_time': processing_time,
                'detections': detection_results['detections'],
                'model_used': detection_results['model_type'],
                'tracking_info': detection_results['tracking']
            }
            
            results.append(result)
            
            # Print results
            print(f"   ⏱️  Processing time: {processing_time:.3f}s")
            print(f"   🤖 Model used: {detection_results['model_type']}")
            print(f"   🎯 Objects detected: {len(detection_results['detections'])}")
            
            if detection_results['detections']:
                for i, detection in enumerate(detection_results['detections']):
                    bbox = detection['bbox']
                    print(f"      {i+1}. {detection['class_name']} (confidence: {detection['confidence']:.2f})")
                    print(f"         Bounding box: [{bbox[0]:.0f}, {bbox[1]:.0f}, {bbox[2]:.0f}, {bbox[3]:.0f}]")
            else:
                print("      No retail objects detected")
            
            # Create annotated image
            annotated_image = image.copy()
            for detection in detection_results['detections']:
                bbox = detection['bbox']
                x1, y1, x2, y2 = map(int, bbox)
                
                # Draw bounding box
                cv2.rectangle(annotated_image, (x1, y1), (x2, y2), (0, 255, 0), 3)
                
                # Draw label
                label = f"{detection['class_name']} {detection['confidence']:.2f}"
                cv2.putText(annotated_image, label, (x1, y1-10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # Save annotated image
            output_path = f"sample_data/annotated_{image_file}"
            cv2.imwrite(output_path, annotated_image)
            print(f"   💾 Annotated image saved: {output_path}")
        
        return results
        
    except Exception as e:
        print(f"❌ Real image detection test failed: {e}")
        return []

def test_real_video():
    """Test detection on real video"""
    print("\n🎬 Testing with Real Video...")
    
    video_file = "WhatsApp Video 2025-09-20 at 12.43.44.mp4"
    video_path = f"sample_data/{video_file}"
    
    try:
        from detection_engine.retail_detector import RetailDetectionEngine
        
        # Initialize detection engine
        engine = RetailDetectionEngine()
        
        # Open video
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            print(f"   ❌ Failed to open video: {video_file}")
            return
        
        # Get video properties
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        print(f"   📹 Video info: {width}x{height}, {fps} FPS, {frame_count} frames")
        
        # Process every 10th frame for demo
        frame_skip = 10
        frame_num = 0
        processed_frames = 0
        total_detections = 0
        
        # Setup video writer for output
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        output_path = f"sample_data/annotated_{video_file}"
        out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        print("   🔄 Processing video frames...")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_num += 1
            
            # Process every nth frame
            if frame_num % frame_skip == 0:
                start_time = time.time()
                detection_results = engine.detect(frame)
                processing_time = time.time() - start_time
                
                processed_frames += 1
                total_detections += len(detection_results['detections'])
                
                # Draw detections on frame
                for detection in detection_results['detections']:
                    bbox = detection['bbox']
                    x1, y1, x2, y2 = map(int, bbox)
                    
                    # Draw bounding box
                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                    
                    # Draw label
                    label = f"{detection['class_name']} {detection['confidence']:.2f}"
                    cv2.putText(frame, label, (x1, y1-10), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                
                print(f"      Frame {frame_num}: {len(detection_results['detections'])} objects in {processing_time:.3f}s")
            
            # Write frame to output video
            out.write(frame)
        
        cap.release()
        out.release()
        
        print(f"   ✅ Video processing complete!")
        print(f"   📊 Processed {processed_frames} frames")
        print(f"   🎯 Total detections: {total_detections}")
        print(f"   💾 Annotated video saved: {output_path}")
        
    except Exception as e:
        print(f"❌ Video processing failed: {e}")

def start_server_and_get_ngrok():
    """Start server and get ngrok URL"""
    print("\n🚀 Starting Server and Setting up Ngrok...")
    
    # Check if server is already running
    try:
        response = requests.get("http://localhost:5000/api/health", timeout=5)
        if response.status_code == 200:
            print("✅ Server is already running")
            server_running = True
        else:
            server_running = False
    except:
        server_running = False
    
    if not server_running:
        print("   Starting server in background...")
        import subprocess
        import threading
        
        def start_server():
            subprocess.run([sys.executable, "start_system.py"])
        
        server_thread = threading.Thread(target=start_server, daemon=True)
        server_thread.start()
        
        # Wait for server to start
        print("   Waiting for server to start...")
        for i in range(10):
            try:
                response = requests.get("http://localhost:5000/api/health", timeout=2)
                if response.status_code == 200:
                    print("✅ Server started successfully")
                    break
            except:
                time.sleep(1)
        else:
            print("⚠️  Server may not have started properly")
    
    # Check ngrok
    print("\n🌐 Checking Ngrok Status...")
    try:
        response = requests.get("http://localhost:4040/api/tunnels", timeout=5)
        if response.status_code == 200:
            data = response.json()
            tunnels = data.get('tunnels', [])
            
            for tunnel in tunnels:
                if tunnel.get('proto') == 'https':
                    public_url = tunnel.get('public_url')
                    print(f"✅ Ngrok tunnel active!")
                    print(f"📱 Mobile Access URL: {public_url}")
                    print(f"🔗 Open this URL on your mobile device for real-time detection!")
                    return public_url
            
            print("⚠️  No HTTPS tunnel found")
        else:
            print("❌ Ngrok not accessible")
    except:
        print("❌ Ngrok not running")
    
    print("\n📱 To get ngrok URL:")
    print("   1. Open a new terminal")
    print("   2. Run: ngrok http 5000")
    print("   3. Copy the HTTPS URL (e.g., https://abc123.ngrok.io)")
    
    return None

def main():
    """Main function to test real images and get ngrok link"""
    print("🛍️  RETAIL DETECTION SYSTEM - REAL IMAGE TESTING")
    print("=" * 60)
    
    # Test real images
    image_results = test_real_images()
    
    # Test real video
    test_real_video()
    
    # Start server and get ngrok
    ngrok_url = start_server_and_get_ngrok()
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 REAL IMAGE TEST RESULTS")
    
    total_detections = 0
    for result in image_results:
        detections = len(result['detections'])
        total_detections += detections
        print(f"   {result['image_file']}: {detections} objects detected ({result['processing_time']:.3f}s)")
    
    print(f"\n🎯 Total objects detected across all images: {total_detections}")
    
    if ngrok_url:
        print(f"\n🌐 MOBILE ACCESS READY!")
        print(f"📱 URL: {ngrok_url}")
        print("   Open this URL on your mobile device to start real-time detection!")
    else:
        print(f"\n🌐 To get mobile access:")
        print("   1. Start ngrok: ngrok http 5000")
        print("   2. Copy the HTTPS URL to your mobile device")
    
    print(f"\n📁 Files created:")
    print("   - sample_data/annotated_51542564_product_2.jpg")
    print("   - sample_data/annotated_51600775_product_1.jpg")
    print("   - sample_data/annotated_51641035_product_2.jpg")
    print("   - sample_data/annotated_WhatsApp Video 2025-09-20 at 12.43.44.mp4")

if __name__ == "__main__":
    main()

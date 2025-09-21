"""
Demo script for Retail Detection System
Creates sample images, tests detection, and provides results
"""

import sys
import os
import cv2
import numpy as np
import base64
import json
import time
from pathlib import Path
import threading
import requests

# Add project root to path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

def create_sample_retail_scenes():
    """Create sample retail scene images for testing"""
    print("🖼️  Creating Sample Retail Scenes...")
    
    os.makedirs("sample_data", exist_ok=True)
    
    # Scene 1: Product Display Area
    scene1 = np.zeros((480, 640, 3), dtype=np.uint8)
    scene1[:] = (240, 240, 240)  # Light gray background
    
    # Product displays
    cv2.rectangle(scene1, (50, 100), (150, 250), (0, 255, 0), -1)  # Green - Product display
    cv2.rectangle(scene1, (200, 80), (350, 200), (255, 0, 0), -1)  # Blue - Shelf display
    cv2.rectangle(scene1, (400, 120), (550, 280), (0, 0, 255), -1)  # Red - Floor display
    
    # Add labels
    cv2.putText(scene1, "PRODUCT", (60, 140), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
    cv2.putText(scene1, "DISPLAY", (60, 170), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
    
    cv2.putText(scene1, "SHELF", (220, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
    cv2.putText(scene1, "PRODUCTS", (220, 150), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
    
    cv2.putText(scene1, "FLOOR", (420, 160), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
    cv2.putText(scene1, "DISPLAY", (420, 190), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
    
    cv2.imwrite("sample_data/retail_scene_1.jpg", scene1)
    print("   ✅ Created: retail_scene_1.jpg")
    
    # Scene 2: Marketing Materials
    scene2 = np.zeros((480, 640, 3), dtype=np.uint8)
    scene2[:] = (250, 250, 250)  # White background
    
    # Marketing banners and signage
    cv2.rectangle(scene2, (100, 50), (300, 150), (255, 255, 0), -1)  # Yellow - Banner
    cv2.rectangle(scene2, (350, 80), (550, 180), (255, 0, 255), -1)  # Magenta - Signage
    cv2.rectangle(scene2, (50, 200), (200, 350), (0, 255, 255), -1)  # Cyan - Marketing material
    cv2.rectangle(scene2, (250, 220), (450, 420), (128, 0, 128), -1)  # Purple - Product packaging
    
    # Add text
    cv2.putText(scene2, "SALE", (150, 100), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 0), 3)
    cv2.putText(scene2, "50% OFF", (370, 130), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    cv2.putText(scene2, "NEW", (100, 280), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
    cv2.putText(scene2, "ARRIVALS", (280, 320), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
    cv2.imwrite("sample_data/retail_scene_2.jpg", scene2)
    print("   ✅ Created: retail_scene_2.jpg")
    
    # Scene 3: Store Fixtures
    scene3 = np.zeros((480, 640, 3), dtype=np.uint8)
    scene3[:] = (230, 230, 230)  # Light gray background
    
    # Store fixtures and displays
    cv2.rectangle(scene3, (80, 100), (180, 350), (139, 69, 19), -1)  # Brown - Display case
    cv2.rectangle(scene3, (220, 120), (320, 320), (160, 82, 45), -1)  # Saddle brown - Product rack
    cv2.rectangle(scene3, (360, 80), (560, 200), (105, 105, 105), -1)  # Gray - Retail fixture
    cv2.rectangle(scene3, (100, 380), (300, 450), (255, 165, 0), -1)  # Orange - Floor display
    
    # Add details
    cv2.putText(scene3, "DISPLAY", (100, 200), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
    cv2.putText(scene3, "CASE", (120, 230), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
    
    cv2.putText(scene3, "PRODUCT", (240, 200), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
    cv2.putText(scene3, "RACK", (260, 230), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
    
    cv2.imwrite("sample_data/retail_scene_3.jpg", scene3)
    print("   ✅ Created: retail_scene_3.jpg")
    
    print("✅ Sample retail scenes created successfully!")
    return ["retail_scene_1.jpg", "retail_scene_2.jpg", "retail_scene_3.jpg"]

def test_detection_on_images(image_files):
    """Test detection on sample images"""
    print("\n🔍 Testing Detection on Sample Images...")
    
    try:
        from detection_engine.retail_detector import RetailDetectionEngine
        
        # Initialize detection engine
        engine = RetailDetectionEngine()
        print("✅ Detection engine initialized")
        
        results = []
        
        for image_file in image_files:
            print(f"\n📸 Processing: {image_file}")
            
            # Load image
            image_path = f"sample_data/{image_file}"
            image = cv2.imread(image_path)
            
            if image is None:
                print(f"   ❌ Failed to load image: {image_file}")
                continue
            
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
                    print(f"      {i+1}. {detection['class_name']} (confidence: {detection['confidence']:.2f})")
            else:
                print("      No objects detected")
            
            # Create annotated image
            annotated_image = image.copy()
            for detection in detection_results['detections']:
                bbox = detection['bbox']
                x1, y1, x2, y2 = map(int, bbox)
                
                # Draw bounding box
                cv2.rectangle(annotated_image, (x1, y1), (x2, y2), (0, 255, 0), 2)
                
                # Draw label
                label = f"{detection['class_name']} {detection['confidence']:.2f}"
                cv2.putText(annotated_image, label, (x1, y1-10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            
            # Save annotated image
            output_path = f"sample_data/annotated_{image_file}"
            cv2.imwrite(output_path, annotated_image)
            print(f"   💾 Annotated image saved: {output_path}")
        
        return results
        
    except Exception as e:
        print(f"❌ Detection test failed: {e}")
        return []

def test_server_endpoints():
    """Test server endpoints"""
    print("\n🌐 Testing Server Endpoints...")
    
    base_url = "http://localhost:5000"
    
    # Test health endpoint
    try:
        response = requests.get(f"{base_url}/api/health", timeout=5)
        if response.status_code == 200:
            health_data = response.json()
            print("✅ Health endpoint working")
            print(f"   Status: {health_data.get('status', 'unknown')}")
            print(f"   Uptime: {health_data.get('uptime', 0):.1f}s")
            print(f"   Models: {health_data.get('available_models', [])}")
            return True
        else:
            print(f"❌ Health endpoint returned status {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Server not running: {e}")
        return False

def test_detection_api(image_file):
    """Test detection API endpoint"""
    print(f"\n🔗 Testing Detection API with {image_file}...")
    
    try:
        # Load and encode image
        image_path = f"sample_data/{image_file}"
        image = cv2.imread(image_path)
        
        if image is None:
            print(f"❌ Failed to load image: {image_file}")
            return None
        
        # Encode image
        _, buffer = cv2.imencode('.jpg', image)
        image_base64 = base64.b64encode(buffer.tobytes()).decode('utf-8')
        
        # Send request
        payload = {
            'image': f"data:image/jpeg;base64,{image_base64}",
            'use_tracking': True
        }
        
        response = requests.post(
            "http://localhost:5000/api/mece-retail/detect",
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Detection API working")
            print(f"   Processing time: {result.get('processing_time', 0):.3f}s")
            print(f"   Detections: {len(result.get('detections', []))}")
            print(f"   Model: {result.get('model_type', 'unknown')}")
            return result
        else:
            print(f"❌ Detection API returned status {response.status_code}")
            return None
            
    except Exception as e:
        print(f"❌ Detection API test failed: {e}")
        return None

def generate_ngrok_url():
    """Generate ngrok URL for mobile access"""
    print("\n🌐 Ngrok Setup for Mobile Access...")
    
    try:
        # Check if ngrok is available
        import subprocess
        result = subprocess.run(['ngrok', 'version'], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Ngrok is available")
            print("\n📱 To set up mobile access:")
            print("   1. In a new terminal, run: ngrok http 5000")
            print("   2. Copy the HTTPS URL (e.g., https://abc123.ngrok.io)")
            print("   3. Open this URL on your mobile device")
            print("   4. Allow camera permissions and start detection")
            
            # Try to get ngrok status
            try:
                ngrok_response = requests.get("http://localhost:4040/api/tunnels", timeout=5)
                if ngrok_response.status_code == 200:
                    tunnels = ngrok_response.json().get('tunnels', [])
                    for tunnel in tunnels:
                        if tunnel.get('proto') == 'https':
                            public_url = tunnel.get('public_url')
                            print(f"\n🔗 Public HTTPS URL: {public_url}")
                            print(f"📱 Mobile Interface: {public_url}")
                            return public_url
            except:
                print("   (Ngrok tunnel not active yet)")
                
        else:
            print("❌ Ngrok not found")
            print("\n📱 Alternative mobile access:")
            print("   1. Ensure your mobile device is on the same WiFi network")
            print("   2. Find your computer's IP address")
            print("   3. Open: http://YOUR_IP:5000 on your mobile device")
            
    except Exception as e:
        print(f"❌ Ngrok setup failed: {e}")
        print("\n📱 Manual mobile access:")
        print("   1. Find your computer's IP address")
        print("   2. Open: http://YOUR_IP:5000 on your mobile device")

def create_video_demo():
    """Create a simple video demo"""
    print("\n🎬 Creating Video Demo...")
    
    try:
        # Create a simple video with moving objects
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter('sample_data/retail_demo.mp4', fourcc, 10.0, (640, 480))
        
        # Create frames with moving retail objects
        for frame_num in range(50):
            frame = np.zeros((480, 640, 3), dtype=np.uint8)
            frame[:] = (240, 240, 240)
            
            # Moving product display
            x = 50 + int(30 * np.sin(frame_num * 0.2))
            cv2.rectangle(frame, (x, 100), (x + 100, 200), (0, 255, 0), -1)
            cv2.putText(frame, "PRODUCT", (x + 10, 140), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
            
            # Moving signage
            y = 150 + int(20 * np.cos(frame_num * 0.3))
            cv2.rectangle(frame, (300, y), (500, y + 80), (255, 0, 0), -1)
            cv2.putText(frame, "SALE", (350, y + 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            out.write(frame)
        
        out.release()
        print("✅ Video demo created: sample_data/retail_demo.mp4")
        
    except Exception as e:
        print(f"❌ Video demo creation failed: {e}")

def main():
    """Main demo function"""
    print("🛍️  RETAIL DETECTION SYSTEM DEMO")
    print("=" * 50)
    
    # Create sample images
    image_files = create_sample_retail_scenes()
    
    # Create video demo
    create_video_demo()
    
    # Test detection engine directly
    detection_results = test_detection_on_images(image_files)
    
    # Test server (if running)
    server_running = test_server_endpoints()
    
    if server_running:
        # Test detection API
        for image_file in image_files:
            api_result = test_detection_api(image_file)
    
    # Generate ngrok URL
    ngrok_url = generate_ngrok_url()
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 DEMO SUMMARY")
    print(f"   Sample images created: {len(image_files)}")
    print(f"   Detection tests completed: {len(detection_results)}")
    print(f"   Server status: {'Running' if server_running else 'Not running'}")
    
    if ngrok_url:
        print(f"   Mobile URL: {ngrok_url}")
    
    print("\n🎯 Next Steps:")
    print("   1. Start server: python start_system.py")
    print("   2. Set up ngrok: ngrok http 5000")
    print("   3. Open mobile interface on your device")
    print("   4. Allow camera permissions and start detection")
    
    print("\n📁 Files created:")
    print("   - sample_data/retail_scene_1.jpg")
    print("   - sample_data/retail_scene_2.jpg") 
    print("   - sample_data/retail_scene_3.jpg")
    print("   - sample_data/retail_demo.mp4")
    print("   - sample_data/annotated_*.jpg (detection results)")

if __name__ == "__main__":
    main()

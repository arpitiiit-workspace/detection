"""
Test the API with a real image to demonstrate complete functionality
"""

import requests
import cv2
import base64
import json

def test_api_with_real_image():
    """Test the API with one of the real images"""
    print("🔗 Testing API with Real Image...")
    
    # Load one of the real images
    image_path = "sample_data/51542564_product_2.jpg"
    image = cv2.imread(image_path)
    
    if image is None:
        print("❌ Failed to load image")
        return
    
    # Encode image
    _, buffer = cv2.imencode('.jpg', image)
    image_base64 = base64.b64encode(buffer.tobytes()).decode('utf-8')
    
    # Test API endpoint
    payload = {
        'image': f"data:image/jpeg;base64,{image_base64}",
        'use_tracking': True
    }
    
    try:
        response = requests.post(
            "http://localhost:5000/api/mece-retail/detect",
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ API Test Successful!")
            print(f"   Processing time: {result.get('processing_time', 0):.3f}s")
            print(f"   Server processing time: {result.get('server_metadata', {}).get('processing_time', 0):.3f}s")
            print(f"   Model used: {result.get('model_type', 'unknown')}")
            print(f"   Detections: {len(result.get('detections', []))}")
            
            for i, detection in enumerate(result.get('detections', [])):
                print(f"      {i+1}. {detection['class_name']} (confidence: {detection['confidence']:.2f})")
            
            return True
        else:
            print(f"❌ API returned status {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ API test failed: {e}")
        return False

if __name__ == "__main__":
    test_api_with_real_image()

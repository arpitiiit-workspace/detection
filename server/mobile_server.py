"""
Flask Mobile Server for Retail Detection System
Provides RESTful API endpoints for real-time retail object detection
"""

import os
import sys
import base64
import json
import time
import logging
from typing import Dict, Any, Optional
from datetime import datetime
import io
import traceback

from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import cv2
import numpy as np
from PIL import Image

# Add detection engine to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from detection_engine.retail_detector import RetailDetectionEngine
from detection_engine.object_tracker import AdvancedObjectTracker

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/server.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class RetailDetectionServer:
    """Main Flask server for retail detection API"""
    
    def __init__(self, config_file: str = "detection_config.json"):
        self.app = Flask(__name__)
        CORS(self.app)  # Enable CORS for mobile access
        
        # Initialize detection engine
        self.detection_engine = None
        self.init_detection_engine(config_file)
        
        # Performance tracking
        self.request_count = 0
        self.total_processing_time = 0.0
        self.start_time = time.time()
        
        # Rate limiting
        self.last_request_time = 0
        self.min_request_interval = 0.1  # Minimum 100ms between requests
        
        # Setup routes
        self.setup_routes()
        
        logger.info("Retail Detection Server initialized")
    
    def init_detection_engine(self, config_file: str) -> None:
        """Initialize the detection engine"""
        try:
            config_path = os.path.join(os.path.dirname(__file__), '..', config_file)
            self.detection_engine = RetailDetectionEngine(config_path)
            logger.info("Detection engine initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize detection engine: {e}")
            self.detection_engine = None
    
    def setup_routes(self) -> None:
        """Setup Flask routes"""
        
        @self.app.route('/')
        def index():
            """Serve main interface"""
            return render_template('mobile_interface.html')
        
        @self.app.route('/api/health', methods=['GET'])
        def health_check():
            """Health check endpoint"""
            uptime = time.time() - self.start_time
            avg_processing_time = (self.total_processing_time / max(self.request_count, 1))
            
            health_info = {
                "status": "healthy",
                "timestamp": datetime.now().isoformat(),
                "uptime": uptime,
                "detection_engine_status": "active" if self.detection_engine else "inactive",
                "available_models": self.detection_engine.get_available_detectors() if self.detection_engine else [],
                "request_count": self.request_count,
                "average_processing_time": avg_processing_time
            }
            
            return jsonify(health_info)
        
        @self.app.route('/api/mece-retail/detect', methods=['POST'])
        def detect_retail_objects():
            """Main detection endpoint"""
            start_time = time.time()
            
            try:
                # Rate limiting
                current_time = time.time()
                if current_time - self.last_request_time < self.min_request_interval:
                    time.sleep(self.min_request_interval - (current_time - self.last_request_time))
                self.last_request_time = time.time()
                
                # Check if detection engine is available
                if not self.detection_engine:
                    return jsonify({
                        "error": "Detection engine not available",
                        "status": "error"
                    }), 500
                
                # Get request data
                data = request.get_json()
                if not data:
                    return jsonify({
                        "error": "No JSON data provided",
                        "status": "error"
                    }), 400
                
                # Extract image data
                image_data = data.get('image')
                if not image_data:
                    return jsonify({
                        "error": "No image data provided",
                        "status": "error"
                    }), 400
                
                # Decode base64 image
                image = self.decode_base64_image(image_data)
                if image is None:
                    return jsonify({
                        "error": "Invalid image data",
                        "status": "error"
                    }), 400
                
                # Get detection parameters
                use_tracking = data.get('use_tracking', True)
                model_type = data.get('model_type', None)
                
                # Switch model if requested
                if model_type and model_type != self.detection_engine.active_detector.config.model_type:
                    success = self.detection_engine.switch_detector(model_type)
                    if not success:
                        logger.warning(f"Failed to switch to model {model_type}")
                
                # Perform detection
                detection_start = time.time()
                results = self.detection_engine.detect(image, use_tracking=use_tracking)
                detection_time = time.time() - detection_start
                
                # Update performance metrics
                self.request_count += 1
                self.total_processing_time += detection_time
                
                # Add server metadata
                results['server_metadata'] = {
                    'request_id': self.request_count,
                    'detection_time': detection_time,
                    'total_processing_time': time.time() - start_time,
                    'timestamp': datetime.now().isoformat(),
                    'model_used': self.detection_engine.active_detector.config.model_type
                }
                
                logger.info(f"Detection completed in {detection_time:.3f}s, found {len(results['detections'])} objects")
                
                return jsonify(results)
                
            except Exception as e:
                error_msg = f"Detection failed: {str(e)}"
                logger.error(error_msg)
                logger.error(traceback.format_exc())
                
                return jsonify({
                    "error": error_msg,
                    "status": "error",
                    "timestamp": datetime.now().isoformat()
                }), 500
        
        @self.app.route('/api/mece-retail/models', methods=['GET'])
        def get_available_models():
            """Get list of available detection models"""
            if not self.detection_engine:
                return jsonify({
                    "error": "Detection engine not available",
                    "models": []
                }), 500
            
            models = self.detection_engine.get_available_detectors()
            active_model = self.detection_engine.active_detector.config.model_type if self.detection_engine.active_detector else None
            
            return jsonify({
                "models": models,
                "active_model": active_model,
                "timestamp": datetime.now().isoformat()
            })
        
        @self.app.route('/api/mece-retail/switch-model', methods=['POST'])
        def switch_model():
            """Switch to a different detection model"""
            try:
                data = request.get_json()
                model_type = data.get('model_type')
                
                if not model_type:
                    return jsonify({
                        "error": "No model_type provided",
                        "status": "error"
                    }), 400
                
                if not self.detection_engine:
                    return jsonify({
                        "error": "Detection engine not available",
                        "status": "error"
                    }), 500
                
                success = self.detection_engine.switch_detector(model_type)
                
                if success:
                    return jsonify({
                        "message": f"Switched to {model_type} model",
                        "active_model": model_type,
                        "status": "success"
                    })
                else:
                    return jsonify({
                        "error": f"Failed to switch to {model_type} model",
                        "status": "error"
                    }), 400
                    
            except Exception as e:
                logger.error(f"Model switch failed: {e}")
                return jsonify({
                    "error": f"Model switch failed: {str(e)}",
                    "status": "error"
                }), 500
        
        @self.app.route('/api/mece-retail/stats', methods=['GET'])
        def get_server_stats():
            """Get server performance statistics"""
            uptime = time.time() - self.start_time
            avg_processing_time = (self.total_processing_time / max(self.request_count, 1))
            
            stats = {
                "uptime": uptime,
                "request_count": self.request_count,
                "total_processing_time": self.total_processing_time,
                "average_processing_time": avg_processing_time,
                "requests_per_minute": (self.request_count / max(uptime / 60, 0.1)),
                "detection_engine_status": "active" if self.detection_engine else "inactive",
                "timestamp": datetime.now().isoformat()
            }
            
            return jsonify(stats)
    
    def decode_base64_image(self, image_data: str) -> Optional[np.ndarray]:
        """Decode base64 image data to OpenCV format"""
        try:
            # Remove data URL prefix if present
            if ',' in image_data:
                image_data = image_data.split(',')[1]
            
            # Decode base64
            image_bytes = base64.b64decode(image_data)
            
            # Convert to PIL Image
            pil_image = Image.open(io.BytesIO(image_bytes))
            
            # Convert to RGB if necessary
            if pil_image.mode != 'RGB':
                pil_image = pil_image.convert('RGB')
            
            # Convert to numpy array
            image_array = np.array(pil_image)
            
            # Convert RGB to BGR for OpenCV
            image_cv = cv2.cvtColor(image_array, cv2.COLOR_RGB2BGR)
            
            return image_cv
            
        except Exception as e:
            logger.error(f"Failed to decode image: {e}")
            return None
    
    def run(self, host: str = '0.0.0.0', port: int = 5000, debug: bool = False):
        """Run the Flask server"""
        logger.info(f"Starting server on {host}:{port}")
        self.app.run(host=host, port=port, debug=debug, threaded=True)

def create_app(config_file: str = "detection_config.json") -> Flask:
    """Create Flask app instance for external use"""
    server = RetailDetectionServer(config_file)
    return server.app

# Example usage and testing
if __name__ == "__main__":
    # Create logs directory if it doesn't exist
    os.makedirs('logs', exist_ok=True)
    
    # Create server instance
    server = RetailDetectionServer()
    
    # Run server
    server.run(host='0.0.0.0', port=5000, debug=False)

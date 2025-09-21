"""
Retail Detection Engine
Supports multiple on-premise detection models for retail object detection
"""

import cv2
import numpy as np
import torch
import logging
from typing import List, Dict, Tuple, Optional, Any
from dataclasses import dataclass
from abc import ABC, abstractmethod
import time
import json
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class DetectionConfig:
    """Configuration for detection models"""
    model_type: str
    model_path: str
    confidence_threshold: float = 0.5
    nms_threshold: float = 0.4
    device: str = "cpu"

@dataclass
class Detection:
    """Detection result"""
    bbox: List[float]  # [x1, y1, x2, y2]
    confidence: float
    class_id: int
    class_name: str
    track_id: Optional[int] = None
    age: int = 0

class BaseDetector(ABC):
    """Base class for all detectors"""
    
    def __init__(self, config: DetectionConfig):
        self.config = config
        self.device = torch.device(config.device if torch.cuda.is_available() else "cpu")
        self.model = None
        self.is_loaded = False
    
    @abstractmethod
    def load_model(self) -> None:
        """Load the detection model"""
        pass
    
    @abstractmethod
    def detect(self, image: np.ndarray) -> List[Detection]:
        """Perform detection on image"""
        pass

class YOLODetector(BaseDetector):
    """YOLOv8 detector implementation"""
    
    def load_model(self) -> None:
        """Load YOLOv8 model"""
        try:
            import ultralytics
            from ultralytics import YOLO
            
            self.model = YOLO(self.config.model_path)
            logger.info(f"Loaded YOLOv8 model: {self.config.model_path}")
            
        except ImportError:
            logger.error("Ultralytics not installed. Please install: pip install ultralytics")
            raise
        except Exception as e:
            logger.error(f"Failed to load YOLOv8 model: {e}")
            raise
    
    def detect(self, image: np.ndarray) -> List[Detection]:
        """Perform YOLOv8 detection"""
        start_time = time.time()
        
        try:
            # Run detection
            results = self.model(image, conf=self.config.confidence_threshold, 
                               iou=self.config.nms_threshold, verbose=False)
            
            detections = []
            retail_categories = [
                "product display", "retail marketing material", 
                "shelf product display", "floor product display"
            ]
            
            for result in results:
                if result.boxes is not None:
                    boxes = result.boxes.xyxy.cpu().numpy()
                    confidences = result.boxes.conf.cpu().numpy()
                    class_ids = result.boxes.cls.cpu().numpy().astype(int)
                    
                    for box, conf, cls in zip(boxes, confidences, class_ids):
                        # Map class to retail category
                        class_name = self._get_retail_class_name(cls)
                        
                        detection = Detection(
                            bbox=box.tolist(),
                            confidence=float(conf),
                            class_id=cls,
                            class_name=class_name
                        )
                        detections.append(detection)
            
            return detections
            
        except Exception as e:
            logger.error(f"YOLOv8 detection failed: {e}")
            return []
    
    def _get_retail_class_name(self, class_id: int) -> str:
        """Map class ID to retail category name"""
        retail_categories = [
            "product display", "retail marketing material", 
            "shelf product display", "floor product display"
        ]
        if class_id < len(retail_categories):
            return retail_categories[class_id]
        return "unknown"

class GroundingDINODetector(BaseDetector):
    """Grounding DINO detector implementation"""
    
    def load_model(self) -> None:
        """Load Grounding DINO model"""
        try:
            from transformers import AutoProcessor, AutoModelForZeroShotObjectDetection
            
            self.processor = AutoProcessor.from_pretrained(self.config.model_path)
            self.model = AutoModelForZeroShotObjectDetection.from_pretrained(
                self.config.model_path
            ).to(self.device)
            
            logger.info(f"Loaded Grounding DINO model: {self.config.model_path}")
            
        except Exception as e:
            logger.error(f"Failed to load Grounding DINO model: {e}")
            raise
    
    def detect(self, image: np.ndarray) -> List[Detection]:
        """Perform Grounding DINO detection"""
        start_time = time.time()
        
        try:
            # Convert BGR to RGB
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Define retail object queries
            retail_queries = [
                "product display", "retail marketing material", 
                "shelf product display", "floor product display",
                "bottle", "can", "box", "package", "product"
            ]
            
            # Process image and text
            inputs = self.processor(text=retail_queries, images=rgb_image, return_tensors="pt").to(self.device)
            
            # Run inference
            with torch.no_grad():
                outputs = self.model(**inputs)
            
            # Process results
            results = self.processor.post_process_grounded_object_detection(
                outputs, 
                inputs.input_ids, 
                box_threshold=self.config.confidence_threshold,
                text_threshold=0.25,
                target_sizes=[(image.shape[0], image.shape[1])]
            )[0]
            
            detections = []
            for box, score, label in zip(results["boxes"], results["scores"], results["labels"]):
                if score >= self.config.confidence_threshold:
                    detection = Detection(
                        bbox=box.tolist(),
                        confidence=float(score),
                        class_id=0,
                        class_name=label
                    )
                    detections.append(detection)
            
            return detections
            
        except Exception as e:
            logger.error(f"Grounding DINO detection failed: {e}")
            return []

class ComputerVisionDetector(BaseDetector):
    """Computer vision fallback detector"""
    
    def load_model(self) -> None:
        """Load computer vision models"""
        try:
            # Load OpenCV DNN models if available
            logger.info("Loaded computer vision fallback models")
        except Exception as e:
            logger.error(f"Failed to load CV models: {e}")
            raise
    
    def detect(self, image: np.ndarray) -> List[Detection]:
        """Perform computer vision detection"""
        # This is a placeholder for template matching implementation
        # In practice, you'd load templates and perform matching
        return []

class RetailDetectionEngine:
    """Main retail detection engine with multiple model support"""
    
    def __init__(self, config_file: str = "detection_config.json"):
        self.detectors: List[BaseDetector] = []
        self.active_detector: Optional[BaseDetector] = None
        from .advanced_tracker import AdvancedObjectTracker
        self.tracker = AdvancedObjectTracker(
            track_thresh=0.3,  # Lower threshold to capture more objects
            high_thresh=0.5,   # Lower high threshold
            match_thresh=0.6,  # Lower match threshold
            track_buffer=100   # Increased buffer for better persistence
        )
        self.config_file = config_file
        
        # Load configuration
        self.configs = self._load_configs()
        
        # Initialize detectors
        self._initialize_detectors()
    
    def _load_configs(self) -> List[DetectionConfig]:
        """Load detection configurations"""
        default_configs = [
            DetectionConfig(
                model_type="yolo",
                model_path="yolov8n.pt",
                confidence_threshold=0.5,
                nms_threshold=0.4
            ),
            DetectionConfig(
                model_type="grounding_dino",
                model_path="IDEA-Research/grounding-dino-base",
                confidence_threshold=0.5
            ),
            DetectionConfig(
                model_type="cv_fallback",
                model_path="",
                confidence_threshold=0.5
            )
        ]
        
        try:
            if Path(self.config_file).exists():
                with open(self.config_file, 'r') as f:
                    config_data = json.load(f)
                return [DetectionConfig(**config) for config in config_data]
        except Exception as e:
            logger.warning(f"Failed to load config file: {e}")
        
        return default_configs
    
    def _initialize_detectors(self) -> None:
        """Initialize all available detectors"""
        for config in self.configs:
            try:
                detector = self._create_detector(config)
                detector.load_model()
                self.detectors.append(detector)
                logger.info(f"Initialized {config.model_type} detector")
                
                # Set first successful detector as active
                if self.active_detector is None:
                    self.active_detector = detector
                    
            except Exception as e:
                logger.error(f"Failed to initialize {config.model_type} detector: {e}")
    
    def _create_detector(self, config: DetectionConfig) -> BaseDetector:
        """Create detector instance based on config"""
        if config.model_type == "yolo":
            return YOLODetector(config)
        elif config.model_type == "grounding_dino":
            return GroundingDINODetector(config)
        elif config.model_type == "cv_fallback":
            return ComputerVisionDetector(config)
        else:
            raise ValueError(f"Unknown detector type: {config.model_type}")
    
    def detect(self, image: np.ndarray, use_tracking: bool = True) -> Dict[str, Any]:
        """Perform detection with tracking"""
        if self.active_detector is None:
            logger.error("No active detector available")
            return {"detections": [], "tracking": {}, "processing_time": 0}
        
        start_time = time.time()
        
        # Perform detection
        detections = self.active_detector.detect(image)
        
        # Convert detections to dict format for tracking
        detection_dicts = []
        for detection in detections:
            detection_dicts.append({
                "bbox": detection.bbox,
                "confidence": detection.confidence,
                "class_id": detection.class_id,
                "class_name": detection.class_name
            })
        
        # Apply tracking if enabled
        if use_tracking and detection_dicts:
            tracked_detections = self.tracker.update(detection_dicts)
        else:
            tracked_detections = detection_dicts
        
        processing_time = time.time() - start_time
        
        # Format results
        result = {
            "detections": tracked_detections,
            "tracking": self.tracker.get_tracking_info(),
            "processing_time": processing_time,
            "model_type": self.active_detector.config.model_type
        }
        
        return result
    
    def switch_detector(self, detector_type: str) -> bool:
        """Switch to a different detector"""
        for detector in self.detectors:
            if detector.config.model_type == detector_type:
                self.active_detector = detector
                logger.info(f"Switched to {detector_type} detector")
                return True
        return False
    
    def get_available_detectors(self) -> List[str]:
        """Get list of available detector types"""
        return [detector.config.model_type for detector in self.detectors]

# Example usage and testing
if __name__ == "__main__":
    # Create detection engine
    engine = RetailDetectionEngine()
    
    # Test with sample image
    test_image = np.zeros((480, 640, 3), dtype=np.uint8)
    cv2.rectangle(test_image, (100, 100), (200, 200), (0, 255, 0), 2)
    
    # Perform detection
    results = engine.detect(test_image)
    print(f"Detection results: {json.dumps(results, indent=2)}")

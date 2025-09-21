"""
Advanced Object Tracking System
Implements centroid-based tracking with Kalman filtering for smooth object tracking
"""

import numpy as np
import cv2
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)

@dataclass
class TrackedObject:
    """Tracked object data structure"""
    id: int
    bbox: List[float]
    centroid: Tuple[float, float]
    velocity: Tuple[float, float]
    age: int
    confidence_history: List[float]
    class_name: str
    color: Tuple[int, int, int]
    kalman_filter: Optional[cv2.KalmanFilter] = None

class KalmanTracker:
    """Kalman filter for object tracking"""
    
    def __init__(self):
        self.kf = cv2.KalmanFilter(4, 2)  # 4 state variables, 2 measurements
        
        # State transition matrix (constant velocity model)
        self.kf.transitionMatrix = np.array([
            [1, 0, 1, 0],
            [0, 1, 0, 1],
            [0, 0, 1, 0],
            [0, 0, 0, 1]
        ], dtype=np.float32)
        
        # Measurement matrix
        self.kf.measurementMatrix = np.array([
            [1, 0, 0, 0],
            [0, 1, 0, 0]
        ], dtype=np.float32)
        
        # Process noise covariance
        self.kf.processNoiseCov = np.eye(4, dtype=np.float32) * 0.1
        
        # Measurement noise covariance
        self.kf.measurementNoiseCov = np.eye(2, dtype=np.float32) * 0.5
        
        # Error covariance
        self.kf.errorCovPost = np.eye(4, dtype=np.float32)
        
        self.initialized = False
    
    def initialize(self, centroid: Tuple[float, float]) -> None:
        """Initialize Kalman filter with initial centroid"""
        self.kf.statePre = np.array([centroid[0], centroid[1], 0, 0], dtype=np.float32)
        self.kf.statePost = np.array([centroid[0], centroid[1], 0, 0], dtype=np.float32)
        self.initialized = True
    
    def update(self, centroid: Tuple[float, float]) -> Tuple[float, float]:
        """Update Kalman filter with new measurement"""
        if not self.initialized:
            self.initialize(centroid)
            return centroid
        
        # Predict
        prediction = self.kf.predict()
        
        # Update with measurement
        measurement = np.array([centroid[0], centroid[1]], dtype=np.float32)
        self.kf.correct(measurement)
        
        # Return predicted centroid
        return (float(prediction[0]), float(prediction[1]))
    
    def predict(self) -> Tuple[float, float]:
        """Predict next position"""
        if not self.initialized:
            return (0, 0)
        
        prediction = self.kf.predict()
        return (float(prediction[0]), float(prediction[1]))

class AdvancedObjectTracker:
    """Advanced object tracker with Kalman filtering and trajectory prediction"""
    
    def __init__(self, max_disappeared: int = 50, max_distance: float = 150.0, 
                 confidence_decay: float = 0.98):
        self.next_object_id = 0
        self.objects: Dict[int, TrackedObject] = {}
        self.disappeared: Dict[int, int] = {}
        self.max_disappeared = max_disappeared  # Increased from 30 to 50
        self.max_distance = max_distance  # Increased from 100 to 150
        self.confidence_decay = confidence_decay  # Increased from 0.95 to 0.98
        self.colors = self._generate_colors()
        self.trajectory_history: Dict[int, List[Tuple[float, float]]] = {}
        self.last_detection_time = {}  # Track when objects were last seen
        
    def _generate_colors(self) -> List[Tuple[int, int, int]]:
        """Generate distinct colors for tracking visualization"""
        colors = []
        
        # Predefined color palette with good contrast
        color_palette = [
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
            (128, 255, 0),  # Lime
            (0, 128, 255),  # Light Blue
            (255, 0, 128),  # Rose
            (128, 128, 0),  # Olive
            (0, 128, 128),  # Teal
        ]
        
        # Repeat palette to get 100 colors
        for i in range(100):
            color = color_palette[i % len(color_palette)]
            colors.append(color)
        
        return colors
    
    def update(self, detections: List[Dict]) -> List[Dict]:
        """Update tracking with new detections"""
        if len(detections) == 0:
            self._handle_disappeared_objects()
            return []
        
        # Calculate centroids for new detections
        input_centroids = []
        for detection in detections:
            # Handle both dict and Detection object formats
            bbox = detection.get('bbox') if isinstance(detection, dict) else detection.bbox
            centroid = self._calculate_centroid(bbox)
            input_centroids.append(centroid)
        
        # If no existing objects, register all detections
        if len(self.objects) == 0:
            for detection, centroid in zip(detections, input_centroids):
                self._register_object(detection, centroid)
        else:
            # Match existing objects with new detections
            self._match_objects(detections, input_centroids)
        
        # Update tracking info for detections
        for detection in detections:
            if 'track_id' in detection and detection['track_id'] is not None:
                obj_id = detection['track_id']
                if obj_id in self.objects:
                    obj = self.objects[obj_id]
                    detection['track_id'] = obj_id
                    detection['age'] = obj.age
                    detection['color'] = obj.color
                    detection['predicted_centroid'] = obj.kalman_filter.predict() if obj.kalman_filter else None
        
        return detections
    
    def _handle_disappeared_objects(self) -> None:
        """Handle objects that have disappeared"""
        disappeared_ids = list(self.disappeared.keys())
        
        for obj_id in disappeared_ids:
            self.disappeared[obj_id] += 1
            
            # More lenient tracking - keep objects longer
            if self.disappeared[obj_id] > self.max_disappeared:
                # Only deregister if confidence is very low
                if obj_id in self.objects:
                    obj = self.objects[obj_id]
                    if obj.confidence_history:
                        current_confidence = obj.confidence_history[-1]
                        if current_confidence < 0.3:  # Only remove if confidence is very low
                            self._deregister_object(obj_id)
                        else:
                            # Keep the object but mark it as uncertain
                            self.disappeared[obj_id] = self.max_disappeared - 5  # Reset counter
            else:
                # Update confidence with decay
                if obj_id in self.objects:
                    obj = self.objects[obj_id]
                    if obj.confidence_history:
                        # Slower confidence decay to keep objects longer
                        obj.confidence_history[-1] *= self.confidence_decay
    
    def _match_objects(self, detections: List[Dict], input_centroids: List[Tuple[float, float]]) -> None:
        """Match existing objects with new detections using Hungarian algorithm"""
        if len(self.objects) == 0:
            return
        
        # Calculate distance matrix
        object_centroids = []
        object_ids = []
        
        for obj_id, obj in self.objects.items():
            if obj.kalman_filter:
                predicted_centroid = obj.kalman_filter.predict()
            else:
                predicted_centroid = obj.centroid
            
            object_centroids.append(predicted_centroid)
            object_ids.append(obj_id)
        
        # Calculate distance matrix
        D = self._calculate_distance_matrix(object_centroids, input_centroids)
        
        # Apply Hungarian algorithm for optimal assignment
        if len(object_centroids) <= len(input_centroids):
            # More detections than objects
            rows = D.min(axis=1).argsort()
            cols = D.argmin(axis=1)[rows]
        else:
            # More objects than detections
            cols = D.min(axis=0).argsort()
            rows = D.argmin(axis=0)[cols]
        
        used_row_indices = set()
        used_col_indices = set()
        
        # Assign objects to detections
        for (row, col) in zip(rows, cols):
            if row in used_row_indices or col in used_col_indices:
                continue
            
            obj_id = object_ids[row]
            
            # More lenient distance matching
            max_allowed_distance = self.max_distance
            if obj_id in self.objects:
                obj = self.objects[obj_id]
                # Increase max distance for older, more established objects
                if obj.age > 5:
                    max_allowed_distance = self.max_distance * 1.5
                elif obj.age > 10:
                    max_allowed_distance = self.max_distance * 2.0
            
            if D[row, col] > max_allowed_distance:
                continue
            
            detection = detections[col]
            centroid = input_centroids[col]
            
            # Update object
            self._update_object(obj_id, detection, centroid)
            
            used_row_indices.add(row)
            used_col_indices.add(col)
        
        # Handle unmatched objects and detections
        unused_rows = set(range(0, D.shape[0])).difference(used_row_indices)
        unused_cols = set(range(0, D.shape[1])).difference(used_col_indices)
        
        # Mark unmatched objects as disappeared
        for row in unused_rows:
            obj_id = object_ids[row]
            self.disappeared[obj_id] += 1
        
        # Register unmatched detections as new objects
        for col in unused_cols:
            self._register_object(detections[col], input_centroids[col])
    
    def _register_object(self, detection: Dict, centroid: Tuple[float, float]) -> None:
        """Register a new object for tracking"""
        # Initialize Kalman filter
        kalman_filter = KalmanTracker()
        kalman_filter.initialize(centroid)
        
        # Create tracked object
        bbox = detection.get('bbox') if isinstance(detection, dict) else detection.bbox
        confidence = detection.get('confidence') if isinstance(detection, dict) else detection.confidence
        class_name = detection.get('class_name') if isinstance(detection, dict) else detection.class_name
        
        obj = TrackedObject(
            id=self.next_object_id,
            bbox=bbox,
            centroid=centroid,
            velocity=(0, 0),
            age=1,
            confidence_history=[confidence],
            class_name=class_name,
            color=self.colors[self.next_object_id % len(self.colors)],
            kalman_filter=kalman_filter
        )
        
        self.objects[self.next_object_id] = obj
        self.disappeared[self.next_object_id] = 0
        self.trajectory_history[self.next_object_id] = [centroid]
        
        # Update detection with tracking info
        if isinstance(detection, dict):
            detection['track_id'] = self.next_object_id
            detection['age'] = 1
            detection['color'] = obj.color
        
        self.next_object_id += 1
    
    def _update_object(self, obj_id: int, detection: Dict, centroid: Tuple[float, float]) -> None:
        """Update existing tracked object"""
        obj = self.objects[obj_id]
        
        # Update Kalman filter
        predicted_centroid = obj.kalman_filter.update(centroid)
        
        # Update object properties
        obj.centroid = predicted_centroid
        bbox = detection.get('bbox') if isinstance(detection, dict) else detection.bbox
        confidence = detection.get('confidence') if isinstance(detection, dict) else detection.confidence
        obj.bbox = bbox
        obj.age += 1
        obj.confidence_history.append(confidence)
        
        # Keep only recent confidence history
        if len(obj.confidence_history) > 10:
            obj.confidence_history = obj.confidence_history[-10:]
        
        # Update trajectory
        self.trajectory_history[obj_id].append(predicted_centroid)
        if len(self.trajectory_history[obj_id]) > 50:  # Keep last 50 points
            self.trajectory_history[obj_id] = self.trajectory_history[obj_id][-50:]
        
        # Reset disappeared counter
        self.disappeared[obj_id] = 0
    
    def _deregister_object(self, obj_id: int) -> None:
        """Deregister an object from tracking"""
        if obj_id in self.objects:
            del self.objects[obj_id]
        if obj_id in self.disappeared:
            del self.disappeared[obj_id]
        if obj_id in self.trajectory_history:
            del self.trajectory_history[obj_id]
    
    def _calculate_centroid(self, bbox: List[float]) -> Tuple[float, float]:
        """Calculate centroid from bounding box"""
        x1, y1, x2, y2 = bbox
        return ((x1 + x2) / 2.0, (y1 + y2) / 2.0)
    
    def _calculate_distance_matrix(self, centroids1: List[Tuple[float, float]], 
                                 centroids2: List[Tuple[float, float]]) -> np.ndarray:
        """Calculate distance matrix between two sets of centroids"""
        centroids1 = np.array(centroids1)
        centroids2 = np.array(centroids2)
        
        # Calculate pairwise distances
        D = np.linalg.norm(centroids1[:, np.newaxis] - centroids2, axis=2)
        
        return D
    
    def get_tracking_info(self) -> Dict:
        """Get comprehensive tracking information"""
        tracking_info = {
            "total_objects": len(self.objects),
            "active_objects": len([obj for obj in self.objects.values() if self.disappeared.get(obj.id, 0) == 0]),
            "objects": {}
        }
        
        for obj_id, obj in self.objects.items():
            tracking_info["objects"][str(obj_id)] = {
                "age": obj.age,
                "class_name": obj.class_name,
                "color": obj.color,
                "confidence_avg": np.mean(obj.confidence_history) if obj.confidence_history else 0,
                "trajectory_length": len(self.trajectory_history.get(obj_id, [])),
                "is_active": self.disappeared.get(obj_id, 0) == 0
            }
        
        return tracking_info
    
    def get_object_trajectory(self, obj_id: int) -> List[Tuple[float, float]]:
        """Get trajectory history for a specific object"""
        return self.trajectory_history.get(obj_id, [])
    
    def predict_object_positions(self) -> Dict[int, Tuple[float, float]]:
        """Predict next positions for all tracked objects"""
        predictions = {}
        
        for obj_id, obj in self.objects.items():
            if obj.kalman_filter and self.disappeared.get(obj_id, 0) == 0:
                prediction = obj.kalman_filter.predict()
                predictions[obj_id] = prediction
        
        return predictions
    
    def draw_tracking_info(self, image: np.ndarray) -> np.ndarray:
        """Draw tracking information on image"""
        result_image = image.copy()
        
        for obj_id, obj in self.objects.items():
            if self.disappeared.get(obj_id, 0) > 0:
                continue  # Skip disappeared objects
            
            # Draw bounding box
            x1, y1, x2, y2 = map(int, obj.bbox)
            cv2.rectangle(result_image, (x1, y1), (x2, y2), obj.color, 2)
            
            # Draw object ID and info
            label = f"ID:{obj_id} {obj.class_name} Age:{obj.age}"
            label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)[0]
            cv2.rectangle(result_image, (x1, y1 - label_size[1] - 10), 
                         (x1 + label_size[0], y1), obj.color, -1)
            cv2.putText(result_image, label, (x1, y1 - 5), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
            
            # Draw trajectory
            trajectory = self.trajectory_history.get(obj_id, [])
            if len(trajectory) > 1:
                points = np.array(trajectory, dtype=np.int32)
                cv2.polylines(result_image, [points], False, obj.color, 2)
            
            # Draw predicted position
            if obj.kalman_filter:
                predicted_pos = obj.kalman_filter.predict()
                pred_x, pred_y = map(int, predicted_pos)
                cv2.circle(result_image, (pred_x, pred_y), 5, (0, 255, 0), -1)
        
        return result_image

# Example usage
if __name__ == "__main__":
    # Create tracker
    tracker = AdvancedObjectTracker()
    
    # Simulate some detections
    detections = [
        {
            'bbox': [100, 100, 200, 200],
            'confidence': 0.9,
            'class_name': 'product display'
        }
    ]
    
    # Update tracking
    tracked_detections = tracker.update(detections)
    print(f"Tracked detections: {tracked_detections}")
    
    # Get tracking info
    info = tracker.get_tracking_info()
    print(f"Tracking info: {info}")

"""
Advanced Multi-Object Tracking using DeepSORT/BYTETrack inspired algorithms
"""

import numpy as np
import cv2
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from scipy.optimize import linear_sum_assignment
import logging

logger = logging.getLogger(__name__)

@dataclass
class Track:
    """Track object with advanced properties"""
    track_id: int
    bbox: List[float]  # [x1, y1, x2, y2]
    confidence: float
    class_id: int
    class_name: str
    age: int
    hits: int
    time_since_update: int
    state: str  # 'Tentative', 'Confirmed', 'Deleted'
    features: Optional[np.ndarray] = None
    velocity: Tuple[float, float] = (0.0, 0.0)
    kalman_filter: Optional[object] = None

class KalmanTracker:
    """Kalman Filter for motion prediction"""
    
    def __init__(self):
        self.kf = cv2.KalmanFilter(8, 4)  # 8 state variables, 4 measurements
        
        # State transition matrix (constant velocity model)
        self.kf.transitionMatrix = np.array([
            [1, 0, 0, 0, 1, 0, 0, 0],  # x
            [0, 1, 0, 0, 0, 1, 0, 0],  # y
            [0, 0, 1, 0, 0, 0, 1, 0],  # w
            [0, 0, 0, 1, 0, 0, 0, 1],  # h
            [0, 0, 0, 0, 1, 0, 0, 0],  # vx
            [0, 0, 0, 0, 0, 1, 0, 0],  # vy
            [0, 0, 0, 0, 0, 0, 1, 0],  # vw
            [0, 0, 0, 0, 0, 0, 0, 1]   # vh
        ], dtype=np.float32)
        
        # Measurement matrix
        self.kf.measurementMatrix = np.array([
            [1, 0, 0, 0, 0, 0, 0, 0],
            [0, 1, 0, 0, 0, 0, 0, 0],
            [0, 0, 1, 0, 0, 0, 0, 0],
            [0, 0, 0, 1, 0, 0, 0, 0]
        ], dtype=np.float32)
        
        # Process noise covariance
        self.kf.processNoiseCov = np.eye(8, dtype=np.float32) * 0.1
        
        # Measurement noise covariance
        self.kf.measurementNoiseCov = np.eye(4, dtype=np.float32) * 0.5
        
        # Error covariance
        self.kf.errorCovPost = np.eye(8, dtype=np.float32)
        
        self.initialized = False
    
    def initialize(self, bbox: List[float]):
        """Initialize Kalman filter with initial bbox"""
        x, y, w, h = bbox[0], bbox[1], bbox[2] - bbox[0], bbox[3] - bbox[1]
        
        self.kf.statePre = np.array([x, y, w, h, 0, 0, 0, 0], dtype=np.float32)
        self.kf.statePost = np.array([x, y, w, h, 0, 0, 0, 0], dtype=np.float32)
        self.initialized = True
    
    def update(self, bbox: List[float]) -> List[float]:
        """Update Kalman filter with new measurement"""
        if not self.initialized:
            self.initialize(bbox)
            return bbox
        
        x, y, w, h = bbox[0], bbox[1], bbox[2] - bbox[0], bbox[3] - bbox[1]
        measurement = np.array([x, y, w, h], dtype=np.float32)
        
        # Predict
        prediction = self.kf.predict()
        
        # Update
        self.kf.correct(measurement)
        
        # Return updated bbox
        state = self.kf.statePost
        return [state[0], state[1], state[0] + state[2], state[1] + state[3]]
    
    def predict(self) -> List[float]:
        """Predict next state"""
        if not self.initialized:
            return [0, 0, 0, 0]
        
        prediction = self.kf.predict()
        return [prediction[0], prediction[1], prediction[0] + prediction[2], prediction[1] + prediction[3]]

class BYTETracker:
    """BYTETrack inspired multi-object tracker"""
    
    def __init__(self, 
                 frame_rate: int = 30,
                 track_thresh: float = 0.5,
                 high_thresh: float = 0.6,
                 match_thresh: float = 0.8,
                 track_buffer: int = 30,
                 mot20: bool = False):
        
        self.frame_rate = frame_rate
        self.track_thresh = track_thresh
        self.high_thresh = high_thresh
        self.match_thresh = match_thresh
        self.track_buffer = track_buffer
        
        # Tracking parameters
        self.frame_id = 0
        self.track_id_count = 0
        self.tracks: List[Track] = []
        self.lost_tracks: List[Track] = []
        self.removed_tracks: List[Track] = []
        
        # Kalman filters for each track
        self.kalman_filters: Dict[int, KalmanTracker] = {}
        
        logger.info("Initialized BYTETracker with advanced tracking")
    
    def _calculate_bbox_iou(self, bbox1: List[float], bbox2: List[float]) -> float:
        """Calculate Intersection over Union (IoU) between two bboxes"""
        x1_1, y1_1, x2_1, y2_1 = bbox1
        x1_2, y1_2, x2_2, y2_2 = bbox2
        
        # Calculate intersection area
        x1_i = max(x1_1, x1_2)
        y1_i = max(y1_1, y1_2)
        x2_i = min(x2_1, x2_2)
        y2_i = min(y2_1, y2_2)
        
        if x2_i <= x1_i or y2_i <= y1_i:
            return 0.0
        
        intersection = (x2_i - x1_i) * (y2_i - y1_i)
        
        # Calculate union area
        area1 = (x2_1 - x1_1) * (y2_1 - y1_1)
        area2 = (x2_2 - x1_2) * (y2_2 - y1_2)
        union = area1 + area2 - intersection
        
        return intersection / union if union > 0 else 0.0
    
    def _calculate_centroid_distance(self, bbox1: List[float], bbox2: List[float]) -> float:
        """Calculate centroid distance between two bboxes"""
        x1_1, y1_1, x2_1, y2_1 = bbox1
        x1_2, y1_2, x2_2, y2_2 = bbox2
        
        centroid1 = ((x1_1 + x2_1) / 2, (y1_1 + y2_1) / 2)
        centroid2 = ((x1_2 + x2_2) / 2, (y1_2 + y2_2) / 2)
        
        return np.sqrt((centroid1[0] - centroid2[0])**2 + (centroid1[1] - centroid2[1])**2)
    
    def _create_track(self, detection: Dict) -> Track:
        """Create a new track from detection"""
        track = Track(
            track_id=self.track_id_count,
            bbox=detection['bbox'],
            confidence=detection['confidence'],
            class_id=detection['class_id'],
            class_name=detection['class_name'],
            age=0,
            hits=1,
            time_since_update=0,
            state='Tentative'
        )
        
        # Initialize Kalman filter
        kalman = KalmanTracker()
        kalman.initialize(detection['bbox'])
        track.kalman_filter = kalman
        self.kalman_filters[self.track_id_count] = kalman
        
        self.track_id_count += 1
        return track
    
    def _associate_detections_to_tracks(self, detections: List[Dict]) -> Tuple[List[Tuple[int, int]], List[int], List[int]]:
        """Associate detections to existing tracks using Hungarian algorithm"""
        if not self.tracks:
            # No existing tracks, all detections are unmatched
            return [], [], list(range(len(detections)))
        if not detections:
            return [], list(range(len(self.tracks))), []
        
        # Create cost matrix
        cost_matrix = np.zeros((len(self.tracks), len(detections)))
        
        for i, track in enumerate(self.tracks):
            for j, detection in enumerate(detections):
                # Use IoU as primary metric
                iou = self._calculate_bbox_iou(track.bbox, detection['bbox'])
                
                # Use centroid distance as secondary metric
                distance = self._calculate_centroid_distance(track.bbox, detection['bbox'])
                distance_score = max(0, 1 - distance / 200)  # Normalize distance
                
                # Combine IoU and distance with confidence
                combined_score = 0.7 * iou + 0.2 * distance_score + 0.1 * detection['confidence']
                cost_matrix[i, j] = 1 - combined_score  # Convert to cost
        
        # Hungarian algorithm
        row_indices, col_indices = linear_sum_assignment(cost_matrix)
        
        # Filter out low-quality matches
        matches = []
        unmatched_tracks = list(range(len(self.tracks)))
        unmatched_detections = list(range(len(detections)))
        
        for i, j in zip(row_indices, col_indices):
            if cost_matrix[i, j] < (1 - self.match_thresh):
                matches.append((i, j))
                unmatched_tracks.remove(i)
                unmatched_detections.remove(j)
        
        return matches, unmatched_tracks, unmatched_detections
    
    def _update_track(self, track: Track, detection: Dict):
        """Update existing track with new detection"""
        track.bbox = detection['bbox']
        track.confidence = detection['confidence']
        track.age += 1
        track.hits += 1
        track.time_since_update = 0
        
        # Update Kalman filter
        if track.kalman_filter:
            track.bbox = track.kalman_filter.update(detection['bbox'])
        
        # Promote to confirmed if enough hits
        if track.hits >= 3 and track.state == 'Tentative':
            track.state = 'Confirmed'
    
    def _predict_tracks(self):
        """Predict next positions for all tracks"""
        for track in self.tracks:
            if track.kalman_filter:
                predicted_bbox = track.kalman_filter.predict()
                track.bbox = predicted_bbox
            track.time_since_update += 1
    
    def _manage_track_lifecycle(self):
        """Manage track lifecycle (promotion, demotion, deletion)"""
        # Move lost tracks to lost_tracks list (be more lenient)
        for track in self.tracks[:]:
            if track.time_since_update > 2:  # Allow 2 frames before moving to lost
                self.tracks.remove(track)
                self.lost_tracks.append(track)
        
        # Try to recover lost tracks (be more lenient with recovery)
        for track in self.lost_tracks[:]:
            if track.time_since_update > self.track_buffer * 2:  # Double the buffer time
                self.lost_tracks.remove(track)
                self.removed_tracks.append(track)
                if track.track_id in self.kalman_filters:
                    del self.kalman_filters[track.track_id]
    
    def update(self, detections: List[Dict]) -> List[Dict]:
        """Update tracker with new detections"""
        self.frame_id += 1
        
        # Separate high and low confidence detections
        high_conf_detections = [d for d in detections if d['confidence'] >= self.high_thresh]
        low_conf_detections = [d for d in detections if d['confidence'] >= self.track_thresh and d['confidence'] < self.high_thresh]
        
        # Predict track positions
        self._predict_tracks()
        
        # Associate high confidence detections to tracks
        matches, unmatched_tracks, unmatched_detections = self._associate_detections_to_tracks(high_conf_detections)
        
        # Update matched tracks
        for track_idx, det_idx in matches:
            self._update_track(self.tracks[track_idx], high_conf_detections[det_idx])
        
        # Create new tracks for unmatched detections
        for det_idx in unmatched_detections:
            if high_conf_detections[det_idx]['confidence'] >= self.track_thresh:
                new_track = self._create_track(high_conf_detections[det_idx])
                self.tracks.append(new_track)
        
        # Try to associate low confidence detections to lost tracks
        if low_conf_detections and self.lost_tracks:
            self._associate_low_conf_detections(low_conf_detections)
        
        # Manage track lifecycle
        self._manage_track_lifecycle()
        
        # Prepare output
        output_detections = []
        for track in self.tracks:
            # Return all tracks, not just confirmed ones
            output_detections.append({
                'bbox': track.bbox,
                'confidence': track.confidence,
                'class_id': track.class_id,
                'class_name': track.class_name,
                'track_id': track.track_id,
                'age': track.age,
                'state': track.state,
                'hits': track.hits
            })
        
        return output_detections
    
    def _associate_low_conf_detections(self, low_conf_detections: List[Dict]):
        """Associate low confidence detections to lost tracks"""
        if not self.lost_tracks:
            return
        
        # Create cost matrix for lost tracks
        cost_matrix = np.zeros((len(self.lost_tracks), len(low_conf_detections)))
        
        for i, track in enumerate(self.lost_tracks):
            for j, detection in enumerate(low_conf_detections):
                iou = self._calculate_bbox_iou(track.bbox, detection['bbox'])
                cost_matrix[i, j] = 1 - iou
        
        # Hungarian algorithm
        row_indices, col_indices = linear_sum_assignment(cost_matrix)
        
        # Recover tracks with good matches
        for i, j in zip(row_indices, col_indices):
            if cost_matrix[i, j] < (1 - 0.3):  # Lower threshold for recovery
                track = self.lost_tracks[i]
                detection = low_conf_detections[j]
                
                self._update_track(track, detection)
                self.lost_tracks.remove(track)
                self.tracks.append(track)
    
    def get_tracking_info(self) -> Dict:
        """Get tracking information"""
        return {
            'total_tracks': len(self.tracks),
            'confirmed_tracks': len([t for t in self.tracks if t.state == 'Confirmed']),
            'tentative_tracks': len([t for t in self.tracks if t.state == 'Tentative']),
            'lost_tracks': len(self.lost_tracks),
            'frame_id': self.frame_id,
            'tracks': {
                str(track.track_id): {
                    'age': track.age,
                    'hits': track.hits,
                    'state': track.state,
                    'class_name': track.class_name,
                    'confidence': track.confidence
                }
                for track in self.tracks
            }
        }

class AdvancedObjectTracker:
    """Advanced object tracker using BYTETrack algorithm"""
    
    def __init__(self, 
                 track_thresh: float = 0.5,
                 high_thresh: float = 0.6,
                 match_thresh: float = 0.8,
                 track_buffer: int = 50):
        
        self.bytetracker = BYTETracker(
            track_thresh=track_thresh,
            high_thresh=high_thresh,
            match_thresh=match_thresh,
            track_buffer=track_buffer
        )
        
        logger.info("Initialized AdvancedObjectTracker with BYTETrack algorithm")
    
    def update(self, detections: List[Dict]) -> List[Dict]:
        """Update tracker with new detections"""
        return self.bytetracker.update(detections)
    
    def get_tracking_info(self) -> Dict:
        """Get tracking information"""
        return self.bytetracker.get_tracking_info()

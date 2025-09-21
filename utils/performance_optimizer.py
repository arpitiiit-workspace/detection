"""
Performance Optimization Utilities
Implements smart throttling, caching, and performance monitoring
"""

import time
import threading
import queue
import logging
from typing import Dict, Any, Optional, Callable
from dataclasses import dataclass
from collections import deque
import psutil
import numpy as np

logger = logging.getLogger(__name__)

@dataclass
class PerformanceMetrics:
    """Performance metrics data structure"""
    processing_time: float
    detection_count: int
    fps: float
    memory_usage: float
    cpu_usage: float
    timestamp: float

class SmartThrottler:
    """Smart throttling system to avoid server overload"""
    
    def __init__(self, max_requests_per_second: float = 2.0, 
                 adaptive_throttling: bool = True):
        self.max_rps = max_requests_per_second
        self.adaptive_throttling = adaptive_throttling
        self.request_times = deque()
        self.processing_times = deque(maxlen=10)
        self.last_request_time = 0
        self.min_interval = 1.0 / max_requests_per_second
        
        # Adaptive parameters
        self.adaptive_multiplier = 1.0
        self.avg_processing_time = 0.0
        
    def should_throttle(self, current_processing_time: Optional[float] = None) -> bool:
        """Determine if request should be throttled"""
        current_time = time.time()
        
        # Remove old request times
        while self.request_times and current_time - self.request_times[0] > 1.0:
            self.request_times.popleft()
        
        # Check if we're at the rate limit
        if len(self.request_times) >= self.max_rps:
            return True
        
        # Check minimum interval
        if current_time - self.last_request_time < self.min_interval:
            return True
        
        # Adaptive throttling based on processing time
        if self.adaptive_throttling and current_processing_time:
            self.processing_times.append(current_processing_time)
            self.avg_processing_time = np.mean(self.processing_times)
            
            # Increase throttling if processing is slow
            if self.avg_processing_time > 1.0:  # If processing takes more than 1 second
                self.adaptive_multiplier = min(2.0, self.adaptive_multiplier * 1.1)
                return current_time - self.last_request_time < (self.min_interval * self.adaptive_multiplier)
            else:
                # Decrease throttling if processing is fast
                self.adaptive_multiplier = max(0.5, self.adaptive_multiplier * 0.95)
        
        return False
    
    def record_request(self, processing_time: Optional[float] = None):
        """Record a request for throttling calculations"""
        current_time = time.time()
        self.request_times.append(current_time)
        self.last_request_time = current_time
        
        if processing_time:
            self.processing_times.append(processing_time)

class PerformanceMonitor:
    """Monitor system performance and detection metrics"""
    
    def __init__(self, history_size: int = 100):
        self.history_size = history_size
        self.metrics_history = deque(maxlen=history_size)
        self.start_time = time.time()
        self.total_requests = 0
        self.total_processing_time = 0.0
        
        # System monitoring
        self.process = psutil.Process()
        
    def record_metrics(self, processing_time: float, detection_count: int):
        """Record performance metrics"""
        current_time = time.time()
        
        # Calculate FPS (approximate)
        fps = 0.0
        if len(self.metrics_history) > 0:
            time_diff = current_time - self.metrics_history[-1].timestamp
            if time_diff > 0:
                fps = 1.0 / time_diff
        
        # Get system metrics
        memory_usage = self.process.memory_percent()
        cpu_usage = self.process.cpu_percent()
        
        # Create metrics object
        metrics = PerformanceMetrics(
            processing_time=processing_time,
            detection_count=detection_count,
            fps=fps,
            memory_usage=memory_usage,
            cpu_usage=cpu_usage,
            timestamp=current_time
        )
        
        # Store metrics
        self.metrics_history.append(metrics)
        
        # Update totals
        self.total_requests += 1
        self.total_processing_time += processing_time
        
        logger.debug(f"Recorded metrics: {processing_time:.3f}s, {detection_count} detections, {fps:.1f} FPS")
    
    def get_current_stats(self) -> Dict[str, Any]:
        """Get current performance statistics"""
        if not self.metrics_history:
            return {}
        
        recent_metrics = list(self.metrics_history)[-10:]  # Last 10 measurements
        
        stats = {
            "uptime": time.time() - self.start_time,
            "total_requests": self.total_requests,
            "total_processing_time": self.total_processing_time,
            "average_processing_time": self.total_processing_time / max(self.total_requests, 1),
            "recent_avg_processing_time": np.mean([m.processing_time for m in recent_metrics]),
            "recent_avg_fps": np.mean([m.fps for m in recent_metrics if m.fps > 0]),
            "recent_avg_detections": np.mean([m.detection_count for m in recent_metrics]),
            "current_memory_usage": recent_metrics[-1].memory_usage if recent_metrics else 0,
            "current_cpu_usage": recent_metrics[-1].cpu_usage if recent_metrics else 0,
            "requests_per_minute": (self.total_requests / max((time.time() - self.start_time) / 60, 0.1))
        }
        
        return stats
    
    def get_performance_alerts(self) -> list:
        """Get performance alerts based on metrics"""
        alerts = []
        
        if not self.metrics_history:
            return alerts
        
        recent_metrics = list(self.metrics_history)[-5:]
        
        # Check for high processing time
        avg_processing_time = np.mean([m.processing_time for m in recent_metrics])
        if avg_processing_time > 2.0:
            alerts.append({
                "type": "high_processing_time",
                "message": f"Average processing time is {avg_processing_time:.2f}s (threshold: 2.0s)",
                "severity": "warning"
            })
        
        # Check for low FPS
        avg_fps = np.mean([m.fps for m in recent_metrics if m.fps > 0])
        if avg_fps < 1.0:
            alerts.append({
                "type": "low_fps",
                "message": f"Average FPS is {avg_fps:.1f} (threshold: 1.0)",
                "severity": "warning"
            })
        
        # Check for high memory usage
        current_memory = recent_metrics[-1].memory_usage
        if current_memory > 80.0:
            alerts.append({
                "type": "high_memory",
                "message": f"Memory usage is {current_memory:.1f}% (threshold: 80%)",
                "severity": "error"
            })
        
        # Check for high CPU usage
        current_cpu = recent_metrics[-1].cpu_usage
        if current_cpu > 90.0:
            alerts.append({
                "type": "high_cpu",
                "message": f"CPU usage is {current_cpu:.1f}% (threshold: 90%)",
                "severity": "error"
            })
        
        return alerts

class ImageProcessor:
    """Optimized image processing utilities"""
    
    def __init__(self, target_size: tuple = (640, 640), quality: float = 0.6):
        self.target_size = target_size
        self.quality = quality
        
    def optimize_for_detection(self, image: np.ndarray) -> tuple:
        """Optimize image for detection processing"""
        original_shape = image.shape
        
        # Resize image if too large
        if image.shape[0] > self.target_size[0] or image.shape[1] > self.target_size[1]:
            scale = min(self.target_size[0] / image.shape[0], 
                       self.target_size[1] / image.shape[1])
            new_width = int(image.shape[1] * scale)
            new_height = int(image.shape[0] * scale)
            
            import cv2
            image = cv2.resize(image, (new_width, new_height), interpolation=cv2.INTER_AREA)
        
        # Convert to RGB if needed
        if len(image.shape) == 3 and image.shape[2] == 3:
            # Assume BGR and convert to RGB
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        return image, original_shape, scale if 'scale' in locals() else 1.0
    
    def encode_for_transmission(self, image: np.ndarray) -> str:
        """Encode image for efficient transmission"""
        import cv2
        import base64
        from io import BytesIO
        
        # Compress image
        encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), int(self.quality * 100)]
        _, buffer = cv2.imencode('.jpg', image, encode_param)
        
        # Convert to base64
        image_base64 = base64.b64encode(buffer).decode('utf-8')
        
        return f"data:image/jpeg;base64,{image_base64}"

class RequestQueue:
    """Thread-safe request queue for handling concurrent requests"""
    
    def __init__(self, max_size: int = 10):
        self.queue = queue.Queue(maxsize=max_size)
        self.processing = False
        self.worker_thread = None
        
    def add_request(self, request_data: Dict[str, Any], callback: Callable):
        """Add request to queue"""
        try:
            self.queue.put((request_data, callback), timeout=1.0)
            return True
        except queue.Full:
            logger.warning("Request queue is full, dropping request")
            return False
    
    def start_worker(self):
        """Start background worker thread"""
        if not self.processing:
            self.processing = True
            self.worker_thread = threading.Thread(target=self._worker, daemon=True)
            self.worker_thread.start()
    
    def stop_worker(self):
        """Stop background worker thread"""
        self.processing = False
        if self.worker_thread:
            self.worker_thread.join(timeout=5.0)
    
    def _worker(self):
        """Background worker for processing requests"""
        while self.processing:
            try:
                request_data, callback = self.queue.get(timeout=1.0)
                
                try:
                    result = callback(request_data)
                    # Handle result as needed
                except Exception as e:
                    logger.error(f"Request processing failed: {e}")
                finally:
                    self.queue.task_done()
                    
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Worker error: {e}")

class CacheManager:
    """Simple cache manager for detection results"""
    
    def __init__(self, max_size: int = 100, ttl: float = 30.0):
        self.max_size = max_size
        self.ttl = ttl
        self.cache = {}
        self.access_times = {}
        
    def get(self, key: str) -> Optional[Any]:
        """Get cached item"""
        if key in self.cache:
            if time.time() - self.access_times[key] < self.ttl:
                self.access_times[key] = time.time()
                return self.cache[key]
            else:
                # Expired
                del self.cache[key]
                del self.access_times[key]
        
        return None
    
    def set(self, key: str, value: Any):
        """Set cached item"""
        # Remove oldest items if cache is full
        if len(self.cache) >= self.max_size:
            oldest_key = min(self.access_times.keys(), key=lambda k: self.access_times[k])
            del self.cache[oldest_key]
            del self.access_times[oldest_key]
        
        self.cache[key] = value
        self.access_times[key] = time.time()
    
    def clear(self):
        """Clear cache"""
        self.cache.clear()
        self.access_times.clear()

# Performance optimization decorators
def monitor_performance(func):
    """Decorator to monitor function performance"""
    def wrapper(*args, **kwargs):
        start_time = time.time()
        try:
            result = func(*args, **kwargs)
            processing_time = time.time() - start_time
            logger.debug(f"{func.__name__} completed in {processing_time:.3f}s")
            return result
        except Exception as e:
            processing_time = time.time() - start_time
            logger.error(f"{func.__name__} failed after {processing_time:.3f}s: {e}")
            raise
    
    return wrapper

def throttle_requests(max_rps: float = 2.0):
    """Decorator to throttle function calls"""
    throttler = SmartThrottler(max_rps)
    
    def decorator(func):
        def wrapper(*args, **kwargs):
            if throttler.should_throttle():
                logger.debug(f"Throttling {func.__name__}")
                return None
            
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                processing_time = time.time() - start_time
                throttler.record_request(processing_time)
                return result
            except Exception as e:
                processing_time = time.time() - start_time
                throttler.record_request(processing_time)
                raise
        
        return wrapper
    return decorator

# Example usage
if __name__ == "__main__":
    # Test performance monitoring
    monitor = PerformanceMonitor()
    
    # Simulate some metrics
    for i in range(5):
        monitor.record_metrics(0.5 + i * 0.1, i * 2)
        time.sleep(0.1)
    
    # Get stats
    stats = monitor.get_current_stats()
    print(f"Performance stats: {stats}")
    
    # Get alerts
    alerts = monitor.get_performance_alerts()
    print(f"Alerts: {alerts}")
    
    # Test throttler
    throttler = SmartThrottler(max_requests_per_second=2.0)
    
    for i in range(10):
        should_throttle = throttler.should_throttle()
        print(f"Request {i}: throttle={should_throttle}")
        throttler.record_request(0.1)
        time.sleep(0.1)

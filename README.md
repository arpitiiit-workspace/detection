# 🛍️ Retail Detection System

A comprehensive real-time retail object detection system with mobile integration, supporting multiple on-premise AI models and advanced object tracking.

## 🌟 Features

### 🤖 AI Detection Engine
- **Multiple Model Support**: YOLO, Grounding DINO, Computer Vision fallback
- **Retail Object Categories**: Product displays, marketing materials, shelf displays, floor displays, signage, packaging, fixtures, display cases, product racks, banners
- **On-Premise Ready**: No cloud dependencies, runs entirely locally
- **Smart Fallback**: Automatic fallback to computer vision if AI models fail

### 📱 Mobile Interface
- **WebRTC Camera Access**: Direct iPhone/Android camera integration
- **Real-Time Streaming**: Live video feed with detection overlay
- **Touch-Friendly Controls**: Mobile-optimized UI with intuitive controls
- **Camera Switching**: Toggle between front and back cameras
- **Responsive Design**: Works on all mobile screen sizes

### 🎯 Object Tracking
- **Persistent IDs**: Objects maintain consistent IDs across frames
- **Kalman Filtering**: Smooth trajectory prediction and interpolation
- **Confidence Scoring**: Age-based confidence tracking
- **Color-Coded Visualization**: Unique colors for each tracked object
- **Trajectory History**: Visual trail showing object movement

### ⚡ Performance Optimizations
- **Smart Throttling**: Prevents server overload with adaptive rate limiting
- **Image Optimization**: Automatic resizing and compression for speed
- **Performance Monitoring**: Real-time metrics and alerting
- **Memory Management**: Efficient resource usage and cleanup

### 🌐 Deployment
- **Ngrok Integration**: HTTPS tunneling for mobile access
- **Cross-Platform**: Works on Windows, macOS, Linux
- **Health Monitoring**: Comprehensive health checks and diagnostics
- **Easy Setup**: One-command deployment with automatic configuration

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Camera-enabled mobile device
- Internet connection (for initial model downloads)

### Installation

1. **Clone and Setup**
```bash
cd retail_detection_system
pip install -r requirements.txt
```

2. **Download Models** (Optional - models will download automatically on first use)
```bash
# Download YOLO model
wget https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt

# Grounding DINO will download automatically from Hugging Face
```

3. **Start the System**
```bash
python deploy/start_server.py
```

4. **Access on Mobile**
- The system will display a public HTTPS URL (via ngrok)
- Open this URL on your mobile device
- Allow camera permissions when prompted
- Tap "Start Detection" to begin real-time detection

## 📋 API Endpoints

### Health Check
```http
GET /api/health
```
Returns server status, uptime, and available models.

### Detection
```http
POST /api/mece-retail/detect
Content-Type: application/json

{
  "image": "data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQ...",
  "use_tracking": true,
  "model_type": "yolo"
}
```

### Model Management
```http
GET /api/mece-retail/models
POST /api/mece-retail/switch-model
```

### Performance Stats
```http
GET /api/mece-retail/stats
```

## 🏗️ Architecture

```
retail_detection_system/
├── detection_engine/          # AI detection models
│   ├── retail_detector.py    # Main detection engine
│   └── object_tracker.py     # Advanced tracking system
├── server/                    # Flask API server
│   └── mobile_server.py      # RESTful API endpoints
├── templates/                 # Web interfaces
│   └── mobile_interface.html # Mobile-optimized UI
├── utils/                     # Utilities and optimizations
│   └── performance_optimizer.py
├── deploy/                    # Deployment scripts
│   ├── setup_ngrok.py        # Ngrok tunnel management
│   └── start_server.py       # Main deployment script
├── tests/                     # Test suite
│   └── test_system.py        # Comprehensive tests
└── logs/                      # Log files
```

## 🔧 Configuration

### Detection Models (`detection_config.json`)
```json
[
  {
    "model_type": "yolo",
    "model_path": "yolov8n.pt",
    "confidence_threshold": 0.5,
    "nms_threshold": 0.4,
    "max_detections": 100,
    "input_size": [640, 640],
    "device": "auto"
  }
]
```

### Supported Models
- **YOLO**: Fast, general-purpose object detection
- **Grounding DINO**: Zero-shot detection with text queries
- **Computer Vision**: OpenCV-based fallback detection
- **Future**: OWLv2, OWL-ViT, NanoOWL, YOLO-World, Detic, GLIP-T, MQ-Det, ViLD

## 📱 Mobile Usage

### iPhone Setup
1. Open Safari browser
2. Navigate to the provided HTTPS URL
3. Tap "Share" → "Add to Home Screen" (optional)
4. Allow camera permissions
5. Use back camera for best results

### Android Setup
1. Open Chrome browser
2. Navigate to the provided HTTPS URL
3. Allow camera permissions
4. Use back camera for best results

### Controls
- **Start/Stop Detection**: Toggle real-time detection
- **Switch Camera**: Toggle between front/back cameras
- **Model Selection**: Choose different detection models
- **Tracking**: Persistent object IDs across frames

## 🎯 Retail Object Categories

The system detects and tracks:
1. **Product Display** - Main product showcases
2. **Retail Marketing Material** - Promotional displays
3. **Shelf Product Display** - Products on shelves
4. **Floor Product Display** - Products on floor displays
5. **Retail Signage** - Store signs and labels
6. **Product Packaging** - Product containers and boxes
7. **Retail Fixture** - Store furniture and fixtures
8. **Display Case** - Glass cases and cabinets
9. **Product Rack** - Clothing and product racks
10. **Retail Banner** - Promotional banners and flags

## ⚡ Performance Features

### Real-Time Processing
- **2 FPS Detection**: Optimized for mobile performance
- **<1 Second Processing**: Fast detection response
- **Smart Throttling**: Prevents server overload
- **Adaptive Quality**: Automatic image optimization

### Object Tracking
- **Persistent IDs**: Objects maintain IDs across frames
- **Smooth Interpolation**: Kalman filter for smooth movement
- **Confidence Decay**: Age-based confidence scoring
- **Trajectory Visualization**: Visual movement trails

### Performance Monitoring
- **Real-Time Metrics**: Processing time, FPS, memory usage
- **Automatic Alerts**: Performance issue notifications
- **Resource Management**: Efficient memory and CPU usage
- **Debug Logging**: Comprehensive troubleshooting information

## 🧪 Testing

### Run Test Suite
```bash
python tests/test_system.py
```

### Test Coverage
- ✅ Detection engine initialization
- ✅ Object detection functionality
- ✅ Object tracking system
- ✅ Performance monitoring
- ✅ Smart throttling
- ✅ Server health endpoints
- ✅ Mobile interface accessibility
- ✅ Model switching
- ✅ Integration tests
- ✅ Performance benchmarks

### Sample Data
Place test images in `sample_data/` directory for integration testing.

## 🚀 Deployment Options

### Local Development
```bash
python deploy/start_server.py --no-ngrok
```

### Production with Ngrok
```bash
python deploy/start_server.py --ngrok-token YOUR_TOKEN
```

### Custom Configuration
```bash
python deploy/start_server.py \
  --host 0.0.0.0 \
  --port 5000 \
  --ngrok-subdomain my-retail-detection \
  --config custom_config.json
```

## 🔍 Troubleshooting

### Common Issues

**Camera Not Working**
- Ensure HTTPS connection (required for WebRTC)
- Check camera permissions in browser
- Try switching between front/back cameras

**Slow Performance**
- Check available models in health endpoint
- Monitor performance stats
- Try switching to faster model (YOLO)

**Detection Not Working**
- Verify models are downloaded
- Check detection engine status in health endpoint
- Review server logs for errors

**Mobile Connection Issues**
- Ensure ngrok tunnel is active
- Check HTTPS URL is accessible
- Verify device is on internet connection

### Debug Mode
```bash
python deploy/start_server.py --debug
```

### Log Files
- `logs/server.log` - Server logs
- `logs/server_startup.log` - Startup logs
- Check console output for real-time debugging

## 📊 Performance Benchmarks

### Typical Performance
- **YOLO Model**: 200-500ms processing time
- **Grounding DINO**: 800-1500ms processing time
- **CV Fallback**: 50-100ms processing time
- **Mobile FPS**: 1-2 FPS (optimized for battery life)
- **Memory Usage**: 200-500MB (depending on model)

### Optimization Tips
- Use YOLO for fastest detection
- Enable tracking for better user experience
- Monitor performance stats regularly
- Use appropriate image sizes for your use case

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Ultralytics** for YOLO models
- **IDEA Research** for Grounding DINO
- **OpenCV** for computer vision utilities
- **Flask** for web framework
- **Ngrok** for HTTPS tunneling

---

**Ready to detect retail objects in real-time? Start the system and open the mobile interface on your device!** 📱🛍️

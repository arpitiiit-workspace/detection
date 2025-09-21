# 🚀 Retail Detection System - Deployment Guide

## 📋 Quick Start

### 1. Prerequisites
- Python 3.8 or higher
- Camera-enabled mobile device (iPhone/Android)
- Internet connection (for initial model downloads)

### 2. Installation
```bash
# Clone or navigate to the project directory
cd retail_detection_system

# Install dependencies
pip install -r requirements.txt

# Run core functionality test
python test_core_functionality.py
```

### 3. Start the System
```bash
# Simple startup
python start_system.py

# Or with full deployment options
python deploy/start_server.py --help
```

### 4. Access on Mobile
1. The system will display a local URL: `http://localhost:5000`
2. For mobile access, you have two options:
   - **Same Network**: Ensure your mobile device is on the same WiFi network
   - **Public Access**: Use ngrok for HTTPS tunneling (see Ngrok Setup below)

## 🌐 Ngrok Setup (Recommended for Mobile)

### Option 1: Automatic Setup
```bash
python deploy/start_server.py --ngrok-token YOUR_NGROK_TOKEN
```

### Option 2: Manual Setup
1. Download ngrok from https://ngrok.com/download
2. Sign up for a free account and get your auth token
3. Run:
```bash
ngrok authtoken YOUR_TOKEN
python start_system.py
# In another terminal:
ngrok http 5000
```

### Option 3: Using the Built-in Ngrok Manager
```bash
python deploy/setup_ngrok.py
```

## 📱 Mobile Usage

### iPhone Setup
1. Open Safari browser
2. Navigate to the provided URL
3. Tap "Share" → "Add to Home Screen" (optional)
4. Allow camera permissions when prompted
5. Tap "Start Detection" to begin

### Android Setup
1. Open Chrome browser
2. Navigate to the provided URL
3. Allow camera permissions
4. Tap "Start Detection" to begin

### Controls
- **Start/Stop Detection**: Toggle real-time detection
- **Switch Camera**: Toggle between front/back cameras
- **Model Selection**: Choose different detection models
- **Tracking**: Objects maintain consistent IDs across frames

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

## 🤖 Available Detection Models

### YOLO (Default - Fastest)
- **Speed**: ~100-200ms processing time
- **Accuracy**: Good for general object detection
- **Best for**: Real-time mobile detection

### Grounding DINO (Most Accurate)
- **Speed**: ~800-1500ms processing time  
- **Accuracy**: Excellent with text queries
- **Best for**: High-accuracy detection

### Computer Vision Fallback
- **Speed**: ~50-100ms processing time
- **Accuracy**: Basic detection only
- **Best for**: When AI models fail

## ⚡ Performance Optimization

### Real-Time Settings
- **Detection Rate**: 2 FPS (500ms intervals)
- **Image Quality**: 60% JPEG compression
- **Max Resolution**: 640x640 pixels
- **Smart Throttling**: Prevents server overload

### Mobile Optimization
- **Touch-Friendly UI**: Large buttons and controls
- **Responsive Design**: Works on all screen sizes
- **Battery Efficient**: Optimized for mobile devices
- **WebRTC Camera**: Direct camera access without plugins

## 🔧 Configuration

### Detection Settings (`detection_config.json`)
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

### Server Settings
- **Host**: 0.0.0.0 (all interfaces)
- **Port**: 5000 (default)
- **Debug Mode**: Disabled by default
- **CORS**: Enabled for mobile access

## 📊 API Endpoints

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

## 🧪 Testing

### Run All Tests
```bash
python tests/test_system.py
```

### Test Core Functionality
```bash
python test_core_functionality.py
```

### Test Server Endpoints
```bash
# Start server first
python start_system.py

# In another terminal
curl http://localhost:5000/api/health
```

## 🐛 Troubleshooting

### Common Issues

**Camera Not Working**
- Ensure HTTPS connection (required for WebRTC)
- Check camera permissions in browser
- Try switching between front/back cameras
- Use ngrok for HTTPS tunneling

**Slow Performance**
- Check available models in health endpoint
- Switch to YOLO model for fastest performance
- Monitor performance stats
- Reduce image quality if needed

**Detection Not Working**
- Verify models are downloaded (check logs)
- Check detection engine status in health endpoint
- Review server logs for errors
- Try computer vision fallback model

**Mobile Connection Issues**
- Ensure ngrok tunnel is active (for public access)
- Check HTTPS URL is accessible
- Verify device is on internet connection
- Try refreshing the page

### Debug Mode
```bash
python deploy/start_server.py --debug
```

### Log Files
- `logs/server.log` - Server logs
- `logs/server_startup.log` - Startup logs
- Console output for real-time debugging

## 📈 Performance Benchmarks

### Typical Performance
- **YOLO Model**: 100-200ms processing time
- **Grounding DINO**: 800-1500ms processing time
- **CV Fallback**: 50-100ms processing time
- **Mobile FPS**: 1-2 FPS (optimized for battery)
- **Memory Usage**: 200-500MB (depending on model)

### Optimization Tips
- Use YOLO for fastest detection
- Enable tracking for better user experience
- Monitor performance stats regularly
- Use appropriate image sizes for your use case

## 🔒 Security Considerations

- **HTTPS Required**: WebRTC requires secure connection
- **Local Processing**: All detection happens on-premise
- **No Cloud Dependencies**: Models run locally
- **CORS Enabled**: Configured for mobile access

## 📚 Additional Resources

- **README.md**: Comprehensive system documentation
- **API Documentation**: Available in server code
- **Sample Data**: Located in `sample_data/` directory
- **Configuration Examples**: See `detection_config.json`

## 🆘 Support

### Getting Help
1. Check the troubleshooting section above
2. Review server logs for error messages
3. Run the test suite to identify issues
4. Check the README.md for detailed documentation

### System Requirements
- **CPU**: Multi-core recommended
- **RAM**: 4GB minimum, 8GB recommended
- **Storage**: 2GB for models and dependencies
- **Network**: Internet for initial model downloads

---

**🎉 Your Retail Detection System is ready! Start the server and begin detecting retail objects in real-time on your mobile device!** 📱🛍️

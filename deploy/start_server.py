"""
Server Startup Script for Retail Detection System
Handles server initialization, ngrok setup, and deployment
"""

import os
import sys
import time
import logging
import argparse
import signal
import threading
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from server.mobile_server import RetailDetectionServer
from deploy.setup_ngrok import NgrokManager, test_ngrok_connection

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/server_startup.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class RetailDetectionDeployment:
    """Handle complete deployment of retail detection system"""
    
    def __init__(self, config: dict):
        self.config = config
        self.server = None
        self.ngrok_manager = None
        self.tunnel_url = None
        self.running = False
        
    def setup_directories(self):
        """Create necessary directories"""
        directories = ['logs', 'models', 'sample_data', 'exports']
        
        for directory in directories:
            Path(directory).mkdir(exist_ok=True)
            logger.info(f"Created directory: {directory}")
    
    def setup_ngrok(self) -> bool:
        """Setup ngrok tunneling"""
        try:
            self.ngrok_manager = NgrokManager()
            
            # Setup config
            if not self.ngrok_manager.setup_config(self.config.get('ngrok_auth_token')):
                logger.error("Failed to setup ngrok config")
                return False
            
            # Start tunnel
            port = self.config.get('server_port', 5000)
            subdomain = self.config.get('ngrok_subdomain')
            
            if not self.ngrok_manager.start_tunnel(port, subdomain):
                logger.error("Failed to start ngrok tunnel")
                return False
            
            # Get tunnel URL
            self.tunnel_url = self.ngrok_manager.get_tunnel_url()
            
            if not self.tunnel_url:
                logger.error("Failed to get tunnel URL")
                return False
            
            logger.info(f"Ngrok tunnel established: {self.tunnel_url}")
            return True
            
        except Exception as e:
            logger.error(f"Ngrok setup failed: {e}")
            return False
    
    def start_server(self):
        """Start the Flask server"""
        try:
            # Create server instance
            config_file = self.config.get('detection_config', 'detection_config.json')
            self.server = RetailDetectionServer(config_file)
            
            # Start server in a separate thread
            server_thread = threading.Thread(
                target=self.server.run,
                kwargs={
                    'host': self.config.get('server_host', '0.0.0.0'),
                    'port': self.config.get('server_port', 5000),
                    'debug': self.config.get('debug', False)
                },
                daemon=True
            )
            
            server_thread.start()
            
            # Wait for server to start
            time.sleep(2)
            
            logger.info("Flask server started successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to start server: {e}")
            return False
    
    def test_deployment(self) -> bool:
        """Test the complete deployment"""
        try:
            if not self.tunnel_url:
                logger.error("No tunnel URL available for testing")
                return False
            
            # Test ngrok connection
            if not test_ngrok_connection(self.tunnel_url):
                logger.error("Ngrok connection test failed")
                return False
            
            logger.info("Deployment test successful!")
            return True
            
        except Exception as e:
            logger.error(f"Deployment test failed: {e}")
            return False
    
    def run(self):
        """Run the complete deployment"""
        try:
            logger.info("Starting Retail Detection System deployment...")
            
            # Setup directories
            self.setup_directories()
            
            # Start server
            if not self.start_server():
                logger.error("Server startup failed")
                return False
            
            # Setup ngrok if enabled
            if self.config.get('use_ngrok', True):
                if not self.setup_ngrok():
                    logger.warning("Ngrok setup failed, continuing without tunnel")
                    self.tunnel_url = None
            
            # Test deployment
            if not self.test_deployment():
                logger.warning("Deployment test failed, but continuing...")
            
            # Print deployment info
            self.print_deployment_info()
            
            # Set running flag
            self.running = True
            
            # Keep running
            self.keep_alive()
            
        except KeyboardInterrupt:
            logger.info("Received interrupt signal, shutting down...")
            self.shutdown()
        except Exception as e:
            logger.error(f"Deployment failed: {e}")
            self.shutdown()
    
    def print_deployment_info(self):
        """Print deployment information"""
        print("\n" + "="*60)
        print("🛍️  RETAIL DETECTION SYSTEM DEPLOYED")
        print("="*60)
        
        print(f"📱 Mobile Interface: {self.tunnel_url or 'http://localhost:5000'}")
        print(f"🔗 API Health Check: {(self.tunnel_url or 'http://localhost:5000')}/api/health")
        print(f"📊 Detection Endpoint: {(self.tunnel_url or 'http://localhost:5000')}/api/mece-retail/detect")
        
        if self.tunnel_url:
            print(f"\n🌐 Public HTTPS URL: {self.tunnel_url}")
            print("📱 Use this URL on your mobile device to access the system")
        else:
            print(f"\n🏠 Local URL: http://localhost:{self.config.get('server_port', 5000)}")
            print("📱 For mobile access, ensure your device is on the same network")
        
        print("\n📋 Available Models:")
        if self.server and self.server.detection_engine:
            for model in self.server.detection_engine.get_available_detectors():
                print(f"   • {model}")
        
        print("\n🎯 Retail Object Categories:")
        categories = [
            "product display", "retail marketing material", 
            "shelf product display", "floor product display",
            "retail signage", "product packaging", "retail fixture",
            "display case", "product rack", "retail banner"
        ]
        for category in categories:
            print(f"   • {category}")
        
        print("\n⚡ Performance Features:")
        print("   • Real-time object tracking with persistent IDs")
        print("   • Smart throttling to prevent server overload")
        print("   • Mobile-optimized interface with WebRTC camera")
        print("   • Multiple detection models with fallback")
        print("   • Performance monitoring and alerts")
        
        print("\n📱 Mobile Usage:")
        print("   1. Open the URL on your mobile device")
        print("   2. Allow camera permissions when prompted")
        print("   3. Tap 'Start Detection' to begin real-time detection")
        print("   4. Use 'Switch Camera' to toggle between front/back camera")
        print("   5. Select different models from the dropdown")
        
        print("\n🛑 Press Ctrl+C to stop the server")
        print("="*60)
    
    def keep_alive(self):
        """Keep the deployment running"""
        try:
            while self.running:
                time.sleep(1)
                
                # Check server health
                if self.server and not self.server.detection_engine:
                    logger.warning("Detection engine is not active")
                
                # Check ngrok status
                if self.ngrok_manager and not self.ngrok_manager.is_running():
                    logger.warning("Ngrok tunnel appears to be down")
                
        except KeyboardInterrupt:
            logger.info("Received interrupt signal")
            self.running = False
    
    def shutdown(self):
        """Shutdown the deployment"""
        logger.info("Shutting down Retail Detection System...")
        
        self.running = False
        
        # Stop ngrok
        if self.ngrok_manager:
            self.ngrok_manager.stop_tunnel()
            logger.info("Ngrok tunnel stopped")
        
        # Stop server
        if self.server:
            # Note: Flask server will stop when main thread exits
            logger.info("Flask server stopped")
        
        logger.info("Shutdown complete")

def signal_handler(signum, frame):
    """Handle interrupt signals"""
    logger.info(f"Received signal {signum}")
    sys.exit(0)

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Retail Detection System Deployment')
    
    parser.add_argument('--host', default='0.0.0.0', help='Server host')
    parser.add_argument('--port', type=int, default=5000, help='Server port')
    parser.add_argument('--debug', action='store_true', help='Enable debug mode')
    parser.add_argument('--no-ngrok', action='store_true', help='Disable ngrok tunneling')
    parser.add_argument('--ngrok-token', help='Ngrok authentication token')
    parser.add_argument('--ngrok-subdomain', help='Ngrok subdomain')
    parser.add_argument('--config', default='detection_config.json', help='Detection config file')
    
    args = parser.parse_args()
    
    # Setup signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Create deployment configuration
    config = {
        'server_host': args.host,
        'server_port': args.port,
        'debug': args.debug,
        'use_ngrok': not args.no_ngrok,
        'ngrok_auth_token': args.ngrok_token,
        'ngrok_subdomain': args.ngrok_subdomain,
        'detection_config': args.config
    }
    
    # Create and run deployment
    deployment = RetailDetectionDeployment(config)
    deployment.run()

if __name__ == "__main__":
    main()

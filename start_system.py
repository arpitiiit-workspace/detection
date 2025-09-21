"""
Simple startup script for Retail Detection System
"""

import os
import sys
import logging
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

from server.mobile_server import RetailDetectionServer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def main():
    """Start the retail detection system"""
    print("🛍️  Starting Retail Detection System...")
    
    # Create logs directory
    os.makedirs('logs', exist_ok=True)
    
    try:
        # Create and start server
        server = RetailDetectionServer()
        
        print("\n📱 Mobile Interface: http://localhost:5000")
        print("🔗 API Health Check: http://localhost:5000/api/health")
        print("📊 Detection Endpoint: http://localhost:5000/api/mece-retail/detect")
        print("\n🛑 Press Ctrl+C to stop the server")
        
        # Run server
        server.run(host='0.0.0.0', port=5000, debug=False)
        
    except KeyboardInterrupt:
        print("\n👋 Shutting down Retail Detection System...")
    except Exception as e:
        print(f"❌ Failed to start server: {e}")

if __name__ == "__main__":
    main()

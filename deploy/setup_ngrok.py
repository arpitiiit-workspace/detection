"""
Ngrok Setup and Management for Retail Detection System
Provides HTTPS tunneling for mobile access
"""

import os
import sys
import json
import time
import subprocess
import logging
import requests
from pathlib import Path
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class NgrokManager:
    """Manage ngrok tunneling for the retail detection system"""
    
    def __init__(self, ngrok_path: str = "ngrok", config_file: str = "ngrok.yml"):
        self.ngrok_path = ngrok_path
        self.config_file = config_file
        self.process = None
        self.tunnel_url = None
        self.api_url = "http://localhost:4040"
        
    def setup_config(self, auth_token: Optional[str] = None) -> bool:
        """Setup ngrok configuration"""
        try:
            config_path = Path(self.config_file)
            
            # Create basic config if it doesn't exist
            if not config_path.exists():
                config = {
                    "version": "2",
                    "authtoken": auth_token or "",
                    "tunnels": {
                        "retail-detection": {
                            "proto": "http",
                            "addr": "5000",
                            "bind_tls": True,
                            "subdomain": None
                        }
                    }
                }
                
                with open(config_path, 'w') as f:
                    import yaml
                    yaml.dump(config, f)
                
                logger.info(f"Created ngrok config file: {config_path}")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to setup ngrok config: {e}")
            return False
    
    def start_tunnel(self, port: int = 5000, subdomain: Optional[str] = None) -> bool:
        """Start ngrok tunnel"""
        try:
            # Check if ngrok is already running
            if self.is_running():
                logger.info("Ngrok is already running")
                return True
            
            # Build command
            cmd = [self.ngrok_path, "http", str(port)]
            
            if subdomain:
                cmd.extend(["--subdomain", subdomain])
            
            if os.path.exists(self.config_file):
                cmd.extend(["--config", self.config_file])
            
            # Start ngrok process
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Wait for ngrok to start
            time.sleep(3)
            
            # Get tunnel URL
            if self.get_tunnel_url():
                logger.info(f"Ngrok tunnel started successfully: {self.tunnel_url}")
                return True
            else:
                logger.error("Failed to get tunnel URL")
                return False
                
        except Exception as e:
            logger.error(f"Failed to start ngrok tunnel: {e}")
            return False
    
    def stop_tunnel(self) -> bool:
        """Stop ngrok tunnel"""
        try:
            if self.process:
                self.process.terminate()
                self.process.wait(timeout=5)
                self.process = None
                self.tunnel_url = None
                logger.info("Ngrok tunnel stopped")
                return True
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to stop ngrok tunnel: {e}")
            return False
    
    def is_running(self) -> bool:
        """Check if ngrok is running"""
        try:
            response = requests.get(f"{self.api_url}/api/tunnels", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def get_tunnel_url(self) -> Optional[str]:
        """Get the public tunnel URL"""
        try:
            response = requests.get(f"{self.api_url}/api/tunnels", timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                
                for tunnel in data.get('tunnels', []):
                    if tunnel.get('proto') == 'https':
                        self.tunnel_url = tunnel.get('public_url')
                        return self.tunnel_url
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to get tunnel URL: {e}")
            return None
    
    def get_tunnel_info(self) -> Dict[str, Any]:
        """Get comprehensive tunnel information"""
        try:
            response = requests.get(f"{self.api_url}/api/tunnels", timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                
                tunnels = []
                for tunnel in data.get('tunnels', []):
                    tunnels.append({
                        'name': tunnel.get('name'),
                        'proto': tunnel.get('proto'),
                        'public_url': tunnel.get('public_url'),
                        'config': tunnel.get('config', {}),
                        'metrics': tunnel.get('metrics', {})
                    })
                
                return {
                    'status': 'running',
                    'tunnels': tunnels,
                    'timestamp': time.time()
                }
            
            return {'status': 'not_running', 'tunnels': []}
            
        except Exception as e:
            logger.error(f"Failed to get tunnel info: {e}")
            return {'status': 'error', 'error': str(e)}
    
    def install_ngrok(self) -> bool:
        """Install ngrok if not present"""
        try:
            # Check if ngrok is already installed
            result = subprocess.run([self.ngrok_path, 'version'], 
                                  capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info("Ngrok is already installed")
                return True
            
            # Try to download and install ngrok
            logger.info("Ngrok not found, attempting to install...")
            
            # This is a simplified installation - in practice, you'd need to
            # download the appropriate binary for the platform
            logger.warning("Please install ngrok manually from https://ngrok.com/download")
            return False
            
        except Exception as e:
            logger.error(f"Failed to install ngrok: {e}")
            return False

def setup_ngrok_tunnel(port: int = 5000, auth_token: Optional[str] = None, 
                      subdomain: Optional[str] = None) -> Optional[str]:
    """Setup ngrok tunnel and return public URL"""
    
    manager = NgrokManager()
    
    # Install ngrok if needed
    if not manager.install_ngrok():
        logger.error("Ngrok installation failed")
        return None
    
    # Setup config
    if not manager.setup_config(auth_token):
        logger.error("Ngrok config setup failed")
        return None
    
    # Start tunnel
    if not manager.start_tunnel(port, subdomain):
        logger.error("Failed to start ngrok tunnel")
        return None
    
    # Get tunnel URL
    tunnel_url = manager.get_tunnel_url()
    
    if tunnel_url:
        logger.info(f"Ngrok tunnel established: {tunnel_url}")
        return tunnel_url
    else:
        logger.error("Failed to get tunnel URL")
        return None

def test_ngrok_connection(tunnel_url: str) -> bool:
    """Test if ngrok tunnel is working"""
    try:
        response = requests.get(f"{tunnel_url}/api/health", timeout=10)
        return response.status_code == 200
    except Exception as e:
        logger.error(f"Ngrok connection test failed: {e}")
        return False

# Example usage
if __name__ == "__main__":
    # Setup logging
    logging.basicConfig(level=logging.INFO)
    
    # Setup ngrok tunnel
    tunnel_url = setup_ngrok_tunnel(port=5000)
    
    if tunnel_url:
        print(f"Tunnel URL: {tunnel_url}")
        
        # Test connection
        if test_ngrok_connection(tunnel_url):
            print("Connection test successful!")
        else:
            print("Connection test failed!")
    else:
        print("Failed to setup ngrok tunnel")

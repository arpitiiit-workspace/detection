"""
Check ngrok status and get public URL
"""

import requests
import time

def check_ngrok():
    """Check ngrok status and return public URL"""
    try:
        response = requests.get("http://localhost:4040/api/tunnels", timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            tunnels = data.get('tunnels', [])
            
            print("🌐 Ngrok Status:")
            for tunnel in tunnels:
                proto = tunnel.get('proto', 'unknown')
                public_url = tunnel.get('public_url', 'unknown')
                print(f"   {proto.upper()}: {public_url}")
                
                if proto == 'https':
                    print(f"\n📱 Mobile Access URL: {public_url}")
                    print("   Open this URL on your mobile device for real-time detection!")
                    return public_url
            
            if not tunnels:
                print("   No active tunnels found")
                
        else:
            print(f"❌ Ngrok API returned status {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Ngrok not running or not accessible: {e}")
        print("\n📱 To set up mobile access:")
        print("   1. Start ngrok: ngrok http 5000")
        print("   2. Copy the HTTPS URL")
        print("   3. Open on your mobile device")
    
    return None

if __name__ == "__main__":
    check_ngrok()

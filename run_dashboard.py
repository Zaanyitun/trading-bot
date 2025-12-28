#!/usr/bin/env python3
"""
Simple script to run the web dashboard
"""
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from web_dashboard import app

if __name__ == '__main__':
    print("=" * 60)
    print("🚀 Starting Trading Bot Web Dashboard")
    print("=" * 60)
    print("\n📊 Open your Chrome browser and go to:")
    print("   http://localhost:5001")
    print("   (Note: Using port 5001 because macOS AirPlay uses port 5000)")
    print("\n🔄 Auto-refreshes every 5 seconds")
    print("🛑 Press Ctrl+C to stop\n")
    print("=" * 60 + "\n")
    
    try:
        app.run(debug=False, host='127.0.0.1', port=5001, threaded=True)
    except KeyboardInterrupt:
        print("\n\n✅ Dashboard stopped. Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\n💡 Try:")
        print("   1. Check if port 5001 is already in use")
        print("   2. Make sure Flask is installed: pip3 install flask")
        print("   3. Check for errors in the terminal\n")


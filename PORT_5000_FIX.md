# ✅ 403 Error Fixed!

## The Problem

You were getting a **403 Forbidden** error because **macOS AirPlay Receiver** uses port 5000 by default. When Flask tried to use port 5000, it conflicted with AirPlay, causing the 403 error.

## The Solution

Changed the web dashboard to use **port 5001** instead of port 5000.

## How to Access Now

1. **Start the dashboard:**
   ```bash
   python3 web_dashboard.py
   ```

2. **Open Chrome and go to:**
   ```
   http://localhost:5001
   ```

   Or:
   ```
   http://127.0.0.1:5001
   ```

## ✅ Verified Working

The server now returns **HTTP 200 OK** and the dashboard loads correctly!

## Why Port 5001?

- Port 5000: Used by macOS AirPlay Receiver (system service)
- Port 5001: Available for Flask applications

If you need to use port 5000, you can disable AirPlay Receiver in macOS System Settings:
- System Settings → General → AirDrop & Handoff
- Turn off "AirPlay Receiver"

But port 5001 works perfectly and avoids this conflict!


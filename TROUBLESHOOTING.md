# Troubleshooting Guide

## ❌ ERR_CONNECTION_REFUSED Error

If you see "localhost refused to connect" or "ERR_CONNECTION_REFUSED", the Streamlit server is not running.

### Solution 1: Start the Server

Run this command in your terminal:

```bash
streamlit run streamlit_app.py
```

Or use the convenience script:

```bash
./START_STREAMLIT.sh
```

Or if that doesn't work:

```bash
python3 -m streamlit run streamlit_app.py
```

### Solution 2: Check if Streamlit is Installed

If you get an error saying "streamlit: command not found", install it:

```bash
pip3 install streamlit plotly
```

### Solution 3: Check the Terminal Output

After running the command, you should see:

```
You can now view your Streamlit app in your browser.

Local URL: http://localhost:8501
Network URL: http://192.168.x.x:8501
```

If you see errors, check:
- Are all dependencies installed? (`pip3 install -r requirements.txt`)
- Are there any Python errors in the terminal?
- Is port 8501 already in use?

### Solution 4: Try a Different Port

If port 8501 is busy, Streamlit will automatically try 8502, 8503, etc. Check the terminal output for the correct URL.

Or manually specify a port:

```bash
streamlit run streamlit_app.py --server.port 8502
```

### Solution 5: Check Firewall/Security Settings

On macOS, if you see security warnings:
1. Go to System Settings → Privacy & Security
2. Allow the terminal/python to accept incoming connections

## Common Issues

### "ModuleNotFoundError: No module named 'streamlit'"
**Fix:** `pip3 install streamlit plotly`

### "ModuleNotFoundError: No module named 'plotly'"
**Fix:** `pip3 install plotly`

### "ModuleNotFoundError: No module named 'ccxt'"
**Fix:** `pip3 install ccxt pandas pandas-ta python-dotenv`

### Port Already in Use
**Fix:** Kill the process using the port:
```bash
lsof -ti:8501 | xargs kill -9
```

### Browser Not Opening Automatically
**Fix:** Manually open your browser and go to:
- http://localhost:8501
- Or check the terminal for the exact URL

## Quick Diagnostic Commands

Check if Streamlit is installed:
```bash
python3 -c "import streamlit; print('OK')"
```

Check if all dependencies are installed:
```bash
pip3 list | grep -E "streamlit|plotly|ccxt|pandas"
```

Check what's running on port 8501:
```bash
lsof -ti:8501
```

## Getting Help

1. **Check Terminal Output**: The terminal will show error messages
2. **Check Browser Console**: Press F12 in browser to see JavaScript errors
3. **Verify Installation**: Make sure all packages are installed
4. **Try the Simple Test**: Run `python3 test_bot.py` to verify basic functionality


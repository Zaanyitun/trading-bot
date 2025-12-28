# 🚀 Deployment Guide - Streamlit Community Cloud

## Prerequisites

1. GitHub account (create at https://github.com if you don't have one)
2. Code pushed to a GitHub repository

## Step-by-Step Deployment

### Step 1: Initialize Git Repository (if not already done)

```bash
cd "/Volumes/ExternalSSD/Projects/trading bot"
git init
```

### Step 2: Create .gitignore (if needed)

Make sure sensitive files are not committed:
- `.env` (contains API keys)
- `__pycache__/`
- `*.pyc`

The `.gitignore` file should already exist, but verify it includes:

```
.env
__pycache__/
*.pyc
*.pyo
*.pyd
.Python
```

### Step 3: Stage and Commit Your Files

```bash
git add .
git commit -m "Initial commit: Trading bot with Streamlit dashboard"
```

### Step 4: Create GitHub Repository

1. Go to https://github.com/new
2. Repository name: `trading-bot` (or any name you prefer)
3. Description: "Binance Futures Trading Bot with Streamlit Dashboard"
4. Choose **Public** (required for free Streamlit Cloud)
5. **DO NOT** initialize with README, .gitignore, or license (we already have these)
6. Click "Create repository"

### Step 5: Connect Local Repository to GitHub

After creating the repository, GitHub will show you commands. Use these (replace `YOUR_USERNAME`):

```bash
git remote add origin https://github.com/YOUR_USERNAME/trading-bot.git
git branch -M main
git push -u origin main
```

Or if you prefer SSH:

```bash
git remote add origin git@github.com:YOUR_USERNAME/trading-bot.git
git branch -M main
git push -u origin main
```

### Step 6: Deploy to Streamlit Cloud

1. Go to https://share.streamlit.io/
2. Sign in with your GitHub account
3. Click "New app"
4. Select your repository: `YOUR_USERNAME/trading-bot`
5. Branch: `main`
6. Main file path: `streamlit_app.py`
7. Click "Deploy"

### Step 7: Configure Environment Variables (if needed)

If you want to use API keys later (for live trading):
1. In Streamlit Cloud app settings
2. Go to "Secrets" section
3. Add your `.env` variables:
   ```
   BINANCE_API_KEY=your_key_here
   BINANCE_SECRET_KEY=your_secret_here
   ```

## Important Notes

### ✅ What Works Without API Keys

- All dashboard features
- Real-time market data (public endpoints)
- Strategy signals
- Interactive charts
- Backtesting

### ⚠️ What Requires API Keys

- Live trading (placing actual orders)
- Account balance checks
- Position management

For the dashboard and backtesting, **no API keys are needed**!

## Quick Command Summary

```bash
# 1. Initialize git (if needed)
git init

# 2. Check status
git status

# 3. Add files
git add .

# 4. Commit
git commit -m "Initial commit: Trading bot with Streamlit dashboard"

# 5. Add remote (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/trading-bot.git

# 6. Push to GitHub
git branch -M main
git push -u origin main
```

## Troubleshooting

### "Repository already exists" error
- The remote is already added. Check with: `git remote -v`
- Update with: `git remote set-url origin https://github.com/YOUR_USERNAME/trading-bot.git`

### "Permission denied" error
- Make sure you're logged into GitHub
- Use HTTPS and enter your credentials
- Or set up SSH keys

### "No module named 'streamlit'" in deployment
- Make sure `requirements.txt` includes all dependencies
- Streamlit Cloud will install from requirements.txt automatically

## Files Needed for Deployment

Make sure these files are in your repository:
- ✅ `streamlit_app.py` (main app)
- ✅ `backtest.py` (backtesting engine)
- ✅ `strategies.py` (strategy classes)
- ✅ `config.py` (configuration)
- ✅ `requirements.txt` (dependencies)
- ✅ `README.md` (optional but recommended)
- ❌ `.env` (should NOT be committed - contains secrets)

## After Deployment

Once deployed, your app will be available at:
`https://YOUR_USERNAME-trading-bot.streamlit.app`

You can share this URL with others!


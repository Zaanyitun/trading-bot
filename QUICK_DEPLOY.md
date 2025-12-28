# ⚡ Quick Deployment to Streamlit Cloud

## Step 1: Create GitHub Repository

1. Go to: https://github.com/new
2. Repository name: `trading-bot` (or your preferred name)
3. Make it **Public** (required for free Streamlit Cloud)
4. **DO NOT** check any boxes (no README, no .gitignore, no license)
5. Click "Create repository"

## Step 2: Connect and Push Code

Copy and paste these commands in your terminal (replace `YOUR_USERNAME`):

```bash
cd "/Volumes/ExternalSSD/Projects/trading bot"

# Add all files
git add .

# Commit
git commit -m "Initial commit: Trading bot with Streamlit dashboard"

# Connect to GitHub (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/trading-bot.git

# Set main branch
git branch -M main

# Push to GitHub
git push -u origin main
```

When prompted, enter your GitHub username and password (or personal access token).

## Step 3: Deploy to Streamlit Cloud

1. Go to: https://share.streamlit.io/
2. Sign in with GitHub
3. Click "New app"
4. Repository: Select `YOUR_USERNAME/trading-bot`
5. Branch: `main`
6. Main file path: `streamlit_app.py`
7. Click "Deploy" 🚀

## That's It!

Your app will be live at: `https://YOUR_USERNAME-trading-bot.streamlit.app`

## ⚠️ Important Notes

- **No API keys needed** for the dashboard (uses public market data)
- Your `.env` file is already in `.gitignore` (won't be uploaded)
- All dependencies are in `requirements.txt` (will be installed automatically)


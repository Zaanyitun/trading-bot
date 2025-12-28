#!/bin/bash

echo "============================================================"
echo "Preparing Trading Bot for GitHub Deployment"
echo "============================================================"
echo ""

cd "$(dirname "$0")"

# Check if git is initialized
if [ ! -d .git ]; then
    echo "Initializing git repository..."
    git init
    echo "✓ Git initialized"
else
    echo "✓ Git repository already exists"
fi

# Check .gitignore
if [ ! -f .gitignore ]; then
    echo "Creating .gitignore..."
    cat > .gitignore << 'EOF'
.env
__pycache__/
*.pyc
*.pyo
*.pyd
.Python
*.log
.DS_Store
EOF
    echo "✓ .gitignore created"
else
    echo "✓ .gitignore exists"
fi

# Show status
echo ""
echo "Current git status:"
git status --short | head -20

echo ""
echo "============================================================"
echo "Next steps:"
echo "1. Review files: git status"
echo "2. Add files: git add ."
echo "3. Commit: git commit -m 'Initial commit'"
echo "4. Create repository on GitHub: https://github.com/new"
echo "5. Connect: git remote add origin https://github.com/YOUR_USERNAME/trading-bot.git"
echo "6. Push: git push -u origin main"
echo "============================================================"


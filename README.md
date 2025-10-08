# in project root
echo "# MindSpark — IdeaGen" > README.md
cat > .gitignore <<EOF
# Python
__pycache__/
*.py[cod]
venv/
.env

# OS
.DS_Store
Thumbs.db

# IDEs
.vscode/
.idea/

# Node / build
node_modules/
dist/
build/
EOF

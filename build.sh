#!/bin/bash
set -e

echo "Building RAGents Frontend Package..."

# Clean previous builds
echo "Cleaning previous builds..."
rm -rf dist/
rm -rf src/ragents_frontend/frontend_build

# Check if Vite frontend source exists
if [ ! -d "../ragents-frontend" ]; then
    echo "Error: Vite frontend source not found at ../ragents-frontend"
    echo "Please ensure the ragents-frontend directory exists"
    exit 1
fi

# Build Vite frontend
echo "Building Vite frontend..."
cd ../ragents-frontend

# Install dependencies if needed
if [ ! -d "node_modules" ]; then
    echo "Installing frontend dependencies..."
    npm install
fi

# Build the frontend
echo "Running Vite build..."
npm run build

# Return to package directory
cd ../ragents_frontend

# Copy Vite production build
echo "Copying Vite production build..."
mkdir -p src/ragents_frontend/frontend_build
cp -r ../ragents-frontend/dist/* src/ragents_frontend/frontend_build/

# Build the package
echo "Building Python package..."
uv build

echo "✓ Package built successfully!"
echo "  Files: dist/ragents_frontend-0.1.0-py3-none-any.whl"
echo "         dist/ragents_frontend-0.1.0.tar.gz"
echo ""
echo "To install: uv pip install dist/ragents_frontend-0.1.0-py3-none-any.whl"
echo "To publish to PyPI: uv publish"

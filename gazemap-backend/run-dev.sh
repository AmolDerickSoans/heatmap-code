#!/bin/bash

# Run both GazeMap applications in development mode
# Landing page on port 3000, SaaS on port 3001

echo "Starting GazeMap Development Environment..."
echo "=========================================="
echo ""
echo "Landing Page: http://localhost:3000"
echo "SaaS Dashboard: http://localhost:3001"
echo ""
echo "Press Ctrl+C to stop both applications"
echo ""

# Function to cleanup background processes
cleanup() {
    echo ""
    echo "Stopping applications..."
    kill $LANDING_PID $SAAS_PID 2>/dev/null
    exit 0
}

# Set trap to cleanup on script exit
trap cleanup EXIT INT TERM

# Start landing page in background
echo "Starting landing page..."
cd gazemap-landing
PORT=3000 npm run dev > ../landing.log 2>&1 &
LANDING_PID=$!
cd ..

# Wait a moment for the first app to start
sleep 3

# Start SaaS app in background
echo "Starting SaaS application..."
cd gazemap-saas
PORT=3001 npm run dev > ../saas.log 2>&1 &
SAAS_PID=$!
cd ..

# Wait for both to start
sleep 5

echo ""
echo "Both applications are now running!"
echo "Visit http://localhost:3000 for the landing page"
echo "Click 'Get Started' to access the SaaS dashboard at http://localhost:3001"
echo ""

# Wait for user to stop
wait
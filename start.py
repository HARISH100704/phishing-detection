"""
start.py - Starts both API and Dashboard together
Run: python start.py
"""
import subprocess
import sys
import os
import time
import webbrowser

print("🛡️  Starting AI Phishing Detection System...")
print("")

# Start API
api = subprocess.Popen(
    [sys.executable, "-m", "uvicorn", "src.api.main:app", "--host", "127.0.0.1", "--port", "8000"],
    cwd=os.getcwd()
)
print("✅ API starting at http://127.0.0.1:8000")

# Wait for API to be ready
time.sleep(3)

# Start Dashboard
dashboard = subprocess.Popen(
    [sys.executable, "-m", "streamlit", "run", "dashboard/app.py", "--server.port", "8501", "--server.headless", "true"],
    cwd=os.getcwd()
)
print("✅ Dashboard starting at http://localhost:8501")

time.sleep(3)
webbrowser.open("http://localhost:8501")
print("")
print("🚀 Both services running!")
print("   Dashboard: http://localhost:8501")
print("   API docs:  http://127.0.0.1:8000/docs")
print("")
print("Press Ctrl+C to stop everything")

try:
    api.wait()
except KeyboardInterrupt:
    print("\nStopping...")
    api.terminate()
    dashboard.terminate()
    print("✅ Stopped")

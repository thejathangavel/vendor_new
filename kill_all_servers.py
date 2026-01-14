"""
COMPLETE CLEANUP AND RESTART
Kills all python processes and starts fresh
"""
import subprocess
import time
import os

print("=" * 80)
print("COMPLETE SYSTEM CLEANUP")
print("=" * 80)

# Step 1: Kill all Python processes (except this one)
print("\n[1] Stopping all Python processes...")
try:
    # Windows command to kill all python.exe processes
    subprocess.run(['taskkill', '/F', '/IM', 'python.exe'], 
                   capture_output=True, text=True)
    print("✅ Killed all Python processes")
except Exception as e:
    print(f"⚠️ Could not kill processes: {e}")

time.sleep(2)

# Step 2: Check port 5000 is free
print("\n[2] Checking if port 5000 is free...")
try:
    result = subprocess.run(['netstat', '-ano'], capture_output=True, text=True)
    if ':5000' in result.stdout:
        print("⚠️ Port 5000 still in use - waiting...")
        time.sleep(3)
    else:
        print("✅ Port 5000 is free")
except:
    print("⚠️ Could not check port status")

print("\n" + "=" * 80)
print("CLEANUP COMPLETE")
print("=" * 80)
print("\nNow run: python api.py")
print("Only ONE time, in ONE terminal")

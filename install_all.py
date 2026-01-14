# install_all.py
import subprocess
import sys

print("📦 INSTALLING ALL REQUIRED PACKAGES")
print("=" * 50)

packages = [
    'pymongo',
    'pytesseract',
    'pillow',
    'PyPDF2',
    'pdfplumber',
    'pandas',
    'openpyxl'
]

for package in packages:
    print(f"\nInstalling {package}...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print(f"✅ {package} installed")
    except subprocess.CalledProcessError as e:
        print(f"⚠️ Failed to install {package}: {e}")

print("\n" + "=" * 50)
print("✅ INSTALLATION COMPLETE!")
print("\n📝 Note: Tesseract OCR must be installed separately:")
print("1. Download from: https://github.com/UB-Mannheim/tesseract/wiki")
print("2. Install Tesseract")
print("3. Verify: tesseract --version")
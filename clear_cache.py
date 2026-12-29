import shutil
import os
from pathlib import Path

print("🧹 Starting Chromedriver cache cleanup...")

# This path works for Windows, which you are using.
cache_dir = Path.home() / 'AppData' / 'Local' / 'undetected_chromedriver'

if cache_dir.exists():
    print(f"Found cache directory at: {cache_dir}")
    try:
        shutil.rmtree(cache_dir)
        print("✅ Successfully cleared the chromedriver cache.")
    except Exception as e:
        print(f"❌ Failed to delete cache. Error: {e}")
        print("   Please try deleting the folder manually.")
else:
    print("Cache directory not found. No action needed.")
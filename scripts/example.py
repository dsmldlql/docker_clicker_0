#!/usr/bin/env python3
"""
Example Python script.
Run with: python3 example.py
"""

import subprocess
import time

# Example: Open a website in Chrome
subprocess.run([
    'google-chrome',
    'https://www.google.com',
    '--new-window'
])

print("Chrome opened!")
time.sleep(2)

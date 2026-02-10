#!/usr/bin/env python3
"""
Generate a QR code for the press conference generator.

Usage:
    python scripts/generate_qr_code.py [url]
"""

import sys

try:
    import qrcode
except ImportError:
    print("Installing qrcode library...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "qrcode[pil]"])
    import qrcode

def generate_qr(url, filename="press_conference_qr.png"):
    """Generate a QR code for the given URL."""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(url)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    img.save(filename)
    print(f"✓ QR code saved to: {filename}")
    print(f"  URL: {url}")
    print(f"\nScan this QR code with a phone camera to access the app!")

if __name__ == '__main__':
    url = sys.argv[1] if len(sys.argv) > 1 else "http://random-quotes-app-1769191826.s3-website-us-east-1.amazonaws.com"
    generate_qr(url)

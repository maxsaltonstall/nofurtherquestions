#!/usr/bin/env python3
"""
Import Datadog Dashboard via API

Prerequisites:
1. Set environment variables:
   export DD_API_KEY="your-api-key"
   export DD_APP_KEY="your-app-key"

2. Install requests library:
   pip install requests

Usage:
   python import_dashboard.py
"""

import os
import json
import requests
import sys

# Datadog API configuration
DD_SITE = "us5.datadoghq.com"  # Change if using different site
DD_API_KEY = os.environ.get("DD_API_KEY")
DD_APP_KEY = os.environ.get("DD_APP_KEY")

if not DD_API_KEY or not DD_APP_KEY:
    print("❌ Error: Missing Datadog credentials")
    print("\nPlease set environment variables:")
    print("  export DD_API_KEY='your-api-key'")
    print("  export DD_APP_KEY='your-app-key'")
    print("\nTo get your keys:")
    print("  1. Go to https://us5.datadoghq.com/organization-settings/api-keys")
    print("  2. Copy your API Key")
    print("  3. Go to https://us5.datadoghq.com/organization-settings/application-keys")
    print("  4. Create/copy an Application Key")
    sys.exit(1)

# Load dashboard JSON
print("📊 Loading dashboard configuration...")
with open("datadog-dashboard.json", "r") as f:
    dashboard_config = json.load(f)

# Datadog API endpoint
url = f"https://api.{DD_SITE}/api/v1/dashboard"

headers = {
    "Content-Type": "application/json",
    "DD-API-KEY": DD_API_KEY,
    "DD-APPLICATION-KEY": DD_APP_KEY
}

print(f"🚀 Importing dashboard to Datadog ({DD_SITE})...")

# Create dashboard
response = requests.post(url, headers=headers, json=dashboard_config)

if response.status_code == 200:
    dashboard_data = response.json()
    dashboard_id = dashboard_data.get("id")
    dashboard_url = dashboard_data.get("url")

    print("✅ Dashboard imported successfully!")
    print(f"\n📈 Dashboard URL: https://{DD_SITE}{dashboard_url}")
    print(f"🆔 Dashboard ID: {dashboard_id}")
else:
    print(f"❌ Error importing dashboard: {response.status_code}")
    print(f"Response: {response.text}")
    sys.exit(1)

#!/bin/bash
# Import Datadog Dashboard
# Make sure DD_API_KEY and DD_APP_KEY are exported first

set -e

if [ -z "$DD_API_KEY" ] || [ -z "$DD_APP_KEY" ]; then
    echo "❌ Error: DD_API_KEY or DD_APP_KEY not set"
    echo ""
    echo "Please run:"
    echo "  export DD_API_KEY=\"your-api-key\""
    echo "  export DD_APP_KEY=\"your-app-key\""
    exit 1
fi

echo "📊 Importing dashboard to Datadog..."

RESPONSE=$(curl -s -X POST "https://api.us5.datadoghq.com/api/v1/dashboard" \
  -H "Content-Type: application/json" \
  -H "DD-API-KEY: ${DD_API_KEY}" \
  -H "DD-APPLICATION-KEY: ${DD_APP_KEY}" \
  -d @datadog-dashboard.json)

# Check for errors
if echo "$RESPONSE" | grep -q '"errors"'; then
    echo "❌ Error importing dashboard:"
    echo "$RESPONSE" | jq .
    exit 1
fi

# Extract dashboard URL
DASHBOARD_ID=$(echo "$RESPONSE" | jq -r '.id')
DASHBOARD_URL=$(echo "$RESPONSE" | jq -r '.url')

echo ""
echo "✅ Dashboard imported successfully!"
echo ""
echo "📈 Dashboard URL: https://us5.datadoghq.com${DASHBOARD_URL}"
echo "🆔 Dashboard ID: ${DASHBOARD_ID}"

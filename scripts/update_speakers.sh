#!/bin/bash
# Script to update speakers in DynamoDB
# Fixes typos and adds new tech-industry jobs

PROFILE="account-admin-148203325623"

echo "=== Fixing typos ==="

# Find and delete the typo entry "Product Makreting Manager"
echo "Deleting duplicate with typo: Product Makreting Manager"
ITEM_ID=$(aws dynamodb scan --table-name Speakers --profile $PROFILE \
  --filter-expression "contains(#name, :val)" \
  --expression-attribute-names '{"#name":"name"}' \
  --expression-attribute-values '{":val":{"S":"Product Makreting Manager"}}' \
  --output json | python3 -c "import json, sys; items = json.load(sys.stdin)['Items']; print(items[0]['id']['S'] if items else '')")

if [ ! -z "$ITEM_ID" ]; then
  aws dynamodb delete-item --table-name Speakers --profile $PROFILE \
    --key "{\"id\":{\"S\":\"$ITEM_ID\"}}"
  echo "✓ Deleted typo entry"
fi

# Update "Pastor, Ministor or Rabbi" to "Pastor, Minister or Rabbi"
echo "Fixing: Pastor, Ministor or Rabbi → Pastor, Minister or Rabbi"
ITEM_ID=$(aws dynamodb scan --table-name Speakers --profile $PROFILE \
  --filter-expression "contains(#name, :val)" \
  --expression-attribute-names '{"#name":"name"}' \
  --expression-attribute-values '{":val":{"S":"Pastor, Ministor"}}' \
  --output json | python3 -c "import json, sys; items = json.load(sys.stdin)['Items']; print(items[0]['id']['S'] if items else '')")

if [ ! -z "$ITEM_ID" ]; then
  aws dynamodb update-item --table-name Speakers --profile $PROFILE \
    --key "{\"id\":{\"S\":\"$ITEM_ID\"}}" \
    --update-expression "SET #name = :newname" \
    --expression-attribute-names '{"#name":"name"}' \
    --expression-attribute-values '{":newname":{"S":"Pastor, Minister or Rabbi"}}'
  echo "✓ Fixed typo"
fi

# Update "Retired automative worker" to "Retired automotive worker"
echo "Fixing: Retired automative worker → Retired automotive worker"
ITEM_ID=$(aws dynamodb scan --table-name Speakers --profile $PROFILE \
  --filter-expression "contains(#name, :val)" \
  --expression-attribute-names '{"#name":"name"}' \
  --expression-attribute-values '{":val":{"S":"automative"}}' \
  --output json | python3 -c "import json, sys; items = json.load(sys.stdin)['Items']; print(items[0]['id']['S'] if items else '')")

if [ ! -z "$ITEM_ID" ]; then
  aws dynamodb update-item --table-name Speakers --profile $PROFILE \
    --key "{\"id\":{\"S\":\"$ITEM_ID\"}}" \
    --update-expression "SET #name = :newname" \
    --expression-attribute-names '{"#name":"name"}' \
    --expression-attribute-values '{":newname":{"S":"Retired automotive worker"}}'
  echo "✓ Fixed typo"
fi

echo ""
echo "=== Adding new tech-industry jobs ==="

# Array of new tech-industry speaker titles
NEW_SPEAKERS=(
  "Software Engineer"
  "DevOps Engineer"
  "UX Researcher"
  "Data Analyst"
  "Technical Writer"
  "Scrum Master"
  "QA Tester"
  "Solutions Architect"
  "Business Analyst"
  "IT Support Specialist"
  "Database Administrator"
  "Frontend Developer"
  "Backend Developer"
  "Full Stack Developer"
  "Site Reliability Engineer"
  "Cloud Engineer"
  "Security Analyst"
  "Network Administrator"
  "System Administrator"
  "Release Manager"
  "Technical Recruiter"
  "Engineering Manager"
  "Product Owner"
  "UI Designer"
  "Content Strategist"
  "SEO Specialist"
  "Growth Hacker"
  "Customer Success Manager"
  "Sales Engineer"
  "Technical Account Manager"
  "Integration Specialist"
  "Platform Engineer"
  "Mobile Developer"
  "API Developer"
  "Machine Learning Engineer"
)

for SPEAKER in "${NEW_SPEAKERS[@]}"; do
  UUID=$(uuidgen | tr '[:upper:]' '[:lower:]')
  aws dynamodb put-item --table-name Speakers --profile $PROFILE \
    --item "{\"id\":{\"S\":\"$UUID\"},\"name\":{\"S\":\"$SPEAKER\"}}"
  echo "✓ Added: $SPEAKER"
done

echo ""
echo "=== Update complete ==="
echo "Fixed 3 typos and added ${#NEW_SPEAKERS[@]} new tech-industry jobs"

#!/bin/bash
# Setup custom domain for Press Conference Generator
# This script creates a CloudFront distribution with SSL for a custom domain

set -e

# Configuration
SUBDOMAIN="$1"
S3_BUCKET="random-quotes-app-1769191826"
REGION="us-east-1"
PROFILE="account-admin-148203325623"

if [ -z "$SUBDOMAIN" ]; then
    echo "Usage: ./setup_custom_domain.sh <subdomain>"
    echo "Example: ./setup_custom_domain.sh pressconf.maxsaltonstall.com"
    exit 1
fi

echo "=========================================="
echo "Custom Domain Setup"
echo "=========================================="
echo "Domain: $SUBDOMAIN"
echo "S3 Bucket: $S3_BUCKET"
echo ""

# Step 1: Request SSL Certificate in us-east-1 (required for CloudFront)
echo "Step 1: Requesting SSL certificate..."
echo "NOTE: You'll need to validate this certificate via email or DNS"

CERT_ARN=$(aws acm request-certificate \
    --domain-name "$SUBDOMAIN" \
    --validation-method DNS \
    --region us-east-1 \
    --profile "$PROFILE" \
    --query 'CertificateArn' \
    --output text)

echo "✓ Certificate requested: $CERT_ARN"
echo ""

# Get DNS validation records
echo "Step 2: Getting DNS validation records..."
sleep 5  # Wait for AWS to prepare validation info

VALIDATION_INFO=$(aws acm describe-certificate \
    --certificate-arn "$CERT_ARN" \
    --region us-east-1 \
    --profile "$PROFILE" \
    --query 'Certificate.DomainValidationOptions[0].ResourceRecord' \
    --output json)

VALIDATION_NAME=$(echo "$VALIDATION_INFO" | jq -r '.Name')
VALIDATION_VALUE=$(echo "$VALIDATION_INFO" | jq -r '.Value')

echo "=========================================="
echo "ACTION REQUIRED: DNS Validation"
echo "=========================================="
echo ""
echo "Go to Squarespace DNS settings and add a CNAME record:"
echo ""
echo "  Type: CNAME"
echo "  Host: ${VALIDATION_NAME%.maxsaltonstall.com.}"
echo "  Points to: $VALIDATION_VALUE"
echo "  TTL: 3600 (or Auto)"
echo ""
echo "This validates that you own the domain."
echo ""
echo "Press ENTER after you've added the DNS record..."
read

# Wait for certificate validation
echo "Waiting for certificate validation..."
echo "(This can take 5-30 minutes depending on DNS propagation)"

aws acm wait certificate-validated \
    --certificate-arn "$CERT_ARN" \
    --region us-east-1 \
    --profile "$PROFILE" || {
        echo "Certificate validation timed out. Check your DNS settings."
        echo "You can check status with:"
        echo "  aws acm describe-certificate --certificate-arn $CERT_ARN --region us-east-1 --profile $PROFILE"
        exit 1
    }

echo "✓ Certificate validated!"
echo ""

# Step 3: Create CloudFront distribution configuration
echo "Step 3: Creating CloudFront distribution..."

cat > /tmp/cloudfront-config.json <<EOF
{
    "CallerReference": "press-conf-$(date +%s)",
    "Comment": "Press Conference Generator - $SUBDOMAIN",
    "Aliases": {
        "Quantity": 1,
        "Items": ["$SUBDOMAIN"]
    },
    "DefaultRootObject": "index.html",
    "Origins": {
        "Quantity": 1,
        "Items": [
            {
                "Id": "S3-$S3_BUCKET",
                "DomainName": "$S3_BUCKET.s3-website-$REGION.amazonaws.com",
                "CustomOriginConfig": {
                    "HTTPPort": 80,
                    "HTTPSPort": 443,
                    "OriginProtocolPolicy": "http-only"
                }
            }
        ]
    },
    "DefaultCacheBehavior": {
        "TargetOriginId": "S3-$S3_BUCKET",
        "ViewerProtocolPolicy": "redirect-to-https",
        "AllowedMethods": {
            "Quantity": 2,
            "Items": ["GET", "HEAD"],
            "CachedMethods": {
                "Quantity": 2,
                "Items": ["GET", "HEAD"]
            }
        },
        "Compress": true,
        "ForwardedValues": {
            "QueryString": false,
            "Cookies": {
                "Forward": "none"
            }
        },
        "MinTTL": 0,
        "DefaultTTL": 86400,
        "MaxTTL": 31536000,
        "TrustedSigners": {
            "Enabled": false,
            "Quantity": 0
        }
    },
    "ViewerCertificate": {
        "ACMCertificateArn": "$CERT_ARN",
        "SSLSupportMethod": "sni-only",
        "MinimumProtocolVersion": "TLSv1.2_2021"
    },
    "Enabled": true,
    "PriceClass": "PriceClass_100"
}
EOF

DISTRIBUTION_ID=$(aws cloudfront create-distribution \
    --distribution-config file:///tmp/cloudfront-config.json \
    --profile "$PROFILE" \
    --query 'Distribution.Id' \
    --output text)

CLOUDFRONT_DOMAIN=$(aws cloudfront get-distribution \
    --id "$DISTRIBUTION_ID" \
    --profile "$PROFILE" \
    --query 'Distribution.DomainName' \
    --output text)

echo "✓ CloudFront distribution created!"
echo "  Distribution ID: $DISTRIBUTION_ID"
echo "  CloudFront Domain: $CLOUDFRONT_DOMAIN"
echo ""

# Clean up temp file
rm /tmp/cloudfront-config.json

echo "=========================================="
echo "FINAL STEP: Add CNAME in Squarespace"
echo "=========================================="
echo ""
echo "Go to Squarespace DNS settings and add:"
echo ""
echo "  Type: CNAME"
echo "  Host: ${SUBDOMAIN%.maxsaltonstall.com}"
echo "  Points to: $CLOUDFRONT_DOMAIN"
echo "  TTL: 3600 (or Auto)"
echo ""
echo "After DNS propagates (5-30 minutes), your site will be available at:"
echo "  https://$SUBDOMAIN"
echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="

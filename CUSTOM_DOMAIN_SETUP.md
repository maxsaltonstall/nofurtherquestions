# Custom Domain Setup Guide
## Setting up pressconf.maxsaltonstall.com (or your chosen subdomain)

### Prerequisites
- Domain: maxsaltonstall.com (managed by Squarespace)
- AWS Account with access
- Subdomain choice (e.g., pressconf, game, conference)

---

## Manual Setup Steps

### Step 1: Request SSL Certificate (AWS Certificate Manager)

1. Go to AWS Console → Certificate Manager (us-east-1 region - REQUIRED for CloudFront)
2. Click "Request a certificate"
3. Choose "Request a public certificate"
4. Enter domain name: `pressconf.maxsaltonstall.com` (or your chosen subdomain)
5. Validation method: **DNS validation**
6. Click "Request"

### Step 2: Validate Domain Ownership (Squarespace DNS)

1. In AWS Certificate Manager, click on your new certificate
2. You'll see a CNAME record for validation:
   - **Name**: Something like `_abc123.pressconf.maxsaltonstall.com`
   - **Value**: Something like `_xyz456.acm-validations.aws.`

3. Go to Squarespace:
   - Settings → Domains → DNS Settings
   - Click "Add Record"
   - **Type**: CNAME
   - **Host**: The part before `.maxsaltonstall.com` (e.g., `_abc123.pressconf`)
   - **Data/Points To**: The validation value from AWS
   - **TTL**: 3600 or Auto
   - Click "Save"

4. Wait 5-30 minutes for AWS to validate (refresh the certificate page)
5. Status will change to "Issued" ✓

### Step 3: Create CloudFront Distribution

1. Go to AWS Console → CloudFront
2. Click "Create Distribution"
3. Configure:

**Origin Settings:**
   - **Origin Domain**: `random-quotes-app-1769191826.s3-website-us-east-1.amazonaws.com`
   - **Protocol**: HTTP only
   - **Name**: S3-press-conference

**Default Cache Behavior:**
   - **Viewer Protocol Policy**: Redirect HTTP to HTTPS
   - **Allowed HTTP Methods**: GET, HEAD
   - **Cache Policy**: CachingOptimized (or create custom with 1 day TTL)

**Settings:**
   - **Alternate domain names (CNAME)**: `pressconf.maxsaltonstall.com`
   - **Custom SSL Certificate**: Choose the certificate you just created
   - **Default Root Object**: `index.html`

4. Click "Create Distribution"
5. Wait 5-10 minutes for deployment (Status: "Enabled")
6. Note your **CloudFront domain name** (e.g., `d1234567890abc.cloudfront.net`)

### Step 4: Point Subdomain to CloudFront (Squarespace DNS)

1. Go back to Squarespace DNS Settings
2. Click "Add Record"
3. Configure:
   - **Type**: CNAME
   - **Host**: `pressconf` (or your chosen subdomain name)
   - **Data/Points To**: Your CloudFront domain (e.g., `d1234567890abc.cloudfront.net`)
   - **TTL**: 3600 or Auto
4. Click "Save"

### Step 5: Wait for DNS Propagation

- DNS changes can take 5 minutes to 48 hours (usually 10-30 minutes)
- Test by visiting: `https://pressconf.maxsaltonstall.com`

---

## Verification Checklist

✅ SSL certificate shows "Issued" in AWS Certificate Manager
✅ CloudFront distribution status is "Enabled"
✅ Two CNAME records added in Squarespace:
   - Validation record (starts with `_`)
   - Subdomain pointing to CloudFront
✅ Website loads at `https://pressconf.maxsaltonstall.com`

---

## Troubleshooting

**Certificate stuck on "Pending validation"**
- Check that the CNAME validation record is correct in Squarespace
- Wait up to 30 minutes for DNS propagation
- Try using `dig` to verify: `dig _abc123.pressconf.maxsaltonstall.com CNAME`

**"This site can't be reached"**
- DNS hasn't propagated yet, wait 10-30 more minutes
- Verify CNAME record in Squarespace points to CloudFront domain
- Check CloudFront distribution is "Enabled" and deployed

**Certificate error / Not secure**
- Ensure you selected your custom SSL certificate in CloudFront settings
- Check that the certificate covers your exact subdomain name
- Wait a few more minutes for CloudFront to apply the certificate

**404 or Access Denied**
- Check CloudFront origin domain is correct (S3 website endpoint, not S3 bucket)
- Verify Default Root Object is set to `index.html`

---

## Quick DNS Check Commands

```bash
# Check if CNAME is set
dig pressconf.maxsaltonstall.com

# Check SSL certificate
curl -I https://pressconf.maxsaltonstall.com

# Check CloudFront is serving content
curl https://pressconf.maxsaltonstall.com
```

---

## Cost

- SSL Certificate: **FREE** (AWS Certificate Manager)
- CloudFront:
  - 1 TB data transfer/month: FREE (first 12 months)
  - After free tier: ~$1-2/month for typical usage
- Domain: Already owned ($0 additional)

**Total: $0-2/month**

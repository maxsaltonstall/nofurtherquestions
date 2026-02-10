# AWS Random Quote Web App

A serverless web application that displays random inspirational quotes. Built with AWS Lambda, API Gateway, DynamoDB, and S3.

## 🔍 Observability with Datadog

This application is fully instrumented with Datadog for complete observability:

- **Backend Monitoring**: Lambda APM, custom metrics, distributed tracing
- **Frontend Monitoring**: Real User Monitoring (RUM), session replay, error tracking
- **Full-Stack Visibility**: Correlated traces from browser → API Gateway → Lambda → DynamoDB

**📖 See [DATADOG_SETUP.md](DATADOG_SETUP.md) for complete Datadog configuration instructions.**

## Architecture

- **Frontend**: Static HTML/CSS/JavaScript with Datadog RUM
- **Backend**: Python Lambda function with Datadog APM
- **Database**: DynamoDB
- **API**: API Gateway REST API
- **Deployment**: AWS SAM (Serverless Application Model)
- **Observability**: Datadog (APM, Logs, Metrics, RUM)

## Prerequisites

Before you begin, ensure you have the following installed:

1. **AWS CLI** - [Installation Guide](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html)
2. **AWS SAM CLI** - [Installation Guide](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html)
3. **Python 3.11** - [Download Python](https://www.python.org/downloads/)
4. **AWS Account** with configured credentials

## AWS Credentials Setup

Configure your AWS credentials if you haven't already:

```bash
aws configure
```

You'll need to provide:
- AWS Access Key ID
- AWS Secret Access Key
- Default region (e.g., `us-east-1`)
- Default output format (e.g., `json`)

## Deployment Steps

### Step 1: Deploy Backend Infrastructure

Build and deploy the SAM application:

```bash
# Build the application
sam build

# Deploy with guided prompts (first time)
sam deploy --guided
```

During the guided deployment, you'll be prompted for:
- **Stack Name**: `random-quote-app` (or your preferred name)
- **AWS Region**: Your preferred region (e.g., `us-east-1`)
- **Parameter DatadogApiKey**: Your Datadog API key (get from [Datadog](https://app.datadoghq.com/organization-settings/api-keys))
- **Parameter DatadogSite**: Your Datadog site (e.g., `datadoghq.com`, `datadoghq.eu`)
- **Confirm changes before deploy**: Y
- **Allow SAM CLI IAM role creation**: Y
- **Save arguments to configuration file**: Y

**Note**: You need a [Datadog account](https://www.datadoghq.com/) for monitoring. See [DATADOG_SETUP.md](DATADOG_SETUP.md) for details.

The deployment will create:
- DynamoDB table named "Quotes"
- Lambda function to fetch random quotes
- API Gateway REST API

After deployment, note the **ApiUrl** from the outputs - you'll need this later.

### Step 2: Seed the Database

Populate the database with initial quotes:

```bash
python3 scripts/seed_data.py
```

This will add 15 inspirational quotes to your DynamoDB table.

### Step 3: Update Frontend Configuration

1. Open `frontend/app.js` in your text editor
2. Find the line:
   ```javascript
   const API_URL = 'YOUR_API_GATEWAY_URL_HERE';
   ```
3. Replace `YOUR_API_GATEWAY_URL_HERE` with the **ApiUrl** from Step 1
4. Save the file

Example:
```javascript
const API_URL = 'https://abc123.execute-api.us-east-1.amazonaws.com/Prod/quote';
```

### Step 4: Deploy Frontend

#### Option A: S3 Static Website (Simple)

```bash
# Create an S3 bucket (replace 'unique-name' with your own unique identifier)
aws s3 mb s3://random-quotes-app-unique-name

# Enable static website hosting
aws s3 website s3://random-quotes-app-unique-name \
  --index-document index.html

# Upload frontend files
aws s3 sync frontend/ s3://random-quotes-app-unique-name \
  --acl public-read

# Make bucket publicly readable
aws s3api put-bucket-policy \
  --bucket random-quotes-app-unique-name \
  --policy '{
    "Version": "2012-10-17",
    "Statement": [{
      "Sid": "PublicReadGetObject",
      "Effect": "Allow",
      "Principal": "*",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::random-quotes-app-unique-name/*"
    }]
  }'
```

Your website will be available at:
```
http://random-quotes-app-unique-name.s3-website-[region].amazonaws.com
```

#### Option B: S3 + CloudFront (HTTPS - Recommended)

For HTTPS support and better performance:

1. Create S3 bucket and upload files (same as Option A, but skip `--acl public-read`)
2. Create a CloudFront distribution pointing to your S3 bucket
3. Access via the CloudFront domain

Refer to [AWS CloudFront Documentation](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/GettingStarted.SimpleDistribution.html) for detailed steps.

## Testing

### Test Lambda Function Locally

```bash
sam local invoke GetRandomQuoteFunction
```

### Test API Endpoint

```bash
curl [YOUR_API_URL]
```

Expected response:
```json
{
  "id": "uuid-here",
  "text": "Your quote text here",
  "author": "Author Name"
}
```

### Test Frontend Locally

Simply open `frontend/index.html` in your browser after updating the API URL.

### Test Mobile Responsiveness

Open your deployed website and test in:
- Browser developer tools (F12) - Mobile device emulation
- Actual mobile devices

## Project Structure

```
.
├── template.yaml              # SAM template (infrastructure as code)
├── src/
│   └── lambda_function.py     # Lambda function code
├── frontend/
│   ├── index.html             # Main HTML page
│   ├── style.css              # Styling
│   └── app.js                 # JavaScript logic
├── scripts/
│   └── seed_data.py           # Database seeding script
└── README.md                  # This file
```

## Cost Estimate

### With AWS Free Tier (First 12 Months)
- **DynamoDB**: 25 GB storage - FREE
- **Lambda**: 1M requests/month - FREE
- **API Gateway**: 1M API calls/month - FREE
- **S3**: 5 GB storage, 20k GET requests - FREE
- **CloudFront**: 1 TB transfer/month - FREE

### After Free Tier
For low traffic (< 10k requests/month): **~$1-5/month**

## Updating the Application

### Update Lambda Function

1. Modify `src/lambda_function.py`
2. Run:
   ```bash
   sam build
   sam deploy
   ```

### Update Frontend

```bash
aws s3 sync frontend/ s3://your-bucket-name
```

### Add More Quotes

You can add quotes directly via the AWS Console or by modifying `scripts/seed_data.py` and running it again.

## Cleanup

To delete all AWS resources created by this app:

```bash
# Delete the SAM stack
sam delete

# Delete S3 bucket and contents
aws s3 rb s3://your-bucket-name --force
```

## Troubleshooting

### CORS Errors
- Ensure the API URL in `frontend/app.js` is correct
- Verify CORS headers are set in the Lambda function

### "No quotes found" Error
- Run the seed script: `python3 scripts/seed_data.py`
- Check DynamoDB table in AWS Console

### Lambda Function Errors
- Check CloudWatch Logs in AWS Console
- Verify IAM permissions in the SAM template

### S3 Access Denied
- Verify bucket policy allows public read access
- Ensure `--acl public-read` was used during upload

## Enhancements

Future improvements you could add:
- User authentication (AWS Cognito)
- Ability to submit new quotes
- Quote categories/tags
- Favorites and sharing
- Rate limiting
- Search functionality
- Admin dashboard

## Resources

- [AWS SAM Documentation](https://docs.aws.amazon.com/serverless-application-model/)
- [AWS Lambda Documentation](https://docs.aws.amazon.com/lambda/)
- [DynamoDB Documentation](https://docs.aws.amazon.com/dynamodb/)
- [API Gateway Documentation](https://docs.aws.amazon.com/apigateway/)

## License

This project is open source and available for personal and educational use.

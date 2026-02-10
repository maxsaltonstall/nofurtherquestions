# Datadog Setup Guide

This guide explains how to configure and deploy the Random Quote App with Datadog observability.

## What You'll Get

### Backend Monitoring (Lambda)
- **APM Traces**: Full request traces through Lambda and DynamoDB
- **Custom Metrics**:
  - `quotes.count` - Number of quotes in the database
  - `quotes.retrieved` - Successful quote retrievals (tagged by author)
  - `quotes.not_found` - When no quotes exist
  - `quotes.error` - Lambda errors (tagged by error type)
- **Logs**: Lambda logs with trace correlation
- **Enhanced Lambda Metrics**: Cold starts, duration, memory usage, etc.

### Frontend Monitoring (RUM)
- **Real User Monitoring**: Page loads, user sessions, browser performance
- **Custom Actions**:
  - `page_loaded` - Page load events
  - `quote_fetched` - API call success with duration
  - `quote_displayed` - Quote display events
  - `quote_fetch_failed` - API errors
- **Session Replay**: Watch user sessions (20% sample rate)
- **Error Tracking**: Frontend JavaScript errors
- **Performance Metrics**: Core Web Vitals, resource timing

## Prerequisites

1. **Datadog Account** - Sign up at [datadoghq.com](https://www.datadoghq.com/)
2. **Datadog API Key** - Get from: Organization Settings → API Keys
3. **Datadog RUM Application**:
   - Navigate to: UX Monitoring → RUM Applications
   - Click "New Application"
   - Choose "JS" as the application type
   - Name it "random-quote-app-frontend"
   - Save the **Application ID** and **Client Token**

## Step 1: Configure Backend (Lambda)

### Get Your Datadog API Key

1. Log into Datadog
2. Go to: Organization Settings → API Keys
3. Create a new API key or copy an existing one
4. Note your Datadog site (e.g., `datadoghq.com`, `datadoghq.eu`, `us3.datadoghq.com`)

### Deploy with SAM

When you run `sam deploy --guided`, you'll be prompted for:

```bash
Parameter DatadogApiKey []: <paste your Datadog API key>
Parameter DatadogSite [datadoghq.com]: <your Datadog site or press Enter>
```

Or deploy non-interactively:

```bash
sam build
sam deploy \
  --parameter-overrides \
    DatadogApiKey=YOUR_API_KEY \
    DatadogSite=datadoghq.com
```

### Verify Lambda Instrumentation

After deployment:

1. Test your API:
   ```bash
   curl [YOUR_API_URL]
   ```

2. Check Datadog:
   - **APM**: Navigate to APM → Services → Look for "random-quote-app"
   - **Metrics**: Navigate to Metrics Explorer → Search for "quotes.count"
   - **Logs**: Navigate to Logs → Search for `service:random-quote-app`

## Step 2: Configure Frontend (RUM)

### Create RUM Application

If you haven't already:

1. In Datadog, go to: **UX Monitoring → RUM Applications**
2. Click **New Application**
3. Application type: **JS**
4. Application name: **random-quote-app-frontend**
5. Click **Create New RUM Application**
6. Copy the **Application ID** and **Client Token**

### Update Frontend Configuration

Edit `frontend/index.html` and replace these values:

```javascript
window.DD_RUM_CONFIG = {
    applicationId: 'YOUR_DD_APPLICATION_ID',  // ← Replace this
    clientToken: 'YOUR_DD_CLIENT_TOKEN',      // ← Replace this
    site: 'datadoghq.com',                     // ← Update if different
    // ... rest stays the same
};
```

Example:
```javascript
window.DD_RUM_CONFIG = {
    applicationId: 'abc123-def456-ghi789',
    clientToken: 'pub1234567890abcdefghijklmnopqrst',
    site: 'datadoghq.com',
    service: 'random-quote-app-frontend',
    env: 'prod',
    version: '1.0.0',
    sessionSampleRate: 100,
    sessionReplaySampleRate: 20,
    trackUserInteractions: true,
    trackResources: true,
    trackLongTasks: true,
    defaultPrivacyLevel: 'mask-user-input'
};
```

### Deploy Updated Frontend

```bash
aws s3 sync frontend/ s3://your-bucket-name
```

### Verify RUM

1. Open your website in a browser
2. Click "Get New Quote" a few times
3. In Datadog, go to: **UX Monitoring → RUM Applications → random-quote-app-frontend**
4. You should see:
   - Sessions
   - Page views
   - Custom actions (quote_fetched, quote_displayed)
   - API call performance

## Step 3: Explore Your Data

### Lambda Dashboards

**APM Service Page:**
- Go to: APM → Services → random-quote-app
- View: Request rate, latency, error rate
- Click on traces to see full request flow through Lambda and DynamoDB

**Custom Metrics Dashboard:**

Create a dashboard with these widgets:

1. **Quote Retrieval Rate**:
   - Metric: `quotes.retrieved`
   - Aggregation: Sum
   - Group by: `author`

2. **Database Quote Count**:
   - Metric: `quotes.count`
   - Visualization: Query value

3. **Error Rate**:
   - Metric: `quotes.error`
   - Aggregation: Sum
   - Group by: `error_type`

### Frontend Dashboards

**RUM Overview:**
- Go to: UX Monitoring → Performance Summary
- View: Page load times, Core Web Vitals, user sessions

**Custom Actions Funnel:**
1. page_loaded
2. quote_fetched
3. quote_displayed

**Error Analysis:**
- Go to: UX Monitoring → Errors
- Filter by: service:random-quote-app-frontend

### Correlate Backend + Frontend

**Full-Stack Traces:**
1. In RUM, click on a session
2. Click on an API request to the Lambda endpoint
3. Click "View Trace" to see the backend Lambda trace
4. See the entire request flow from browser → API Gateway → Lambda → DynamoDB

## Environment Configuration

The application uses these Datadog settings:

### Backend (Lambda)
```yaml
DD_SERVICE: random-quote-app
DD_ENV: prod
DD_VERSION: 1.0.0
DD_TRACE_ENABLED: true
DD_LOGS_INJECTION: true
DD_SERVERLESS_LOGS_ENABLED: true
DD_CAPTURE_LAMBDA_PAYLOAD: true
```

### Frontend (RUM)
```javascript
service: random-quote-app-frontend
env: prod
version: 1.0.0
sessionSampleRate: 100        // 100% of sessions tracked
sessionReplaySampleRate: 20   // 20% of sessions recorded
```

## Custom Metrics Reference

### Lambda Metrics

| Metric Name | Type | Tags | Description |
|-------------|------|------|-------------|
| `quotes.count` | Gauge | `table`, `service` | Total quotes in database |
| `quotes.retrieved` | Count | `author`, `service` | Successful quote fetches |
| `quotes.not_found` | Count | `service` | No quotes in database |
| `quotes.error` | Count | `error_type`, `service` | Lambda errors |

### RUM Custom Actions

| Action Name | Context | Description |
|-------------|---------|-------------|
| `page_loaded` | `api_configured` | Initial page load |
| `quote_fetched` | `status`, `duration_ms`, `author` | API call success |
| `quote_displayed` | `author`, `quote_length` | Quote rendered |
| `quote_fetch_failed` | `error_message`, `duration_ms` | API call failure |

## Troubleshooting

### No Data in Datadog

**Lambda not sending data:**
1. Check CloudWatch logs for Datadog errors
2. Verify API key is correct: `aws lambda get-function-configuration --function-name [FUNCTION_NAME]`
3. Check the Datadog Lambda Layer is attached
4. Ensure Lambda has internet access (for VPC Lambdas)

**RUM not working:**
1. Check browser console for errors
2. Verify Application ID and Client Token are correct
3. Check that the RUM SDK loads: Look for `datadog-rum.js` in Network tab
4. Ensure `window.DD_RUM` exists in browser console

### High Costs

**Reduce Lambda telemetry:**
- Set `DD_TRACE_ENABLED: false` to disable APM
- Set `DD_CAPTURE_LAMBDA_PAYLOAD: false` to reduce trace size

**Reduce RUM costs:**
- Lower `sessionSampleRate` to 10-50%
- Lower `sessionReplaySampleRate` to 0-10%
- Set `trackUserInteractions: false` if not needed

### Data Not Appearing in APM

If you see logs but no APM traces:
1. Check that `DD_TRACE_ENABLED: true`
2. Verify the handler is set to `datadog_lambda.handler.handler`
3. Ensure `DD_LAMBDA_HANDLER` points to your actual handler

## Advanced Configuration

### Multiple Environments

Update `samconfig.toml` for different environments:

```toml
[dev.deploy.parameters]
parameter_overrides = "DatadogApiKey=xxx DatadogSite=datadoghq.com"

[prod.deploy.parameters]
parameter_overrides = "DatadogApiKey=yyy DatadogSite=datadoghq.com"
```

Deploy:
```bash
sam deploy --config-env dev
sam deploy --config-env prod
```

Update `DD_ENV` in template.yaml accordingly.

### Alert Examples

**High Error Rate Alert:**
- Metric: `quotes.error`
- Threshold: > 5 errors in 5 minutes
- Notification: Slack, Email, PagerDuty

**Slow API Response Alert:**
- Metric: `trace.aws.lambda.duration`
- Filter: `service:random-quote-app`
- Threshold: p95 > 1000ms
- Notification: Email

**RUM Error Alert:**
- Monitor: Error tracking
- Filter: `service:random-quote-app-frontend`
- Threshold: > 10 errors in 15 minutes
- Notification: Slack

## Resources

- [Datadog Lambda Documentation](https://docs.datadoghq.com/serverless/aws_lambda/)
- [Datadog RUM Documentation](https://docs.datadoghq.com/real_user_monitoring/)
- [Datadog Python Tracer](https://docs.datadoghq.com/tracing/trace_collection/dd_libraries/python/)
- [Custom Metrics Guide](https://docs.datadoghq.com/metrics/custom_metrics/)

## Cost Estimate

With 10,000 requests/month:

- **Lambda APM**: ~$0.20/month (100k traced requests free)
- **Custom Metrics**: Free (first 100 custom metrics)
- **Logs**: ~$0.10/month (5GB ingestion free)
- **RUM Sessions**: ~$2.40/month ($1.20 per 1k sessions, 2k sessions estimated)

**Total**: ~$3/month (plus AWS infrastructure ~$1-5/month)

Free tier is usually sufficient for development/low-traffic apps.

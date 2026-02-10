# Performance Optimization Guide - Press Conference Generator

## 🎯 Critical Metrics to Monitor

### 1. Lambda Duration (Most Important)
- **What to measure**: Total execution time of your Lambda function
- **Good target**: < 500ms (likely around 200-400ms now)
- **Red flag**: > 1000ms consistently
- **Where**: Datadog → APM → Service `press-conference-generator` → Look at p50, p95, p99 latency

**Why it matters**: This is your main backend cost and user-perceived latency

### 2. Cold Start Frequency & Duration
- **What to measure**:
  - % of invocations that are cold starts
  - Duration of cold starts vs warm starts
- **Good target**:
  - < 10% cold starts
  - Cold starts < 2 seconds
- **Where**: Datadog → Serverless → Filter by `cold_start:true`

**Why it matters**: Cold starts add 1-3 seconds of latency

### 3. DynamoDB Read Latency
- **What to measure**: Time spent in DynamoDB scans
- **Good target**: < 50ms per scan
- **Red flag**: > 200ms per scan
- **Where**: Look in traces for DynamoDB spans

**Why it matters**: You're doing **4 separate scans** per request. This is your biggest bottleneck!

### 4. API Response Time (End-to-End)
- **What to measure**: Time from user click to data displayed
- **Good target**: < 1 second total
- **Red flag**: > 2 seconds
- **Where**: Browser DevTools Network tab or Datadog RUM (once configured)

**Components**:
- DNS lookup: ~20-50ms
- TLS handshake: ~50-100ms
- API Gateway + Lambda: ~200-500ms
- Response transfer: ~10-50ms

### 5. CloudFront Cache Hit Ratio
- **What to measure**: % of requests served from cache vs origin
- **Good target**: > 90% for static assets (HTML, CSS, JS)
- **Where**: AWS CloudWatch → CloudFront metrics

**Why it matters**: Cached assets load in < 50ms vs 200-500ms from S3

### 6. Memory Usage
- **What to measure**: Max memory used by Lambda
- **Current allocation**: 128 MB
- **Where**: Datadog → Serverless → Memory metrics

**Optimization**: If you're only using 60-70MB, you could keep 128MB. If you're near 128MB, increase it (faster CPU = faster execution = lower cost).

---

## 🔍 Current Architecture Breakdown

Typical request timing estimate:

```
Total: ~400-600ms
├─ API Gateway: ~20ms
├─ Lambda Cold Start: ~1500ms (10% of requests)
├─ Lambda Warm Execution: ~300-400ms
│  ├─ DynamoDB Scan #1 (Speakers): ~50-100ms
│  ├─ DynamoDB Scan #2 (Topics): ~50-100ms
│  ├─ DynamoDB Scan #3 (Journalists): ~50-100ms
│  ├─ DynamoDB Scan #4 (Periodicals): ~50-100ms
│  └─ JSON serialization: ~10ms
└─ Network transfer: ~50ms
```

**Main Bottleneck**: 4 full table scans on every request (71 speakers, 209 topics, 85 journalists, 210 periodicals)

---

## 🚀 Optimization Strategies

### High Impact, Low Effort

#### 1. Cache DynamoDB Items in Lambda Memory (Could cut time in half!)

**Problem**: Scanning entire tables on every request
**Solution**: Cache items in Lambda global scope (persists across warm invocations)

```python
import time

# Cache items in global scope (persists across warm invocations)
CACHED_ITEMS = {}
CACHE_TTL = 300  # 5 minutes

def get_cached_items(table_name, table):
    """Get items from cache or refresh if expired."""
    now = time.time()

    if table_name not in CACHED_ITEMS or now - CACHED_ITEMS[table_name]['timestamp'] > CACHE_TTL:
        # Refresh cache
        response = table.scan()
        items = response.get('Items', [])

        # Handle pagination
        while 'LastEvaluatedKey' in response:
            response = table.scan(ExclusiveStartKey=response['LastEvaluatedKey'])
            items.extend(response.get('Items', []))

        CACHED_ITEMS[table_name] = {
            'items': items,
            'timestamp': now
        }

    return CACHED_ITEMS[table_name]['items']

def lambda_handler(event, context):
    # Use cached items instead of scanning every time
    speakers = get_cached_items(speakers_table_name, speakers_table)
    topics = get_cached_items(topics_table_name, topics_table)
    # etc...
```

**Impact**: Reduces 4 scans per request to 4 scans per 5 minutes! Could reduce Lambda duration from ~400ms to ~50ms.

#### 2. Increase Lambda Memory (Faster CPU = Faster Execution)

**Current**: 128 MB
**Try**: 256 MB or 512 MB

In `template.yaml`:
```yaml
GetRandomQuoteFunction:
  Type: AWS::Serverless::Function
  Properties:
    MemorySize: 256  # or 512
```

**Why**: More memory = more CPU power. Cost might actually go DOWN (less execution time).

#### 3. Use Provisioned Concurrency (Eliminate Cold Starts)

In `template.yaml`:
```yaml
GetRandomQuoteFunction:
  Type: AWS::Serverless::Function
  Properties:
    # ... existing config
    ProvisionedConcurrencyConfig:
      ProvisionedConcurrentExecutions: 1
```

**Cost**: ~$10/month but eliminates all cold starts
**Worth it if**: You have regular traffic patterns

---

### Medium Impact, More Effort

#### 4. Parallel DynamoDB Requests

Use `asyncio` to fetch all 4 tables simultaneously instead of sequentially.

```python
import asyncio
from aioboto3 import Session

async def fetch_table_items(table_name):
    """Async fetch all items from a table."""
    session = Session()
    async with session.resource('dynamodb') as dynamodb:
        table = await dynamodb.Table(table_name)
        response = await table.scan()
        items = response.get('Items', [])

        while 'LastEvaluatedKey' in response:
            response = await table.scan(ExclusiveStartKey=response['LastEvaluatedKey'])
            items.extend(response.get('Items', []))

        return items

async def fetch_all_tables():
    """Fetch all tables in parallel."""
    speakers, topics, journalists, periodicals = await asyncio.gather(
        fetch_table_items('Speakers'),
        fetch_table_items('Topics'),
        fetch_table_items('Journalists'),
        fetch_table_items('Periodicals')
    )
    return speakers, topics, journalists, periodicals
```

**Impact**: Could reduce from ~300ms to ~100ms (4x speedup on data fetching)

#### 5. CloudFront Optimization

Ensure proper cache headers on S3 objects:

```bash
# Set cache headers on static assets
aws s3 cp frontend/index.html s3://your-bucket/ \
  --cache-control "public, max-age=3600"

aws s3 cp frontend/style.css s3://your-bucket/ \
  --cache-control "public, max-age=86400"

aws s3 cp frontend/app.js s3://your-bucket/ \
  --cache-control "public, max-age=86400"
```

---

## 📊 Datadog Queries to Monitor

Once data is flowing to Datadog, create these queries:

### Average Lambda Duration
```
avg:aws.lambda.duration{service:press-conference-generator}
```

### Cold Start Percentage
```
(sum:aws.lambda.invocations{cold_start:true} / sum:aws.lambda.invocations{*}) * 100
```

### P95 Latency (95% of requests complete in X ms)
```
p95:aws.lambda.duration{service:press-conference-generator}
```

### Error Rate
```
(sum:aws.lambda.errors{*} / sum:aws.lambda.invocations{*}) * 100
```

### Custom Metric (if instrumented)
```
sum:press_conference.generated{*}.as_count()
```

---

## 🎯 Optimization Decision Tree

### If Lambda duration > 500ms:
→ Implement DynamoDB caching in Lambda memory (Optimization #1)

### If cold starts > 20%:
→ Consider provisioned concurrency or keep-warm strategy (Optimization #3)

### If DynamoDB reads > 100ms per scan:
→ Use parallel fetching with asyncio (Optimization #4)

### If API response > 2 seconds:
→ Check CloudFront cache hit ratio (Optimization #5)

### If memory usage near 128MB:
→ Increase to 256MB for faster CPU (Optimization #2)

---

## 🔧 Implementation Priority

**Start here** (Highest ROI):
1. ✅ DynamoDB caching in Lambda memory
2. ✅ Increase Lambda memory to 256MB

**Next** (If still not fast enough):
3. Parallel DynamoDB fetching
4. Provisioned concurrency (if regular traffic)

**Polish** (Diminishing returns):
5. CloudFront cache optimization
6. Frontend bundling/minification

---

## 📈 Expected Performance After Optimization

**Current State** (estimated):
- Cold start: ~2000ms (10% of requests)
- Warm invocation: ~400ms
- End-to-end: ~600-800ms

**After Caching + Memory Increase**:
- Cold start: ~1500ms (10% of requests)
- Warm invocation: ~50-100ms
- End-to-end: ~200-400ms

**After All Optimizations**:
- Cold start: ~0ms (provisioned concurrency)
- Warm invocation: ~30-50ms
- End-to-end: ~150-250ms

---

## 🚀 Quick Start: Implement Caching Now

1. Open `src/lambda_function.py`
2. Add caching code at the top (see Optimization #1)
3. Update `lambda_handler` to use `get_cached_items()`
4. Deploy: `sam build && sam deploy`
5. Monitor in Datadog for improvements

---

## 📚 Additional Resources

- [AWS Lambda Performance Best Practices](https://docs.aws.amazon.com/lambda/latest/dg/best-practices.html)
- [DynamoDB Best Practices](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/best-practices.html)
- [Datadog Lambda Monitoring](https://docs.datadoghq.com/serverless/aws_lambda/)

---

**Current Stack**:
- Stack Name: `random-quote-app`
- Function: `random-quote-app-GetRandomQuoteFunction-56g2pTBB2QSC`
- API Endpoint: `https://8bairja6m2.execute-api.us-east-1.amazonaws.com/Prod/quote`
- CloudFront: `https://questions.maxsaltonstall.com`
- Datadog: `https://us5.datadoghq.com`
- Service: `press-conference-generator`

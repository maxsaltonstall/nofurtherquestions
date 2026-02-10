# Datadog Instrumentation Guide

## Overview

The Press Conference Generator Lambda function is comprehensively instrumented with Datadog for observability. This guide explains all the metrics, spans, and logs being collected.

## 📊 Custom Metrics

### Request Metrics

#### `press_conference.generated`
- **Type**: Counter
- **Description**: Successful press conference generation
- **Tags**:
  - `speaker_type` - First word of speaker name (e.g., "Broadway", "Poseidon")
  - `service:press-conference-generator`
  - `status:success`
- **Use**: Track successful requests, identify popular speaker types

#### `press_conference.request_duration_ms`
- **Type**: Distribution
- **Description**: Total end-to-end request duration
- **Tags**:
  - `cold_start` - true/false
  - `service:press-conference-generator`
  - `status` - success/error
- **Use**: Monitor performance, compare cold vs warm starts

#### `press_conference.fetch_duration_ms`
- **Type**: Distribution
- **Description**: Time spent fetching items from all 4 tables
- **Tags**:
  - `service:press-conference-generator`
- **Use**: Measure data retrieval performance

### Cache Metrics

#### `press_conference.cache_hit`
- **Type**: Counter
- **Description**: Cache hit occurred (data served from memory)
- **Tags**:
  - `table` - Table name (Speakers, Topics, Journalists, Periodicals)
  - `service:press-conference-generator`
- **Use**: Track cache effectiveness per table

#### `press_conference.cache_refresh`
- **Type**: Counter
- **Description**: Cache refresh occurred (DynamoDB scan executed)
- **Tags**:
  - `table` - Table name
  - `service:press-conference-generator`
- **Use**: Monitor cache refresh frequency

#### `press_conference.cache_hit_rate`
- **Type**: Gauge (0-100)
- **Description**: Percentage of tables served from cache this request
- **Tags**:
  - `service:press-conference-generator`
- **Use**: Overall cache effectiveness (target: >75%)

### DynamoDB Metrics

#### `press_conference.scan_duration_ms`
- **Type**: Distribution
- **Description**: Time to scan a DynamoDB table
- **Tags**:
  - `table` - Table name
  - `service:press-conference-generator`
- **Use**: Identify slow table scans, optimize pagination

#### `press_conference.table_item_count`
- **Type**: Gauge
- **Description**: Number of items in each table
- **Tags**:
  - `table` - Table name
  - `service:press-conference-generator`
- **Use**: Monitor data growth, detect data issues

### Performance Metrics

#### `press_conference.cold_start`
- **Type**: Counter
- **Description**: Lambda cold start detected
- **Tags**:
  - `service:press-conference-generator`
- **Use**: Track cold start frequency (target: <10%)

### Error Metrics

#### `press_conference.error`
- **Type**: Counter
- **Description**: Request failed with error
- **Tags**:
  - `error_type` - Exception class name
  - `service:press-conference-generator`
  - `status:error`
- **Use**: Track error rate, identify error types

#### `press_conference.missing_data`
- **Type**: Counter
- **Description**: One or more tables were empty
- **Tags**:
  - `missing_tables` - Comma-separated table names
  - `service:press-conference-generator`
- **Use**: Detect data availability issues

---

## 🔍 Distributed Traces & Spans

### Automatic Spans (from Datadog Lambda Layer)
- `aws.lambda` - Root span for Lambda invocation
- `aws.lambda.initialization` - Cold start initialization

### Custom Spans

#### `cache.get_items`
- **Resource**: Table name
- **Tags**:
  - `cache.hit` - true/false
  - `cache.age_seconds` - Cache age
  - `table.name` - Table name
- **Description**: Cache lookup operation

#### `dynamodb.scan`
- **Resource**: Table name
- **Tags**:
  - `dynamodb.item_count` - Items retrieved
  - `dynamodb.page_count` - Pagination pages
  - `dynamodb.scan_duration_ms` - Scan duration
- **Description**: DynamoDB table scan operation

#### `handler.fetch_all_tables`
- **Tags**:
  - `fetch_duration_ms` - Total fetch time
- **Description**: Fetch items from all 4 tables

#### `handler.build_response`
- **Description**: Build JSON response object

---

## 📝 Structured Logs

All logs are emitted as JSON for easy parsing and querying.

### Success Log
```json
{
  "event": "press_conference_generated",
  "speaker": "Broadway playwright",
  "topic": "Wizard Hat Fashion Standards",
  "journalist": "Jeff Dieterle",
  "periodical": "Advanced Napkin Folding Studies",
  "total_duration_ms": 45.2,
  "cold_start": false,
  "cache_hits": 4,
  "cache_hit_rate_percent": 100.0,
  "status_code": 200
}
```

### Cache Hit Log
```json
{
  "event": "cache_hit",
  "table": "Speakers",
  "cache_age_seconds": 120.5,
  "item_count": 71
}
```

### Cache Refresh Log
```json
{
  "event": "cache_refresh",
  "table": "Topics",
  "item_count": 209,
  "page_count": 1,
  "scan_duration_ms": 78.3,
  "cache_age_seconds": 310.2
}
```

### Cold Start Log
```json
{
  "event": "cold_start",
  "function_version": "$LATEST"
}
```

### Error Log
```json
{
  "event": "error",
  "error_type": "ClientError",
  "error_message": "Table not found",
  "duration_ms": 25.1,
  "cold_start": false,
  "status_code": 500
}
```

---

## 📈 Dashboard Setup

### Import Dashboard

1. Go to Datadog → Dashboards → New Dashboard
2. Click "Import dashboard JSON"
3. Upload `datadog-dashboard.json` from this repository
4. Dashboard will be created with all widgets configured

### Dashboard Widgets

The dashboard includes:

1. **Requests per Minute** - Request volume over time
2. **P50/P95/P99 Request Duration** - Latency percentiles
3. **Error Rate** - Percentage of failed requests
4. **Cold Start Rate** - Percentage of cold starts
5. **Cache Hit Rate** - Cache effectiveness (target: >75%)
6. **Cache Operations** - Hits vs refreshes
7. **DynamoDB Scan Duration** - Scan performance per table
8. **Table Item Counts** - Data growth tracking
9. **Lambda Memory Usage** - Memory consumption vs limit
10. **Request Duration: Cold vs Warm** - Performance comparison
11. **Fetch Duration** - Time to retrieve all table data
12. **APM Traces** - Distributed tracing view
13. **Recent Error Logs** - Real-time error monitoring

---

## 🔔 Recommended Alerts

### High Priority

#### High Error Rate
```
alert: sum:press_conference.error{*}.as_count() / sum:aws.lambda.invocations{service:press-conference-generator}.as_count() > 0.05
threshold: 5%
window: last 5 minutes
message: "Press Conference Generator error rate above 5%"
```

#### High P95 Latency
```
alert: p95:press_conference.request_duration_ms{cold_start:false} > 200
threshold: 200ms (warm invocations)
window: last 10 minutes
message: "Press Conference Generator P95 latency above 200ms"
```

#### Low Cache Hit Rate
```
alert: avg:press_conference.cache_hit_rate{*} < 50
threshold: 50%
window: last 15 minutes
message: "Cache hit rate below 50%, consider investigating"
```

### Medium Priority

#### High Cold Start Rate
```
alert: sum:press_conference.cold_start{*}.as_count() / sum:aws.lambda.invocations{service:press-conference-generator}.as_count() > 0.20
threshold: 20%
window: last 15 minutes
message: "Cold start rate above 20%, consider provisioned concurrency"
```

#### Missing Data
```
alert: sum:press_conference.missing_data{*}.as_count() > 0
threshold: 1 occurrence
window: last 5 minutes
message: "DynamoDB tables missing data"
```

---

## 🔍 Useful Datadog Queries

### Average Response Time (Warm Invocations)
```
avg:press_conference.request_duration_ms{cold_start:false}
```

### Cold Start Percentage
```
(sum:press_conference.cold_start{*}.as_count() / sum:aws.lambda.invocations{service:press-conference-generator}.as_count()) * 100
```

### Cache Effectiveness
```
avg:press_conference.cache_hit_rate{*}
```

### Error Rate
```
(sum:press_conference.error{*}.as_count() / sum:aws.lambda.invocations{service:press-conference-generator}.as_count()) * 100
```

### Most Common Errors
```
top:press_conference.error{*} by {error_type}
```

### Slowest Table Scans
```
max:press_conference.scan_duration_ms{*} by {table}
```

### Requests per Speaker Type
```
sum:press_conference.generated{*}.as_count() by {speaker_type}
```

---

## 📊 Log Queries

### All Successful Requests
```
service:press-conference-generator @event:press_conference_generated
```

### Cache Refresh Events
```
service:press-conference-generator @event:cache_refresh
```

### Errors in Last Hour
```
service:press-conference-generator status:error
```

### Slow Requests (>500ms)
```
service:press-conference-generator @total_duration_ms:>500
```

### Cold Starts
```
service:press-conference-generator @event:cold_start
```

---

## 🎯 Key Performance Indicators

### Current Targets (After Optimization)

| Metric | Target | Current |
|--------|--------|---------|
| P50 Latency (Warm) | <100ms | ~50-100ms ✅ |
| P95 Latency (Warm) | <200ms | ~80-150ms ✅ |
| P99 Latency (Warm) | <300ms | ~100-200ms ✅ |
| Error Rate | <1% | ~0% ✅ |
| Cold Start Rate | <10% | ~5-10% ✅ |
| Cache Hit Rate | >75% | ~90-100% ✅ |
| DynamoDB Scan Duration | <100ms | ~50-80ms ✅ |

---

## 🚀 Next Steps

1. **Deploy the enhanced instrumentation** (already done if following guide)
2. **Import the dashboard** (`datadog-dashboard.json`)
3. **Set up alerts** (see Recommended Alerts section)
4. **Monitor for 24-48 hours** to establish baseline
5. **Review traces** to identify any remaining bottlenecks
6. **Optimize based on data** (see PERFORMANCE_OPTIMIZATION.md)

---

## 📚 Additional Resources

- [Datadog APM Traces](https://docs.datadoghq.com/tracing/)
- [Custom Metrics Guide](https://docs.datadoghq.com/metrics/)
- [Lambda Monitoring](https://docs.datadoghq.com/serverless/aws_lambda/)
- [Log Management](https://docs.datadoghq.com/logs/)

---

## 🔧 Troubleshooting

### Metrics Not Appearing

1. Check Lambda logs for Datadog connection errors
2. Verify `DD_API_KEY` environment variable is set
3. Ensure Datadog Lambda Extension layer is attached
4. Check `DD_SITE` matches your Datadog region

### Traces Not Showing

1. Verify `DD_TRACE_ENABLED=true`
2. Check `ddtrace` library is installed
3. Ensure tracer is imported: `from ddtrace import tracer`
4. Look for trace spans in APM → Traces

### Logs Not Structured

1. Verify `DD_LOGS_INJECTION=true`
2. Check logs are being emitted as JSON
3. Ensure logger is configured: `logger = logging.getLogger()`

### High Latency

1. Check cache hit rate (should be >75%)
2. Review DynamoDB scan durations
3. Look for cold starts (consider provisioned concurrency)
4. Check memory allocation (higher = faster CPU)

import json
import os
import random
import time
import logging
import boto3
from datadog_lambda.metric import lambda_metric
from datadog_lambda.wrapper import datadog_lambda_wrapper
from ddtrace import tracer

# Configure structured logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

dynamodb = boto3.resource('dynamodb')

# Get table names from environment variables
speakers_table_name = os.environ.get('SPEAKERS_TABLE', 'Speakers')
topics_table_name = os.environ.get('TOPICS_TABLE', 'Topics')
journalists_table_name = os.environ.get('JOURNALISTS_TABLE', 'Journalists')
periodicals_table_name = os.environ.get('PERIODICALS_TABLE', 'Periodicals')

speakers_table = dynamodb.Table(speakers_table_name)
topics_table = dynamodb.Table(topics_table_name)
journalists_table = dynamodb.Table(journalists_table_name)
periodicals_table = dynamodb.Table(periodicals_table_name)

# Cache items in global scope (persists across warm invocations)
CACHED_ITEMS = {}
CACHE_TTL = 300  # 5 minutes


def get_cached_items(table_name, table):
    """
    Get items from cache or refresh if expired.
    Cache persists across warm Lambda invocations.
    """
    with tracer.trace("cache.get_items", service="press-conference-generator", resource=table_name) as span:
        now = time.time()
        cache_age = None

        # Check if cache exists and is still valid
        is_cached = table_name in CACHED_ITEMS
        if is_cached:
            cache_age = now - CACHED_ITEMS[table_name]['timestamp']
            is_expired = cache_age > CACHE_TTL
        else:
            is_expired = True

        # Set span tags for observability
        span.set_tag("cache.hit", is_cached and not is_expired)
        span.set_tag("cache.age_seconds", cache_age if cache_age else 0)
        span.set_tag("table.name", table_name)

        if not is_cached or is_expired:
            # Cache miss or expired - refresh from DynamoDB
            scan_start = time.time()

            with tracer.trace("dynamodb.scan", service="press-conference-generator", resource=table_name) as scan_span:
                response = table.scan()
                items = response.get('Items', [])
                page_count = 1

                # Handle pagination
                while 'LastEvaluatedKey' in response:
                    response = table.scan(ExclusiveStartKey=response['LastEvaluatedKey'])
                    items.extend(response.get('Items', []))
                    page_count += 1

                scan_duration = (time.time() - scan_start) * 1000  # Convert to ms

                # Add detailed span tags
                scan_span.set_tag("dynamodb.item_count", len(items))
                scan_span.set_tag("dynamodb.page_count", page_count)
                scan_span.set_tag("dynamodb.scan_duration_ms", scan_duration)

            CACHED_ITEMS[table_name] = {
                'items': items,
                'timestamp': now
            }

            # Track cache refresh metrics
            lambda_metric(
                metric_name="press_conference.cache_refresh",
                value=1,
                tags=[f"table:{table_name}", "service:press-conference-generator"]
            )

            # Track item count per table
            lambda_metric(
                metric_name="press_conference.table_item_count",
                value=len(items),
                tags=[f"table:{table_name}", "service:press-conference-generator"]
            )

            # Track scan duration
            lambda_metric(
                metric_name="press_conference.scan_duration_ms",
                value=scan_duration,
                tags=[f"table:{table_name}", "service:press-conference-generator"]
            )

            logger.info(json.dumps({
                "event": "cache_refresh",
                "table": table_name,
                "item_count": len(items),
                "page_count": page_count,
                "scan_duration_ms": scan_duration,
                "cache_age_seconds": cache_age if cache_age else 0
            }))
        else:
            # Cache hit
            items = CACHED_ITEMS[table_name]['items']

            lambda_metric(
                metric_name="press_conference.cache_hit",
                value=1,
                tags=[f"table:{table_name}", "service:press-conference-generator"]
            )

            logger.info(json.dumps({
                "event": "cache_hit",
                "table": table_name,
                "cache_age_seconds": cache_age,
                "item_count": len(items)
            }))

        return CACHED_ITEMS[table_name]['items']


def get_random_item_from_table(table, table_name):
    """
    Get a random item from a DynamoDB table using cached items.
    Returns the item or None if table is empty.
    """
    items = get_cached_items(table_name, table)

    if not items:
        return None

    return random.choice(items)


def generate_single_conference():
    """
    Generate a single press conference with speaker, topic, journalist, and periodical.
    Returns a dict with the conference data or None if data is missing.
    """
    speaker = get_random_item_from_table(speakers_table, speakers_table_name)
    topic = get_random_item_from_table(topics_table, topics_table_name)
    journalist = get_random_item_from_table(journalists_table, journalists_table_name)
    periodical = get_random_item_from_table(periodicals_table, periodicals_table_name)

    # Check if any table is empty
    if not all([speaker, topic, journalist, periodical]):
        return None

    return {
        'speaker': {
            'id': speaker.get('id'),
            'name': speaker.get('name')
        },
        'topic': {
            'id': topic.get('id'),
            'name': topic.get('name')
        },
        'journalist': {
            'id': journalist.get('id'),
            'name': journalist.get('name')
        },
        'periodical': {
            'id': periodical.get('id'),
            'name': periodical.get('name')
        }
    }


@datadog_lambda_wrapper
def lambda_handler(event, context):
    """
    Lambda function to retrieve random items from 4 DynamoDB tables:
    - Speakers (absurd/surreal press conference speakers)
    - Topics (conference topics)
    - Journalists (journalist names)
    - Periodicals (publication names)

    Supports batch mode via query parameter ?count=N to return multiple conferences.
    Returns JSON response with one or more random press conferences.
    Instrumented with Datadog for observability.
    """
    request_start = time.time()

    # Detect cold start
    is_cold_start = not hasattr(lambda_handler, '_initialized')
    if is_cold_start:
        lambda_handler._initialized = True
        lambda_metric(
            metric_name="press_conference.cold_start",
            value=1,
            tags=["service:press-conference-generator"]
        )
        logger.info(json.dumps({"event": "cold_start", "function_version": context.function_version}))

    # Add request context to the root span
    root_span = tracer.current_root_span()
    if root_span:
        root_span.set_tag("cold_start", is_cold_start)
        root_span.set_tag("function.memory_limit_mb", context.memory_limit_in_mb)
        root_span.set_tag("function.request_id", context.aws_request_id)

    try:
        # Check for batch mode via query parameter
        count = 1
        if event.get('queryStringParameters'):
            count_param = event['queryStringParameters'].get('count', '1')
            try:
                count = int(count_param)
                count = max(1, min(count, 50))  # Limit between 1-50
            except ValueError:
                count = 1

        # Get random items from each table with detailed tracing
        with tracer.trace("handler.fetch_all_tables", service="press-conference-generator") as fetch_span:
            fetch_start = time.time()

            # Generate conferences
            conferences = []
            missing_data = []

            for _ in range(count):
                conference = generate_single_conference()
                if conference is None:
                    # Check which tables are empty
                    if not get_cached_items(speakers_table_name, speakers_table):
                        missing_data.append('Speakers')
                    if not get_cached_items(topics_table_name, topics_table):
                        missing_data.append('Topics')
                    if not get_cached_items(journalists_table_name, journalists_table):
                        missing_data.append('Journalists')
                    if not get_cached_items(periodicals_table_name, periodicals_table):
                        missing_data.append('Periodicals')
                    break
                conferences.append(conference)

            fetch_duration = (time.time() - fetch_start) * 1000
            fetch_span.set_tag("fetch_duration_ms", fetch_duration)
            fetch_span.set_tag("conference_count", len(conferences))
            fetch_span.set_tag("batch_mode", count > 1)

            # Track fetch duration metric
            lambda_metric(
                metric_name="press_conference.fetch_duration_ms",
                value=fetch_duration,
                tags=["service:press-conference-generator", f"count:{count}"]
            )

        # Check if any table is empty
        if missing_data:
            lambda_metric(
                metric_name="press_conference.missing_data",
                value=1,
                tags=[f"missing_tables:{','.join(missing_data)}", "service:press-conference-generator"]
            )

            logger.error(json.dumps({
                "event": "missing_data",
                "missing_tables": missing_data,
                "status_code": 404
            }))

            return {
                'statusCode': 404,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Headers': 'Content-Type',
                    'Access-Control-Allow-Methods': 'GET,OPTIONS'
                },
                'body': json.dumps({
                    'error': f'No data found in tables: {", ".join(missing_data)}'
                })
            }

        # Track successful generation with detailed metrics
        with tracer.trace("handler.build_response", service="press-conference-generator"):
            # Return array if batch mode, single object if not
            if count > 1:
                response_body = {
                    'conferences': conferences,
                    'count': len(conferences)
                }
            else:
                # Single mode - return just the conference object for backwards compatibility
                response_body = conferences[0] if conferences else {}

        # Calculate total request duration
        total_duration = (time.time() - request_start) * 1000

        # Track successful generation
        lambda_metric(
            metric_name="press_conference.generated",
            value=len(conferences),
            tags=[
                "service:press-conference-generator",
                "status:success",
                f"batch_mode:{count > 1}",
                f"count:{count}"
            ]
        )

        # Track total request duration
        lambda_metric(
            metric_name="press_conference.request_duration_ms",
            value=total_duration,
            tags=[
                "service:press-conference-generator",
                f"cold_start:{is_cold_start}"
            ]
        )

        # Calculate cache hit rate for this request
        cache_hits = sum(1 for table in [speakers_table_name, topics_table_name,
                                         journalists_table_name, periodicals_table_name]
                        if table in CACHED_ITEMS and
                        (time.time() - CACHED_ITEMS[table]['timestamp']) <= CACHE_TTL)

        lambda_metric(
            metric_name="press_conference.cache_hit_rate",
            value=(cache_hits / 4.0) * 100,
            tags=["service:press-conference-generator"]
        )

        # Structured logging for successful request
        log_data = {
            "event": "press_conference_generated",
            "conference_count": len(conferences),
            "batch_mode": count > 1,
            "requested_count": count,
            "total_duration_ms": total_duration,
            "cold_start": is_cold_start,
            "cache_hits": cache_hits,
            "cache_hit_rate_percent": (cache_hits / 4.0) * 100,
            "status_code": 200
        }

        # Add first conference details for debugging
        if conferences:
            log_data["sample_speaker"] = conferences[0]['speaker']['name']
            log_data["sample_topic"] = conferences[0]['topic']['name']

        logger.info(json.dumps(log_data))

        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type',
                'Access-Control-Allow-Methods': 'GET,OPTIONS',
                'X-Request-Duration-Ms': str(int(total_duration))
            },
            'body': json.dumps(response_body)
        }

    except Exception as e:
        # Calculate error duration
        error_duration = (time.time() - request_start) * 1000

        # Track errors as custom metrics
        lambda_metric(
            metric_name="press_conference.error",
            value=1,
            tags=[
                f"error_type:{type(e).__name__}",
                "service:press-conference-generator",
                "status:error"
            ]
        )

        lambda_metric(
            metric_name="press_conference.request_duration_ms",
            value=error_duration,
            tags=[
                "service:press-conference-generator",
                f"cold_start:{is_cold_start}",
                "status:error"
            ]
        )

        # Structured error logging
        logger.error(json.dumps({
            "event": "error",
            "error_type": type(e).__name__,
            "error_message": str(e),
            "duration_ms": error_duration,
            "cold_start": is_cold_start,
            "status_code": 500
        }), exc_info=True)

        # Tag the root span with error
        root_span = tracer.current_root_span()
        if root_span:
            root_span.set_tag("error", True)
            root_span.set_tag("error.type", type(e).__name__)
            root_span.set_tag("error.message", str(e))

        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type',
                'Access-Control-Allow-Methods': 'GET,OPTIONS'
            },
            'body': json.dumps({
                'error': 'Internal server error',
                'message': str(e)
            })
        }

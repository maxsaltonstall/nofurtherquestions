#!/usr/bin/env python3
"""
Script to clear all items from the DynamoDB tables.

Usage:
    python scripts/clear_tables.py
"""

import sys
import boto3
from botocore.exceptions import ClientError

TABLES = ['Speakers', 'Topics', 'Journalists', 'Periodicals']


def clear_table(table_name):
    """Clear all items from a DynamoDB table."""
    try:
        dynamodb = boto3.resource('dynamodb')
        table = dynamodb.Table(table_name)

        # Scan to get all items
        response = table.scan()
        items = response.get('Items', [])

        while 'LastEvaluatedKey' in response:
            response = table.scan(ExclusiveStartKey=response['LastEvaluatedKey'])
            items.extend(response.get('Items', []))

        if not items:
            print(f"  Table '{table_name}' is already empty")
            return 0

        print(f"  Deleting {len(items)} items from '{table_name}'...")

        # Delete each item
        deleted_count = 0
        with table.batch_writer() as batch:
            for item in items:
                batch.delete_item(Key={'id': item['id']})
                deleted_count += 1

        print(f"  ✓ Deleted {deleted_count} items from '{table_name}'")
        return deleted_count

    except ClientError as e:
        print(f"  ✗ Error clearing table '{table_name}': {e.response['Error']['Message']}")
        return 0


def main():
    print("=" * 70)
    print("Clearing All Press Conference Tables")
    print("=" * 70)

    total_deleted = 0
    for table_name in TABLES:
        print(f"\nClearing '{table_name}' table...")
        total_deleted += clear_table(table_name)

    print("\n" + "=" * 70)
    print(f"✓ Total items deleted: {total_deleted}")
    print("=" * 70)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nClearing cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Unexpected error: {str(e)}")
        sys.exit(1)

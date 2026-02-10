#!/usr/bin/env python3
"""
Remove duplicate entries from DynamoDB tables.
Keeps the first occurrence of each unique name, deletes the rest.
"""

import sys
import boto3
from collections import defaultdict
from botocore.exceptions import ClientError


def remove_duplicates(table_name):
    """Remove duplicate entries from a DynamoDB table."""
    dynamodb = boto3.resource('dynamodb')
    table = dynamodb.Table(table_name)

    print(f"\nProcessing table: {table_name}")
    print("=" * 60)

    # Scan the table
    response = table.scan()
    items = response.get('Items', [])

    while 'LastEvaluatedKey' in response:
        response = table.scan(ExclusiveStartKey=response['LastEvaluatedKey'])
        items.extend(response.get('Items', []))

    print(f"Total entries: {len(items)}")

    # Group by name
    names_to_items = defaultdict(list)
    for item in items:
        name = item.get('name')
        if name:
            names_to_items[name].append(item)

    # Find duplicates
    duplicates_to_delete = []
    for name, item_list in names_to_items.items():
        if len(item_list) > 1:
            # Keep the first, mark others for deletion
            for item in item_list[1:]:
                duplicates_to_delete.append(item)

    print(f"Unique names: {len(names_to_items)}")
    print(f"Duplicates to remove: {len(duplicates_to_delete)}")

    if not duplicates_to_delete:
        print("✓ No duplicates found!")
        return 0

    # Delete duplicates
    deleted_count = 0
    with table.batch_writer() as batch:
        for item in duplicates_to_delete:
            try:
                batch.delete_item(Key={'id': item['id']})
                deleted_count += 1
                print(f"  ✓ Deleted duplicate: {item['name']}")
            except ClientError as e:
                print(f"  ✗ Error deleting {item['name']}: {e}")

    print(f"\n✓ Removed {deleted_count} duplicate entries from {table_name}")
    return deleted_count


def main():
    tables = ['Speakers', 'Topics', 'Journalists', 'Periodicals']

    print("=" * 60)
    print("Duplicate Removal Tool")
    print("=" * 60)

    total_deleted = 0
    for table_name in tables:
        try:
            deleted = remove_duplicates(table_name)
            total_deleted += deleted
        except ClientError as e:
            print(f"✗ Error accessing {table_name}: {e}")
        except Exception as e:
            print(f"✗ Unexpected error with {table_name}: {e}")

    print("\n" + "=" * 60)
    print(f"Total duplicates removed: {total_deleted}")
    print("=" * 60)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nCancelled by user.")
        sys.exit(1)

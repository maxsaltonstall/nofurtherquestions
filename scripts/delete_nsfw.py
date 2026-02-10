#!/usr/bin/env python3
"""
Delete the two NSFW periodicals:
1. National Pornographic
2. The Daily Prophylactic
"""

import boto3

def delete_nsfw_periodicals():
    """Delete NSFW periodicals from the database."""
    dynamodb = boto3.resource('dynamodb')
    table = dynamodb.Table('Periodicals')

    nsfw_names = [
        'National Pornographic',
        'The Daily Prophylactic'
    ]

    print("Searching for NSFW periodicals to delete...")
    print()

    # Scan the table
    response = table.scan()
    items = response.get('Items', [])

    while 'LastEvaluatedKey' in response:
        response = table.scan(ExclusiveStartKey=response['LastEvaluatedKey'])
        items.extend(response.get('Items', []))

    # Find and delete the NSFW entries
    deleted = 0
    for item in items:
        name = item.get('name')
        if name in nsfw_names:
            print(f"  ✓ Deleting: {name}")
            table.delete_item(Key={'id': item['id']})
            deleted += 1

    print()
    if deleted > 0:
        print(f"✓ Successfully deleted {deleted} NSFW periodical(s)")
    else:
        print("✗ No NSFW periodicals found (may have already been deleted)")

if __name__ == '__main__':
    delete_nsfw_periodicals()

#!/usr/bin/env python3
"""Find potentially NSFW entries in all tables."""

import boto3
import re

NSFW_PATTERNS = [
    r'porn', r'sex', r'nude', r'nsfw', r'xxx', r'adult',
    r'prophylactic', r'penis', r'vagina', r'erotic', r'orgasm',
    r'masturbat', r'fetish', r'condom', r'vibrator', r'dildo'
]

def scan_table(table_name):
    """Scan a table for NSFW content."""
    dynamodb = boto3.resource('dynamodb')
    table = dynamodb.Table(table_name)

    response = table.scan()
    items = response.get('Items', [])

    while 'LastEvaluatedKey' in response:
        response = table.scan(ExclusiveStartKey=response['LastEvaluatedKey'])
        items.extend(response.get('Items', []))

    nsfw_items = []
    for item in items:
        name = item.get('name', '')
        for pattern in NSFW_PATTERNS:
            if re.search(pattern, name, re.IGNORECASE):
                nsfw_items.append({
                    'id': item['id'],
                    'name': name
                })
                break

    return nsfw_items

if __name__ == '__main__':
    tables = ['Speakers', 'Topics', 'Journalists', 'Periodicals']

    print("=" * 70)
    print("SCANNING FOR NSFW ENTRIES")
    print("=" * 70)
    print()

    all_nsfw = {}
    for table_name in tables:
        nsfw = scan_table(table_name)
        if nsfw:
            all_nsfw[table_name] = nsfw
            print(f"{table_name}: {len(nsfw)} potentially NSFW entries found")
            for item in nsfw:
                print(f"  - {item['name']}")
            print()
        else:
            print(f"{table_name}: No NSFW entries found")
            print()

    if all_nsfw:
        print("=" * 70)
        print(f"Total NSFW entries found: {sum(len(items) for items in all_nsfw.values())}")
        print("=" * 70)
    else:
        print("✓ No NSFW entries found in any table!")

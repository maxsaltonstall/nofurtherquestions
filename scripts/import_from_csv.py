#!/usr/bin/env python3
"""
Script to import data from CSV files into DynamoDB tables.

Usage:
    # Import from a single CSV with type column
    python scripts/import_from_csv.py --file data.csv --format combined

    # Import from separate CSV files
    python scripts/import_from_csv.py --speakers speakers.csv --topics topics.csv --journalists journalists.csv --periodicals periodicals.csv

    # Import from a single CSV with just names (specify table)
    python scripts/import_from_csv.py --file data.csv --table Speakers --format simple
"""

import sys
import csv
import uuid
import argparse
import boto3
from botocore.exceptions import ClientError

TABLE_MAPPING = {
    'speaker': 'Speakers',
    'speakers': 'Speakers',
    'topic': 'Topics',
    'topics': 'Topics',
    'journalist': 'Journalists',
    'journalists': 'Journalists',
    'periodical': 'Periodicals',
    'periodicals': 'Periodicals'
}


def add_item_to_table(table_name, item_name):
    """Add a single item to a DynamoDB table."""
    try:
        dynamodb = boto3.resource('dynamodb')
        table = dynamodb.Table(table_name)

        item = {
            'id': str(uuid.uuid4()),
            'name': item_name.strip()
        }

        table.put_item(Item=item)
        return True
    except ClientError as e:
        print(f"  ✗ Error adding '{item_name}': {e.response['Error']['Message']}")
        return False


def import_combined_csv(file_path):
    """
    Import from a CSV with 'type' and 'name' columns.
    Format:
        type,name
        speaker,Urban Cowboy
        topic,Dragon Rights
    """
    print(f"\nImporting from combined CSV: {file_path}")

    counts = {'Speakers': 0, 'Topics': 0, 'Journalists': 0, 'Periodicals': 0}

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)

            # Check for required columns
            if 'type' not in reader.fieldnames or 'name' not in reader.fieldnames:
                print(f"✗ CSV must have 'type' and 'name' columns. Found: {reader.fieldnames}")
                return counts

            for row in reader:
                item_type = row['type'].strip().lower()
                item_name = row['name'].strip()

                if not item_name:
                    continue

                # Map type to table name
                table_name = TABLE_MAPPING.get(item_type)

                if not table_name:
                    print(f"  ⚠ Unknown type '{item_type}' for '{item_name}', skipping...")
                    continue

                if add_item_to_table(table_name, item_name):
                    counts[table_name] += 1
                    print(f"  ✓ Added to {table_name}: {item_name}")

        return counts

    except FileNotFoundError:
        print(f"✗ File not found: {file_path}")
        return counts
    except Exception as e:
        print(f"✗ Error reading CSV: {str(e)}")
        return counts


def import_simple_csv(file_path, table_name):
    """
    Import from a simple CSV with just names (one column, with or without header).
    Format:
        name
        Urban Cowboy
        Ghost
    Or:
        Urban Cowboy
        Ghost
    """
    print(f"\nImporting from {file_path} into {table_name}...")

    count = 0

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)

            # Read all rows
            rows = list(reader)

            # Skip header if it exists (check if first row looks like a header)
            start_index = 0
            if rows and len(rows) > 0:
                first_row = rows[0][0].lower().strip()
                if first_row in ['name', 'names', 'item', 'value']:
                    start_index = 1

            for row in rows[start_index:]:
                if not row or not row[0].strip():
                    continue

                item_name = row[0].strip()

                if add_item_to_table(table_name, item_name):
                    count += 1
                    print(f"  ✓ Added: {item_name}")

        return {table_name: count}

    except FileNotFoundError:
        print(f"✗ File not found: {file_path}")
        return {table_name: 0}
    except Exception as e:
        print(f"✗ Error reading CSV: {str(e)}")
        return {table_name: 0}


def import_separate_csvs(speakers_file=None, topics_file=None, journalists_file=None, periodicals_file=None):
    """Import from separate CSV files for each table."""
    total_counts = {'Speakers': 0, 'Topics': 0, 'Journalists': 0, 'Periodicals': 0}

    files = {
        'Speakers': speakers_file,
        'Topics': topics_file,
        'Journalists': journalists_file,
        'Periodicals': periodicals_file
    }

    for table_name, file_path in files.items():
        if file_path:
            counts = import_simple_csv(file_path, table_name)
            total_counts[table_name] += counts.get(table_name, 0)

    return total_counts


def main():
    parser = argparse.ArgumentParser(description='Import data from CSV into DynamoDB tables')

    # Option 1: Single file with type column
    parser.add_argument('--file', help='Path to CSV file')
    parser.add_argument('--format', choices=['combined', 'simple'],
                       help='CSV format: combined (with type column) or simple (just names)')
    parser.add_argument('--table', choices=['Speakers', 'Topics', 'Journalists', 'Periodicals'],
                       help='Target table (required for simple format)')

    # Option 2: Separate files for each table
    parser.add_argument('--speakers', help='Path to speakers CSV file')
    parser.add_argument('--topics', help='Path to topics CSV file')
    parser.add_argument('--journalists', help='Path to journalists CSV file')
    parser.add_argument('--periodicals', help='Path to periodicals CSV file')

    args = parser.parse_args()

    print("=" * 70)
    print("CSV Import Tool - Press Conference Generator")
    print("=" * 70)

    counts = {'Speakers': 0, 'Topics': 0, 'Journalists': 0, 'Periodicals': 0}

    # Check which mode to use
    if args.file:
        if args.format == 'combined':
            counts = import_combined_csv(args.file)
        elif args.format == 'simple':
            if not args.table:
                print("✗ Error: --table is required when using --format simple")
                sys.exit(1)
            counts = import_simple_csv(args.file, args.table)
        else:
            print("✗ Error: --format is required when using --file")
            sys.exit(1)

    elif any([args.speakers, args.topics, args.journalists, args.periodicals]):
        counts = import_separate_csvs(
            speakers_file=args.speakers,
            topics_file=args.topics,
            journalists_file=args.journalists,
            periodicals_file=args.periodicals
        )

    else:
        parser.print_help()
        sys.exit(1)

    # Print summary
    print("\n" + "=" * 70)
    print("Import Summary:")
    print("=" * 70)
    for table_name, count in counts.items():
        if count > 0:
            print(f"  {table_name}: {count} items added")
    print(f"\n  Total: {sum(counts.values())} items added")
    print("=" * 70)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nImport cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Unexpected error: {str(e)}")
        sys.exit(1)

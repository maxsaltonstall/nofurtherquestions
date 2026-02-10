#!/usr/bin/env python3
"""
Script to import data from a columnar CSV (Google Sheets export format).

Expected CSV format:
    Speakers,Topics,Journalists,Periodicals
    Urban Cowboy,Dragon Rights,Bob Reporter,The Daily News
    Ghost,Pickle Crisis,Jane Smith,The Times

Usage:
    python scripts/import_columnar_csv.py your_file.csv
"""

import sys
import csv
import uuid
import boto3
from botocore.exceptions import ClientError


def add_item_to_table(table_name, item_name):
    """Add a single item to a DynamoDB table."""
    if not item_name or not item_name.strip():
        return False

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
        print(f"  ✗ Error adding '{item_name}' to {table_name}: {e.response['Error']['Message']}")
        return False


def import_columnar_csv(file_path):
    """
    Import from a columnar CSV where each column represents a table.

    Expected columns: Speakers, Topics, Journalists, Periodicals
    (order doesn't matter, but these exact names are expected)
    """
    print(f"\nReading CSV file: {file_path}")

    # Track what we add to each table
    counts = {
        'Speakers': 0,
        'Topics': 0,
        'Journalists': 0,
        'Periodicals': 0
    }

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)

            # Get column headers
            headers = reader.fieldnames
            print(f"Found columns: {headers}")

            # Map column names to table names (case-insensitive)
            column_mapping = {}
            for header in headers:
                header_lower = header.strip().lower()
                if header_lower in ['speaker', 'speakers']:
                    column_mapping[header] = 'Speakers'
                elif header_lower in ['topic', 'topics']:
                    column_mapping[header] = 'Topics'
                elif header_lower in ['journalist', 'journalists']:
                    column_mapping[header] = 'Journalists'
                elif header_lower in ['periodical', 'periodicals']:
                    column_mapping[header] = 'Periodicals'

            if not column_mapping:
                print("\n✗ Error: No recognized columns found!")
                print("Expected column names: Speakers, Topics, Journalists, Periodicals")
                print(f"Found: {headers}")
                return counts

            print(f"Column mapping: {column_mapping}\n")

            # Read each row
            row_num = 0
            for row in reader:
                row_num += 1

                # Process each column in this row
                for column_name, table_name in column_mapping.items():
                    item_name = row.get(column_name, '').strip()

                    if item_name:  # Only add non-empty values
                        if add_item_to_table(table_name, item_name):
                            counts[table_name] += 1
                            print(f"  ✓ Row {row_num}: Added to {table_name}: {item_name}")

        return counts

    except FileNotFoundError:
        print(f"✗ File not found: {file_path}")
        return counts
    except Exception as e:
        print(f"✗ Error reading CSV: {str(e)}")
        import traceback
        traceback.print_exc()
        return counts


def main():
    if len(sys.argv) < 2:
        print("Usage: python scripts/import_columnar_csv.py your_file.csv")
        sys.exit(1)

    file_path = sys.argv[1]

    print("=" * 70)
    print("CSV Import Tool - Columnar Format (Google Sheets)")
    print("=" * 70)

    counts = import_columnar_csv(file_path)

    # Print summary
    print("\n" + "=" * 70)
    print("Import Summary:")
    print("=" * 70)
    for table_name, count in counts.items():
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

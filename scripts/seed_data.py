#!/usr/bin/env python3
"""
Script to seed the DynamoDB Quotes table with initial data.

Usage:
    python scripts/seed_data.py [table_name]

If table_name is not provided, defaults to 'Quotes'
"""

import sys
import uuid
import boto3
from botocore.exceptions import ClientError

# Sample quotes to seed the database
QUOTES = [
    {
        "text": "The only way to do great work is to love what you do.",
        "author": "Steve Jobs"
    },
    {
        "text": "Innovation distinguishes between a leader and a follower.",
        "author": "Steve Jobs"
    },
    {
        "text": "Life is what happens when you're busy making other plans.",
        "author": "John Lennon"
    },
    {
        "text": "The future belongs to those who believe in the beauty of their dreams.",
        "author": "Eleanor Roosevelt"
    },
    {
        "text": "It is during our darkest moments that we must focus to see the light.",
        "author": "Aristotle"
    },
    {
        "text": "The only impossible journey is the one you never begin.",
        "author": "Tony Robbins"
    },
    {
        "text": "In the middle of difficulty lies opportunity.",
        "author": "Albert Einstein"
    },
    {
        "text": "Success is not final, failure is not fatal: it is the courage to continue that counts.",
        "author": "Winston Churchill"
    },
    {
        "text": "Believe you can and you're halfway there.",
        "author": "Theodore Roosevelt"
    },
    {
        "text": "The best time to plant a tree was 20 years ago. The second best time is now.",
        "author": "Chinese Proverb"
    },
    {
        "text": "Your time is limited, don't waste it living someone else's life.",
        "author": "Steve Jobs"
    },
    {
        "text": "Whether you think you can or you think you can't, you're right.",
        "author": "Henry Ford"
    },
    {
        "text": "The only limit to our realization of tomorrow will be our doubts of today.",
        "author": "Franklin D. Roosevelt"
    },
    {
        "text": "Do what you can, with what you have, where you are.",
        "author": "Theodore Roosevelt"
    },
    {
        "text": "Everything you've ever wanted is on the other side of fear.",
        "author": "George Addair"
    }
]

def seed_quotes(table_name='Quotes'):
    """
    Seed the DynamoDB table with quotes.

    Args:
        table_name: Name of the DynamoDB table (default: 'Quotes')
    """
    try:
        dynamodb = boto3.resource('dynamodb')
        table = dynamodb.Table(table_name)

        print(f"Seeding table '{table_name}' with {len(QUOTES)} quotes...")

        # Add each quote to the table
        success_count = 0
        for quote in QUOTES:
            item = {
                'id': str(uuid.uuid4()),
                'text': quote['text'],
                'author': quote['author']
            }

            try:
                table.put_item(Item=item)
                success_count += 1
                print(f"✓ Added: \"{quote['text'][:50]}...\" - {quote['author']}")
            except ClientError as e:
                print(f"✗ Error adding quote: {e.response['Error']['Message']}")

        print(f"\n✓ Successfully added {success_count}/{len(QUOTES)} quotes to the database!")

    except ClientError as e:
        print(f"\n✗ Error accessing DynamoDB table: {e.response['Error']['Message']}")
        print(f"Make sure the table '{table_name}' exists and you have proper AWS credentials configured.")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Unexpected error: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    # Get table name from command line argument or use default
    table_name = sys.argv[1] if len(sys.argv) > 1 else 'Quotes'
    seed_quotes(table_name)

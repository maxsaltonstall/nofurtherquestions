#!/usr/bin/env python3
"""
Script to export current speakers from DynamoDB.
"""

import boto3
import json
from botocore.exceptions import ClientError

def export_speakers():
    """Export all speakers from the Speakers table."""
    try:
        dynamodb = boto3.resource('dynamodb')
        table = dynamodb.Table('Speakers')

        response = table.scan()
        speakers = response['Items']

        # Handle pagination if there are many items
        while 'LastEvaluatedKey' in response:
            response = table.scan(ExclusiveStartKey=response['LastEvaluatedKey'])
            speakers.extend(response['Items'])

        # Sort by name for easier reading
        speakers_list = sorted([speaker['name'] for speaker in speakers])

        print(f"Found {len(speakers_list)} speakers:")
        print("-" * 50)
        for speaker in speakers_list:
            print(f"  {speaker}")

        # Also save to a JSON file
        with open('current_speakers.json', 'w') as f:
            json.dump(speakers_list, f, indent=2)

        print(f"\n✓ Exported to current_speakers.json")
        return speakers_list

    except ClientError as e:
        print(f"✗ Error: {e.response['Error']['Message']}")
        return None

if __name__ == '__main__':
    export_speakers()

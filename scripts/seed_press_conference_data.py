#!/usr/bin/env python3
"""
Script to seed the DynamoDB tables for the Press Conference Generator.

Usage:
    python scripts/seed_press_conference_data.py

Seeds 4 tables:
- Speakers: Absurd/surreal individuals giving press conferences
- Topics: Conference topics
- Journalists: Reporter names
- Periodicals: Publication names
"""

import sys
import uuid
import boto3
from botocore.exceptions import ClientError

# Sample data for each table
SPEAKERS = [
    "Urban Cowboy",
    "Ghost of a Victorian Chimney Sweep",
    "Martian Fungal Colony",
    "Sentient Cloud",
    "Time-Traveling Librarian",
    "Disgruntled Refrigerator",
    "Pack of Wolves in a Trench Coat",
    "Quantum Physics Textbook",
    "Disappointed Pigeon",
    "Rogue AI Toaster",
    "Medieval Jester",
    "Confused Philosopher Stone",
    "Telepathic Houseplant",
    "Retired Superhero Sidekick",
    "Interdimensional Accountant"
]

TOPICS = [
    "The Unauthorized Use of Teleportation in School Zones",
    "Dragon Labor Rights and Overtime Regulations",
    "The Rising Cost of Interdimensional Shipping",
    "Werewolf Integration in Corporate America",
    "Time Travel Parking Violations",
    "The Great Potato Uprising of 2087",
    "Vampire Tax Exemptions",
    "Alien Tourism and Its Impact on Local Businesses",
    "The Ethics of Cloning Your Pets",
    "Sentient Robot Voting Rights",
    "The Mysterious Disappearance of All Left Socks",
    "Unicorn Horn Trafficking",
    "The Zombie Housing Crisis",
    "Artificial Gravity Malfunctions in Shopping Malls",
    "The Great Cheese Moon Conspiracy",
    "Mermaid Beach Access Rights",
    "The Economic Impact of Shrink Rays",
    "Bigfoot Celebrity Status and Privacy Concerns",
    "Telekinetic Sports Regulations",
    "The Rise of Sentient Breakfast Cereals",
    "Interdimensional Cable Subscription Fees",
    "The Ethics of Resurrecting Extinct Dance Moves",
    "Wizard Hat Fashion Standards",
    "The Declining Birth Rate of Flying Cars",
    "Cyborg Coffee Addiction Treatment Programs",
    "The Great Gnome Immigration Debate",
    "Haunted Real Estate Market Trends",
    "The Regulation of Personal Force Fields",
    "Laser Sword Safety in Urban Environments",
    "The Mysterious Case of the Singing Mountains"
]

JOURNALISTS = [
    "Zorgon the Questioner",
    "Brenda Moonwhisper",
    "Captain Scribbles McNotebook",
    "Professor Inkfingers",
    "Glimmer Stargazer",
    "Bob the Unnaturally Curious",
    "Lady Penelope Typewriter III",
    "Buzz Lightyear's Cousin Barry",
    "Morticia von Deadline",
    "Chad Thunderquestion",
    "Princess Notebook of the Northern Wastes",
    "Dr. Question McQuestion Face",
    "Sparkles the Inquisitive Unicorn",
    "Grimwald Newsbeard",
    "Luna Satellite-Johnson",
    "Steve (Just Steve)",
    "Xandra the Mind-Reader",
    "Professor Whiskers (Cat Journalist)",
    "Björn Cyberborn",
    "Madame Crystal Reportage",
    "Tony Hawk (Not That One)",
    "Zelda Quillfeather",
    "Commander Press Pass",
    "Mystique Truthseeker",
    "Kevin the Interdimensional Intern",
    "Lady Ada Lovelace-Smith",
    "Sergeant Question Mark",
    "Wilhelmina Notepad-Sterling",
    "Pixel Perfect Anderson",
    "The Ghost of Journalism Past"
]

PERIODICALS = [
    "The Daily Prophecy",
    "Interdimensional Geographic",
    "The Quantum Times",
    "Wizard's Weekly",
    "The Galactic Gazette",
    "Robot Monthly",
    "The Atlantis Tribune",
    "Medieval LinkedIn",
    "The Martian Chronicle (Not the Book)",
    "Bigfoot Quarterly",
    "The Parallel Universe Post",
    "Dragon's Digest",
    "The Mysterious Stranger",
    "Telepathy Today",
    "The Haunted Herald",
    "Cyborg Quarterly",
    "The Enchanted Economist",
    "Time Traveler's Digest",
    "The Meme Street Journal",
    "Unicorn Breeders Magazine",
    "The Plasma Globe",
    "Dimension Hopper's Weekly",
    "The Crystal Ball Chronicles",
    "Zombie Lifestyle Magazine",
    "The Sentient AI Times",
    "Gnome Home & Garden",
    "The Levitating Ledger",
    "Wormhole News Network",
    "The Astral Projection Post",
    "Definitely Not A Cult Newsletter"
]


def seed_table(table_name, items, item_type):
    """
    Seed a DynamoDB table with items.

    Args:
        table_name: Name of the DynamoDB table
        items: List of item names to add
        item_type: Type of item (for display purposes)
    """
    try:
        dynamodb = boto3.resource('dynamodb')
        table = dynamodb.Table(table_name)

        print(f"\nSeeding '{table_name}' table with {len(items)} {item_type}...")

        success_count = 0
        for item_name in items:
            item = {
                'id': str(uuid.uuid4()),
                'name': item_name
            }

            try:
                table.put_item(Item=item)
                success_count += 1
                # Truncate long names for display
                display_name = item_name[:50] + "..." if len(item_name) > 50 else item_name
                print(f"  ✓ Added: {display_name}")
            except ClientError as e:
                print(f"  ✗ Error adding '{item_name}': {e.response['Error']['Message']}")

        print(f"✓ Successfully added {success_count}/{len(items)} {item_type} to {table_name}")
        return success_count

    except ClientError as e:
        print(f"\n✗ Error accessing table '{table_name}': {e.response['Error']['Message']}")
        print(f"Make sure the table exists and you have proper AWS credentials configured.")
        return 0


def main():
    """Seed all four tables with sample data."""
    print("=" * 70)
    print("Press Conference Generator - Database Seeding")
    print("=" * 70)

    total_added = 0

    # Seed Speakers table
    total_added += seed_table('Speakers', SPEAKERS, 'speakers')

    # Seed Topics table
    total_added += seed_table('Topics', TOPICS, 'topics')

    # Seed Journalists table
    total_added += seed_table('Journalists', JOURNALISTS, 'journalists')

    # Seed Periodicals table
    total_added += seed_table('Periodicals', PERIODICALS, 'periodicals')

    print("\n" + "=" * 70)
    print(f"✓ Total items added: {total_added}")
    print("=" * 70)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nSeeding cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Unexpected error: {str(e)}")
        sys.exit(1)

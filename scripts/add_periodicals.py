#!/usr/bin/env python3
"""
Quick script to add periodicals to the database.

Usage:
    python scripts/add_periodicals.py
"""

import sys
import uuid
import boto3

# Almost-real periodicals with subtle absurdity
PERIODICALS = [
    # Twisted versions of real publications
    "The Wall Street Urinal",
    "Cosmopolitan (for Dogs)",
    "Better Homes and Bunkers",
    "People You've Never Heard Of Magazine",
    "National Pornographic",
    "The Onion (Serious Edition)",
    "Forbes List of People Named Forbes",
    "Wired (But Unplugged)",
    "Time Magazine (Always Late Edition)",
    "Sports Oblustrated",
    "Good Housekeeping (Bad Apartment Edition)",
    "Rolling Stone (It Doesn't Actually Roll)",

    # Niche interests taken too far
    "Linoleum Enthusiast Monthly",
    "The Journal of Aggressive Knitting",
    "Doorknob Collector's Quarterly",
    "Beige Paint Review",
    "International Journal of Staring",
    "Professional Lurker Magazine",
    "The Quarterly Review of Sitting Down",
    "Advanced Napkin Folding Studies",
    "The Journal of Unnecessary Punctuation?!",
    "Elevator Small Talk Digest",
    "The Annual Review of Watching Paint Dry",
    "Sidewalk Crack Gazette",
    "The International Journal of People Who Say 'Anyhoo'",

    # Oddly specific publications
    "Left-Handed Scissors Weekly",
    "The Tuesday Chronicle",
    "Third Place Trophy Magazine",
    "Runner-Up Quarterly",
    "The Journal of Mild Inconveniences",
    "Almost News Network",
    "The Somewhat Daily",
    "Occasionally Geographic",
    "The Sort-of Times",
    "Relatively Important People",
    "Mostly True Stories Magazine",
    "The Vaguely Scientific American",
    "Technically Legal Weekly",

    # Professional publications with a twist
    "The Journal of Experimental Lunch Breaks",
    "Procrastinator's Weekly (Next Month's Issue)",
    "The Harvard Business Review (Coloring Book Edition)",
    "The New England Journal of Mediocre Medicine",
    "The Lancet (For Popping Blisters)",
    "Accounting Today (Yesterday Edition)",
    "The American Journal of Not-Quite-Psychology",
    "Architecture Digest (For Indigestion)",
    "The Economist (Budget Edition)",
    "Foreign Policy (Domestic Edition)",

    # Pop culture mashups
    "Buzzfeed (For Actual Bees)",
    "TikTok Clock Magazine",
    "Instagram (But For Telegrams)",
    "LinkedIn (But Make It Personal)",
    "Tinder (For Starting Fires)",
    "Zoom Meeting Weekly (In-Person Edition)",
    "PowerPoint Presentation Monthly",
    "Excel Spreadsheet Enthusiast",
    "Comic Sans Quarterly",

    # Just slightly off
    "The Daily Prophylactic",
    "The Midnight Snack Times",
    "Second Breakfast Quarterly",
    "The Afternoon Nap Chronicle",
    "Brunch O'Clock Magazine",
    "Happy Hour Herald",
    "The Awkward Silence Review",
    "Uncomfortable Eye Contact Weekly",
    "The Small Talk Digest",
    "Passive Aggressive Notes Magazine",

    # Academic-sounding but absurd
    "The Journal of Applied Nonsense",
    "International Review of Looking Busy",
    "Quarterly Journal of Pretending to Work",
    "The Annual Review of Avoiding Responsibility",
    "Studies in Advanced Procrastination",
    "The Journal of Overthinking Things",
    "Applied Awkwardness Quarterly",
    "The Review of Unnecessary Complexity",
    "Journal of Things That Don't Need Journals",
    "The International Society of Making Things Harder Than They Need To Be",

    # Lifestyle magazines with a twist
    "Martha Stewart Living (In Her Shed)",
    "Real Simple (Too Simple)",
    "Women's Health (Men's Edition)",
    "Men's Health (Women's Edition)",
    "Parenting (For Plants)",
    "Teen Vogue (Senior Edition)",
    "GQ (Grumpy Quarterly)",
    "Vanity Fair (But Practical)",
    "Glamour (For Groundhogs)",
    "Elle (For Him)",

    # Food and drink
    "Bon Appétit (Leftovers Edition)",
    "Food & Wine (and Complaining)",
    "Epicurious (But Nervous)",
    "Saveur (But Unsavory)",
    "Cook's Illustrated (With Stick Figures)",
    "Wine Spectator (Beer Edition)",
    "Coffee Snob Monthly",
    "Microwave Gourmet",
    "Gas Station Sushi Review",
    "The Journal of Eating Over the Sink",

    # Tech and science
    "Wired (With Coat Hangers)",
    "Popular Science (Unpopular Edition)",
    "Scientific American (Unscientific Edition)",
    "Discover (But Don't Tell Anyone)",
    "MIT Technology Review (VCR Repair Edition)",
    "IEEE Spectrum (Autism Edition)",
    "The Journal of Things That Beep",
    "Computer World (Abacus Edition)",
    "PC Magazine (For Macs)",
    "Mac Magazine (For PCs)",

    # Entertainment
    "Variety (But Everything's The Same)",
    "The Hollywood Reported",
    "Entertainment Weakly",
    "TV Guide (Radio Edition)",
    "Billboard (Literal Billboards)",
    "Pitchfork (Actual Pitchforks)",
    "Spin (Washing Machine Edition)",
    "Vibe (Bad Vibes Only)",
    "The Source (Wikipedia)",
    "Complex (Made Simple)",

    # News and current events
    "The Weekly Standard (Below Average Edition)",
    "The National Review (Of Restaurants)",
    "Slate (Chalkboard Edition)",
    "Salon (Barbershop Edition)",
    "Vox (But Quiet)",
    "The Intercept (Football Edition)",
    "ProPublica (For Profit)",
    "The Chronicle of Yesterday",
    "Last Week Tonight (This Morning)",
    "The Daily Show (Weekly Edition)",
]


def add_periodicals(periodicals, table_name='Periodicals'):
    """Add periodicals to the database."""
    dynamodb = boto3.resource('dynamodb')
    table = dynamodb.Table(table_name)

    print(f"Adding {len(periodicals)} periodicals to {table_name}...")
    print()

    added = 0
    for periodical in periodicals:
        if not periodical.strip():
            continue

        item = {
            'id': str(uuid.uuid4()),
            'name': periodical.strip()
        }

        try:
            table.put_item(Item=item)
            added += 1
            print(f"  ✓ Added: {periodical}")
        except Exception as e:
            print(f"  ✗ Error adding '{periodical}': {e}")

    print()
    print(f"✓ Successfully added {added}/{len(periodicals)} periodicals")


if __name__ == '__main__':
    add_periodicals(PERIODICALS)

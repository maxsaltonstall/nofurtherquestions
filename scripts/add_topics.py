#!/usr/bin/env python3
"""
Quick script to add topics to the database.

Usage:
    python scripts/add_topics.py "Topic 1" "Topic 2" "Topic 3"

Or edit the TOPICS list in this file and run it.
"""

import sys
import uuid
import boto3

# Add your topics here!
TOPICS = [
    # Mundane confessions
    "I've been microwaving fish in the office break room",
    "I need to admit I've never seen a single episode of that popular show",
    "I've been pronouncing my own name wrong this whole time",
    "I just learned what 'BCC' means in emails",
    "I've been paying for a gym membership I've never used for 8 years",
    "I need to confess I've been faking my interest in craft beer",
    "I don't know the difference between left and right without making an 'L' with my hands",
    "I've been putting the toilet paper roll on backwards on purpose",
    "I just realized I've been tipping servers 60% by accident",
    "I've been spelling my street name wrong on forms for a decade",
    "I need to admit I've been eating salad with my hands",
    "I've been washing my car in the rain to save money",
    "I just learned that the phrase is 'for all intents and purposes'",
    "I've been using dish soap as body wash for two years",
    "I need to confess I can't ride a bike",

    # Dog-related
    "My dog has been ghostwriting my work emails",
    "I need to apologize - my dog is actually three dogs in a trench coat",
    "My dog has been running an underground poker game",
    "I've been taking credit for my dog's ideas at work",
    "My dog is planning to run for local office",
    "I need to admit my dog has been doing my taxes",
    "My dog wrote my college thesis",
    "I've been letting my dog make all major life decisions",
    "My dog has more Instagram followers than I have friends",
    "I need to confess my dog is smarter than me",
    "My dog has been catfishing people online",
    "I've been using my dog as a therapist without a license",
    "My dog has started a book club and excluded me",
    "I need to apologize for my dog's Yelp reviews",
    "My dog is the real CEO of this company",

    # Weird/absurd
    "I've been collecting other people's grocery lists",
    "I need to admit I've never understood how doors work",
    "I've been pretending to understand sports for 30 years",
    "I've been living in the furniture section of IKEA",
    "I need to confess I've been wearing the same outfit for a month",
    "I've been using a leaf blower for all my household chores",
    "I've been keeping a diary from my furniture's perspective",
    "I need to apologize for starting the mannequin challenge in 2016",
    "I've been communicating exclusively through smoke signals",
    "I've been measuring time in 'number of snacks' instead of hours",
    "I need to admit I've never actually seen my own forehead",
    "I've been using a map from 1987 to navigate",
    "I've been attending the wrong office for three weeks",
    "I need to confess I've been eating dessert for breakfast",
    "I've been wearing my shirt inside out as a statement",

    # Supernatural/fantasy
    "My house is haunted but the ghost is really helpful",
    "I've been accidentally summoning demons during my morning routine",
    "I need to admit I sold my soul but got a terrible deal",
    "The crystal ball I bought actually works and I'm terrified",
    "I've been possessed but I get weekends off",
    "My closet is a portal but only to another closet",
    "I need to confess I'm allergic to holy water",
    "I've been communicating with spirits but they're all boring",
    "The fortune cookie I got was too accurate",
    "I need to apologize for waking up the ancient evil",
    "I've been cursed but only mildly inconvenienced",
    "My reflection won't stop giving me unsolicited advice",
    "I need to admit I can see ghosts but they mostly just complain",
    "I've been time traveling but only to Tuesdays",
    "The spell I cast actually worked and now I regret it",

    # More mundane
    "I've been using the same password for everything since 2003",
    "I need to confess I don't know what my job actually is",
    "I've been putting water on my cereal to see if anyone would notice",
    "I just realized I've been going to the wrong dentist",
    "I need to apologize for never learning the alphabet song past 'P'",
    "I've been fake laughing at jokes I don't understand",
    "I need to admit I've been counting on my fingers at work",
    "I've been signing important documents with my non-dominant hand",
    "I just learned how scissors work",
    "I need to confess I've been bringing my lunch in a briefcase",

    # More weird
    "I've been training pigeons to deliver messages but they keep getting lost",
    "I need to apologize for starting a rumor about myself",
    "I've been living exclusively on samples from Costco",
    "I need to admit I've been talking to parking meters",
    "I've been collecting belly button lint as a hobby",
    "I need to confess I've been using a calculator to count to ten",
    "I've been naming all the trees in my neighborhood",
    "I need to apologize for my competitive grocery shopping",
    "I've been keeping a scoreboard of my arguments with inanimate objects",
    "I need to admit I've been having arguments with my GPS",

    # More supernatural
    "I accidentally became a vampire but I'm lactose intolerant",
    "I need to confess I've been communicating with plants (they're mean)",
    "The Ouija board I used gave me a strongly worded letter",
    "I need to apologize - I'm actually a wizard but terrible at it",
    "I've been living with a poltergeist who just reorganizes things",
    "I need to admit I saw Bigfoot but he was disappointing",
    "The aliens who abducted me returned me immediately",
    "I need to confess I'm part werewolf but only part",
    "I've been receiving psychic messages but they're all spam",
    "I need to apologize for awakening an ancient evil (it was napping)",

    # Mix of all styles
    "I've been using my turn signal when walking",
    "I need to admit I've been keeping secrets from my diary",
    "I've been having conversations with my GPS and losing",
    "I need to confess I don't know what my face looks like",
    "I've been arguing with automated phone systems and winning",
    "I need to apologize for my interpretive dance at the DMV",
    "I've been using a crystal ball to predict yesterday's weather",
    "I need to admit I've been lying about being able to parallel park",
    "I've been taking advice from fortune cookies too seriously",
    "I need to confess I've been ghostwriting Yelp reviews for my dog",
    "I've been using meditation to avoid actual responsibilities",
    "I need to apologize for teaching my parrot swear words in multiple languages",
    "I've been having philosophical debates with my toaster",
    "I need to admit I've been using tarot cards to make minor decisions",
    "I've been keeping a running tally of my blinking",
    "I need to confess I've been studying bird law",
    "I've been hosting tea parties for my houseplants",
    "I need to apologize for my unauthorized use of tambourines",
    "I've been collecting rocks with personality",
    "I need to admit I've been consulting my magic 8-ball for medical advice",
    "I've been having dreams about spreadsheets",
    "I need to confess I've been paying someone to water my fake plants",
    "I've been using a dowsing rod to find my car keys",
    "I need to apologize for starting a neighborhood watch of squirrels",
    "I've been keeping a journal written entirely in emojis",
    "I need to admit I've been living by horoscopes from 1987",
    "I've been having seances to contact my past selves",
    "I need to confess I've been rating every conversation I have",
    "I've been using a Ouija board for autocomplete",
    "I need to apologize for naming all my spoons",
    "I've been challenging people to unnecessary duels",
    "I need to admit I've been using a mood ring to make business decisions",
    "I've been keeping bees in my walls intentionally",
    "I need to confess I've been following the wrong calendar this whole year",
]


def add_topics(topics, table_name='Topics'):
    """Add topics to the database."""
    dynamodb = boto3.resource('dynamodb')
    table = dynamodb.Table(table_name)

    print(f"Adding {len(topics)} topics to {table_name}...")
    print()

    added = 0
    for topic in topics:
        if not topic.strip():
            continue

        item = {
            'id': str(uuid.uuid4()),
            'name': topic.strip()
        }

        try:
            table.put_item(Item=item)
            added += 1
            print(f"  ✓ Added: {topic}")
        except Exception as e:
            print(f"  ✗ Error adding '{topic}': {e}")

    print()
    print(f"✓ Successfully added {added}/{len(topics)} topics")


if __name__ == '__main__':
    # Use command line args if provided, otherwise use TOPICS list
    if len(sys.argv) > 1:
        topics = sys.argv[1:]
    else:
        topics = TOPICS

    add_topics(topics)

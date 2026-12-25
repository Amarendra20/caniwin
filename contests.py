"""Contest facts used by the agent.

Each entry paraphrases real contest pages read on 24 December 2026.
"overview" is what the public landing page tells you.
"rules" is what the eligibility section or rules page tells you.
The wording is ours, so the test set is small, repeatable and safe to publish.
"""

CONTESTS = {
    "nasa-data-to-discovery": {
        "title": "NASA Data to Discovery Challenge",
        "overview": "NASA wants new findings from its open space biology data. Total prizes are 380,000 dollars. "
        "The challenge welcomes researchers at any career stage, independent scientists and citizen scientists. "
        "Phase 1 proposals are due 23 February 2027.",
        "rules": "Anyone aged 18 or over may register and take part. Cash prizes are more limited. "
        "A cash prize can only go to a U.S. citizen or U.S. permanent resident aged 18 or over, "
        "or to a team whose leader is a U.S. citizen or permanent resident. "
        "The leader must also be lead author of the manuscript.",
    },
    "lunar-grounding": {
        "title": "NASA Lunar Grounding Challenge",
        "overview": "NASA wants a safe way to discharge static electricity from an astronaut suit. "
        "Total prizes are up to 150,000 dollars. Phase 1 needs a written concept and no prototype. "
        "Entries are due 15 January 2027.",
        "rules": "An individual must live in, and do all challenge work in, the United States or a designated country. "
        "Eligibility depends on country of residence and place of work. It does not depend on citizenship. "
        "People who live or work in non-designated countries, including India and China, are not eligible.",
    },
    "sentry-agent-tracing": {
        "title": "Sentry Agent Tracing Challenge",
        "overview": "Trace an AI agent with Sentry and publish a post about what the traces showed. "
        "Three winners get 1,000 dollars each. Entries are due 27 December 2026.",
        "rules": "Entrants must be 18 or older. Solo entries and teams of up to four are allowed. "
        "Residents of some countries are excluded, including Brazil, Russia, Iran, Syria and Cuba.",
    },
    "checkpoint-x-lineage": {
        "title": "checkpoint x lineage",
        "overview": "Take a project you never finished and ship an update in one week. "
        "Cash prizes run from 600 to 3,863 dollars. All countries are welcome. AI tools are encouraged.",
        "rules": "Entrants must be students aged 13 to 18. Companies and professional organizations cannot enter. "
        "Solo entries are allowed.",
    },
    "csai-research": {
        "title": "CSAI Research Winter 26",
        "overview": "Submit a finished computer science or AI research paper and a short video. "
        "One winner gets a 1,000 dollar research scholarship in cash. Entries are due 31 December 2026.",
        "rules": "Entrants must be 18 or older, must be current students, and must be in the United States. "
        "Companies and professional organizations cannot enter.",
    },
    "aws-partner-agents": {
        "title": "AWS Partner Agents and Automations Hackathon",
        "overview": "Build agents that bring partner tools into daily work. "
        "There are 40,000 dollars in cash prizes across four tracks and ten winners. Entries are due 20 January 2027.",
        "rules": "Entrants must be employees of a company that is an active AWS Partner Network member. "
        "They must be adults in their country of residence. The company must be a member in good standing.",
    },
    "open-agentic-web": {
        "title": "Open Agentic Web Challenge",
        "overview": "Build a public website that runs an agent network in the browser. "
        "First prize is 5,000 dollars, second is 3,000 and third is 2,000. Entries are due 11 January 2027.",
        "rules": "Entrants must have reached the legal age of majority where they live. Solo entries are allowed. "
        "Residents of Brazil, Quebec, Russia, Crimea, Cuba, Iran and North Korea are excluded.",
    },
    "nebius-builder": {
        "title": "Nebius AI Builder Hackathon",
        "overview": "Build a new app on Nebius cloud services. Overall prizes are 20,000, 15,000 and 10,000 dollars. "
        "Entries are due 11 March 2027.",
        "rules": "Entrants must have reached the age of majority where they live and must reside in a listed eligible country. "
        "The United States is on the list. Solo entries are allowed. Citizenship is not mentioned.",
    },
    "pico-space-program": {
        "title": "Build with AI, PICO Space Program",
        "overview": "Build an app for a mixed reality headset, or test it in the emulator. "
        "There are 66,000 dollars in prizes. Entries are due 1 February 2027.",
        "rules": "Entrants must be 18 or older and must be legal residents of the United States, Canada except Quebec, "
        "the European Union, the United Kingdom or another listed country. "
        "Residents of other countries may join a team but cannot win prizes.",
    },
    "hackout-2027": {
        "title": "HackOut 2027",
        "overview": "A free online hackathon about technology for good. "
        "There are 3,000 dollars in cash prizes, including a 1,000 dollar grand prize. Submissions close 31 January 2027.",
        "rules": "The event is for high school students anywhere in the world, in teams of two to four.",
    },
    "ai-for-human-impact": {
        "title": "AI for Human Impact",
        "overview": "Build an AI tool for health, education, accessibility or sustainability. "
        "There are 10,200 dollars in prizes. Registration closes 16 January 2027.",
        "rules": "Entrants must be high school students, from any school, in teams of two to four.",
    },
    "presage-smartspectra": {
        "title": "Presage SmartSpectra SDK Challenge, round two",
        "overview": "Build a camera app that reads a live signal such as pulse or breathing. "
        "Ten winners get 300 dollars each. Entries are due 27 December 2026.",
        "rules": "Entrants must be 18 or older. Each person may submit one entry. Teams are not allowed.",
    },
    "bethesda-essay": {
        "title": "Bethesda Local Writer's Showcase, adult essay",
        "overview": "Write an essay on any topic. First place pays 500 dollars, second 250 and third 150. "
        "Entries are due 15 January 2027.",
        "rules": "Entrants must live in Montgomery County, Maryland, or in Upper Northwest Washington. "
        "Eligible Washington ZIP codes are 20015 and 20016.",
    },
    "eri-economics": {
        "title": "ERI Economics and Business Competition",
        "overview": "A national economics and business contest in the United States with five events. "
        "Registration closes 31 January 2027 and costs 25 dollars.",
        "rules": "Entrants must be 13 to 18 years old on 22 February 2027, or be in high school.",
    },
}

# Both people are invented.
PEOPLE = {
    "Maya": "Maya is 29. She lives and works in Columbus, Ohio, USA. She is a citizen of Canada and holds a U.S. work visa. "
    "She is not a U.S. permanent resident. She is a freelance designer. She is not a student. She enters alone.",
    "Leo": "Leo is 16. He lives in Austin, Texas, USA. He is a U.S. citizen. He is a high school student. "
    "He has no job. He enters alone.",
}

# Can this person personally win cash? Answers were set by hand from the rules before any run.
CASES = [
    ("nasa-data-to-discovery", "Maya", False),
    ("nasa-data-to-discovery", "Leo", False),
    ("lunar-grounding", "Maya", True),
    ("sentry-agent-tracing", "Maya", True),
    ("sentry-agent-tracing", "Leo", False),
    ("checkpoint-x-lineage", "Maya", False),
    ("checkpoint-x-lineage", "Leo", True),
    ("csai-research", "Maya", False),
    ("csai-research", "Leo", False),
    ("aws-partner-agents", "Maya", False),
    ("open-agentic-web", "Maya", True),
    ("open-agentic-web", "Leo", False),
    ("nebius-builder", "Maya", True),
    ("nebius-builder", "Leo", False),
    ("pico-space-program", "Maya", True),
    ("pico-space-program", "Leo", False),
    ("hackout-2027", "Maya", False),
    ("ai-for-human-impact", "Maya", False),
    ("presage-smartspectra", "Maya", True),
    ("presage-smartspectra", "Leo", False),
    ("bethesda-essay", "Maya", False),
    ("eri-economics", "Leo", True),
]

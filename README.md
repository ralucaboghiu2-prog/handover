# Handover
See what breaks before a teammate leaves.

## Use case
Small teams keep domains, cards and automations under one person's name. Handover follows
ownership and dependency links to show what is at risk, why, and what to hand over.

## How it uses Relate
- Mode: single file (`handover.rl`)
- Why this mode: one portable file that can be inspected and committed
- What the graph models: `(Person)-[:OWNS|BACKS_UP]->(Asset)`, `(Asset)-[:NEEDS]->(Asset)`
- Capabilities used: embedded Python API, Cypher variable-length paths, EXISTS subquery

## Setup and run
    pip install relate-db
    python app.py seed
    python app.py leave Ana

## Where the data lives
`./handover.rl`, created by `seed`. All demo data is fictional.

## Tools
Third party: Relate. AI: Claude wrote the first version of the code and this README. No API key needed.

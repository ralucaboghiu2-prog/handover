"""Handover: what breaks if one person leaves? Backed by a Relate graph."""
import argparse
import relate

DB = "./handover.rl"

PEOPLE = ["Ana", "Mihai", "Ioana"]
# id, name, owner, backup
ASSETS = [
    ("card", "Company payment card", "Ana", None),
    ("registrar", "Domain registrar account", "Ana", None),
    ("domain", "Company domain", "Ana", None),
    ("email", "Team email", "Mihai", "Ana"),
    ("hosting", "Web hosting", "Mihai", None),
    ("shop", "Online shop", "Ioana", "Mihai"),
    ("invoices", "Invoice automation", "Ioana", None),
    ("reset", "Password resets", "Mihai", "Ioana"),
]
# (a, b): a stops working if b fails
NEEDS = [
    ("registrar", "card"), ("domain", "registrar"), ("email", "domain"),
    ("hosting", "card"), ("shop", "hosting"), ("shop", "domain"),
    ("invoices", "shop"), ("invoices", "email"), ("reset", "email"),
]

def seed(db):
    db.execute("MATCH (n) DETACH DELETE n")
    for p in PEOPLE:
        db.execute("CREATE (:Person {name: $n})", {"n": p})
    for i, name, owner, backup in ASSETS:
        db.execute("MATCH (p:Person {name: $o}) CREATE (p)-[:OWNS]->(:Asset {id: $i, name: $n})",
                   {"o": owner, "i": i, "n": name})
        if backup:
            db.execute("MATCH (p:Person {name: $b}), (a:Asset {id: $i}) CREATE (p)-[:BACKS_UP]->(a)",
                       {"b": backup, "i": i})
    for a, b in NEEDS:
        db.execute("MATCH (a:Asset {id: $a}), (b:Asset {id: $b}) CREATE (a)-[:NEEDS]->(b)",
                   {"a": a, "b": b})

# Assets the leaver owns that nobody else can cover, then everything that depends on them.
IMPACT = """
MATCH (p:Person {name: $who})-[:OWNS]->(root:Asset)
WHERE NOT EXISTS { MATCH (q:Person)-[:BACKS_UP]->(root) WHERE q.name <> $who }
MATCH path = (hit:Asset)-[:NEEDS*0..6]->(root)
MATCH (o:Person)-[:OWNS]->(hit)
RETURN hit.name AS affected, o.name AS owner, root.name AS cause,
       [n IN nodes(path) | n.name] AS chain
"""

def impact(db, who):
    best = {}
    for row in db.execute(IMPACT, {"who": who}):
        item = (row["affected"], row["owner"], row["cause"], list(row["chain"]))
        if item[0] not in best or len(item[3]) < len(best[item[0]][3]):
            best[item[0]] = item
    return sorted(best.values(), key=lambda x: (len(x[3]), x[0]))

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("command", choices=["seed", "leave"])
    ap.add_argument("who", nargs="?")
    args = ap.parse_args()
    with relate.connect(DB) as db:
        if args.command == "seed":
            seed(db)
            print(f"Seeded {DB}")
            return
        if args.who not in PEOPLE:
            ap.error(f"who must be one of: {', '.join(PEOPLE)}")
        rows = impact(db, args.who)
        print(f"If {args.who} leaves, {len(rows)} assets are at risk\n")
        for name, owner, cause, chain in rows:
            print(f"- {name} (owner: {owner})\n    because: {' -> needs -> '.join(chain)}")
        todo = [r[0] for r in rows if r[1] == args.who and r[0] == r[2]]
        print("\nHand over before they go:", ", ".join(todo) or "nothing")

if __name__ == "__main__":
    main()

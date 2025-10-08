# bridge_client.py
# Usage:
#   python bridge_client.py http://127.0.0.1:8011 3 "digital hubs" "secondary students" "concise, practical"
#   add --json at the end to print raw JSON

import sys, json, urllib.request

def main():
    if len(sys.argv) < 2:
        print("Usage: python bridge_client.py <base> [n] [topic] [audience] [style] [--json]")
        return

    base = sys.argv[1].rstrip("/")
    as_json = "--json" in sys.argv
    n        = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2] != "--json" else 1
    topic    = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != "--json" else None
    audience = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] != "--json" else None
    style    = sys.argv[5] if len(sys.argv) > 5 and sys.argv[5] != "--json" else "concise, original, practical"

    payload = {"n": n, "topic": topic, "audience": audience, "style": style}
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(f"{base}/ideas", data=data, headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=60) as r:
        resp = json.loads(r.read().decode("utf-8"))

    if as_json:
        print(json.dumps(resp, ensure_ascii=False))
        return

    ideas = resp.get("ideas", []) or []
    print("\n".join([f"{i+1}. {x}" for i, x in enumerate(ideas) if x and x.strip()]))

if __name__ == "__main__":
    main()


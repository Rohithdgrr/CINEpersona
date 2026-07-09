"""Quick API test for the recommendation endpoint."""
import urllib.request
import json
import sys

def test_recommend(query="I want a fun comedy movie", limit=3):
    url = "http://127.0.0.1:8000/api/v1/agent/recommend"
    payload = json.dumps({
        "user_id": "test_user",
        "query": query,
        "limit": limit,
    }).encode()

    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})

    try:
        r = urllib.request.urlopen(req, timeout=120)
        data = json.loads(r.read().decode())

        print(f"=== Query: '{query}' ===")
        print(f"Session: {data['session_id']}")
        print(f"Confidence: {data['confidence']}")
        print(f"Understanding: {json.dumps(data['understanding'], indent=2)}")
        print()
        print("Recommendations:")
        for i, m in enumerate(data["recommendations"]):
            print(f"  {i+1}. {m['title']} (score: {m['match_score']}%)")
            print(f"     Poster: {m['poster_url'][:60]}...")
            print(f"     Reason: {m['reason'][:100]}...")
            print()
        print("SUCCESS!")
        return True

    except urllib.error.HTTPError as e:
        body = e.read().decode()
        print(f"HTTP Error {e.code}: {body}")
        return False
    except Exception as e:
        print(f"Error: {e}")
        return False


if __name__ == "__main__":
    query = sys.argv[1] if len(sys.argv) > 1 else "I want a fun comedy movie"
    test_recommend(query)

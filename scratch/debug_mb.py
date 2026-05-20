import requests
import json

url = "https://musicbrainz.org/ws/2/recording"
headers = {
    "User-Agent": "SongAnalyzerDebug/0.1.0 ( anthony@example.com )",
    "Accept": "application/json"
}

# Try query: recording:"Hotel California" AND artist:"Eagles"
query1 = 'recording:"Hotel California" AND artist:"Eagles"'
params1 = {"query": query1, "fmt": "json"}
print("Querying:", query1)
r1 = requests.get(url, headers=headers, params=params1)
print("Status:", r1.status_code)
if r1.status_code == 200:
    data = r1.json()
    print("Count:", data.get("count"))
    recs = data.get("recordings", [])
    print("Found recordings count:", len(recs))
    if recs:
        print("First match:", json.dumps(recs[0], indent=2)[:500])
else:
    print(r1.text)

# Try query: "Hotel California" Eagles
query2 = '"Hotel California" Eagles'
params2 = {"query": query2, "fmt": "json"}
print("\nQuerying:", query2)
r2 = requests.get(url, headers=headers, params=params2)
print("Status:", r2.status_code)
if r2.status_code == 200:
    data = r2.json()
    recs = data.get("recordings", [])
    print("Found recordings count:", len(recs))

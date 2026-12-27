"""Refreshes activity.json from the GitHub API. Needs GITHUB_TOKEN and GITHUB_REPOSITORY_OWNER."""
import json, os, urllib.request
from collections import Counter
from pathlib import Path

Q = '''query($u:String!){user(login:$u){
 contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}
 repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){nodes{primaryLanguage{name}}}}}'''
req = urllib.request.Request('https://api.github.com/graphql',
    json.dumps({'query': Q, 'variables': {'u': os.environ['GITHUB_REPOSITORY_OWNER']}}).encode(),
    {'Authorization': 'Bearer ' + os.environ['GITHUB_TOKEN'], 'Content-Type': 'application/json'})
u = json.load(urllib.request.urlopen(req, timeout=30))['data']['user']
days = [d for w in u['contributionsCollection']['contributionCalendar']['weeks'] for d in w['contributionDays']]
lang = Counter(n['primaryLanguage']['name'] for n in u['repositories']['nodes'] if n['primaryLanguage'])
out = {'days': ' '.join(f"{d['date']}:{d['contributionCount']}" for d in days if d['contributionCount']),
       'end': days[-1]['date'], 'languages': dict(lang.most_common(7))}
assert out['days'], 'no contributions returned; keeping the old picture'
Path(__file__).with_name('activity.json').write_text(json.dumps(out) + '\n')

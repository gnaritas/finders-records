#!/usr/bin/env python3
"""Signage-verify battery for finders-records gallery (t_75bc777c).
OpenRouter gemini-2.5-flash per ampersand-grand-rapids/run_battery.py lineage.
"""
import base64, json, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor

env = {}
for line in open(os.path.expanduser('~/.hermes/.env')):
    line = line.strip()
    if line and '=' in line and not line.startswith('#'):
        k, v = line.split('=', 1); env[k.strip()] = v.strip().strip('"\'')
KEY = env.get('OPENROUTER_API_KEY') or env.get('OPENROUTER_KEY')
if not KEY:
    print('NO OPENROUTER KEY'); sys.exit(2)

Q = ("This is a {desc}. It is one of the Google Maps listing photos of the record/vintage shop "
     "\"Finders Records\" at 128 N. Main St, Bowling Green, OH. Transcribe ALL readable sign/placard "
     "text exactly, letter by letter (partial words are fine if that is all that is visible). "
     "Then output ONE line: 'VERDICT: MATCH' if every visible business name belongs to this shop "
     "(\"Finders\" or \"Finders Records\" or the shop's own genre/placard wording), "
     "'VERDICT: MISMATCH - <the foreign name>' if any sign shows a DIFFERENT business name "
     "(another shop's fascia/branding), or 'VERDICT: NO-SIGNAGE' if no business-name text is visible at all. "
     "A shop's own sign reading just \"FINDERS\" (brand short form of Finders Records) counts as MATCH. "
     "Album/poster/merch text (artist names, prices, 'NEW RELEASE!', 'POP/ROCK') is not business signage.")

ITEMS = [
    ("sign6-exterior", "sign6-vision.jpg", "zoomed crop of the street-level storefront fascia across a main street"),
    ("sign4-newreleases", "sign4-vision.jpg", "zoomed crop of an in-store display placard"),
    ("sign9-library", "sign9-vision.jpg", "zoomed crop of an in-store sign above record bins"),
    ("sign2-bins", "hi-2.jpg", "full interior photo of vinyl record bins in a record store"),
]
HERE = os.environ["TMPDIR"] + "/fr-hires"

def ask(name, fn, desc):
    data = base64.b64encode(open(os.path.join(HERE, fn), 'rb').read()).decode()
    body = {'model': 'google/gemini-3.7-flash', 'temperature': 0.2,
            'messages': [{'role': 'user', 'content': [
                {'type': 'text', 'text': Q.format(desc=desc)},
                {'type': 'image_url', 'image_url': {'url': 'data:image/jpeg;base64,' + data}}]}],
            'max_tokens': 500}
    req = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions',
                                 data=json.dumps(body).encode(),
                                 headers={'Authorization': 'Bearer ' + KEY,
                                          'Content-Type': 'application/json'})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                d = json.load(r)
            txt = d['choices'][0]['message']['content'].strip()
            return name, txt
        except Exception as e:
            print(f"{name}: attempt {attempt+1} failed: {e}", file=sys.stderr)
    return name, "ERROR"

with ThreadPoolExecutor(2) as ex:
    out = dict(ex.map(lambda it: ask(*it), ITEMS))
print(json.dumps(out, indent=1))

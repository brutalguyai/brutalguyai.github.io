# Count Claude (Sonnet 5.5) tokens for files via the free count_tokens endpoint. Baseline = same message with an empty-ish body.
import json, os, sys, glob, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
env = dict(l.strip().split('=', 1) for l in open(os.path.join(HERE, '..', '..', '.env')) if '=' in l and not l.startswith('#'))
def ct(text):
    b = {"model": "claude-sonnet-5-5", "messages": [{"role": "user", "content": text}]}
    r = urllib.request.Request('https://api.anthropic.com/v1/messages/count_tokens', data=json.dumps(b).encode(),
        headers={'x-api-key': env['ANTHROPIC_API_KEY'], 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
    return json.load(urllib.request.urlopen(r, timeout=30))['input_tokens']
base = ct('x') - 1
out = {}
for f in sorted(glob.glob(os.path.join(HERE, 'work', 'tk', '*')) + glob.glob(os.path.join(HERE, 'work', 'out', '*.oui')) + [g for g in glob.glob(os.path.join(HERE, 'work', 'out', '*.json')) if not g.endswith('.log.json')]):
    k = os.path.relpath(f, os.path.join(HERE, 'work')); out[k] = ct(open(f).read()) - base
json.dump({'baseline': base, 'tokens': out}, open(os.path.join(HERE, 'tokens.json'), 'w'), indent=1); print(len(out), 'files, baseline', base)

# Brutal Guy test harness: thesysdev/openui. Same UI request, Claude Sonnet 5.5 writes it as OpenUI Lang (the repo's own
# benchmark system prompt) or as component-tree JSON (same component list + the repo's examples converted by its own
# thesys-c1-converter). Streaming; measures time to first token, total time, output tokens. One run per call.
# usage: python3 ou_harness.py <oui|json> <scenario> <run#>
import json, os, sys, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
env = {}
for l in open(os.path.join(HERE, '..', '..', '.env')):
    if '=' in l and not l.startswith('#'): k, v = l.strip().split('=', 1); env[k] = v
KEY = env['ANTHROPIC_API_KEY']; MODEL = 'claude-sonnet-5-5'
MODE, SC, N = sys.argv[1:4]
SYS = open(os.path.join(HERE, 'system-prompt.txt' if MODE == 'oui' else 'system-json.txt')).read()
P = json.load(open(os.path.join(HERE, 'prompts.json')))[SC]
body = {"model": MODEL, "max_tokens": 8000, "stream": True, "thinking": {"type": "between_tools"}, "system": SYS,
        "messages": [{"role": "user", "content": P}]}
req = urllib.request.Request('https://api.anthropic.com/v1/messages', data=json.dumps(body).encode(),
      headers={'x-api-key': KEY, 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
t0 = time.time(); ttft = None; text = []; usage = {}
with urllib.request.urlopen(req, timeout=170) as r:
    for line in r:
        line = line.decode().strip()
        if not line.startswith('data:'): continue
        ev = json.loads(line[5:])
        if ev['type'] == 'content_block_delta' and ev['delta'].get('type') == 'text_delta':
            if ttft is None: ttft = time.time() - t0
            text.append(ev['delta']['text'])
        elif ev['type'] == 'message_start': usage.update(ev['message']['usage'])
        elif ev['type'] == 'message_delta': usage.update(ev.get('usage', {}))
tot = time.time() - t0
od = os.path.join(HERE, 'work', 'out'); os.makedirs(od, exist_ok=True)
ext = 'oui' if MODE == 'oui' else 'json'
open(os.path.join(od, f'{SC}.{N}.{ext}'), 'w').write(''.join(text))
rec = {"mode": MODE, "scenario": SC, "run": N, "model": MODEL, "ttft": round(ttft or 0, 2), "total": round(tot, 2),
       "out_tokens": usage.get('output_tokens'), "in_tokens": usage.get('input_tokens')}
open(os.path.join(od, f'{SC}.{N}.{ext}.log.json'), 'w').write(json.dumps(rec))
print(json.dumps(rec))

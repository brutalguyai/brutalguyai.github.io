# Brutal Guy test harness: awesome-design-md (VoltAgent). One run per call.
# usage: python3 dm_harness.py <mode: plain|airbnb|linear.app> <run#>
# Emulates "copy DESIGN.md into your project root and tell your agent: build me a page that looks like this"
# by giving the model the file content as a project file. Sonnet 5.5, direct API, streaming.
import json, os, sys, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
env = {}
for l in open(os.path.join(HERE, '..', '..', '.env')):
    if '=' in l and not l.startswith('#'):
        k, v = l.strip().split('=', 1); env[k] = v
KEY = env['ANTHROPIC_API_KEY']; MODEL = 'claude-sonnet-5-5'
MODE, N = sys.argv[1], sys.argv[2]
TASK = ("Build a booking page for 'Stillwater Yoga', a small neighbourhood yoga studio. It needs: a hero with a 'Book a class' "
        "button; this week's class schedule (8 classes, each with day, time, class name, teacher, level and spots left, with a "
        "Book button); a booking form (name, email, class, date, number of people) with basic validation and a confirmation "
        "message; 3 membership plans with prices in INR; a short FAQ. Output ONE self-contained index.html (inline CSS and JS, "
        "no external images or libraries). Reply with only the HTML.")
if MODE == 'plain':
    content = TASK
else:
    dm = open(os.path.join(HERE, 'work', 'design', MODE + '.DESIGN.md')).read()
    content = ("Project files:\n<file path=\"DESIGN.md\">\n" + dm + "\n</file>\n\n" + TASK +
               "\n\nBuild me a page that looks like this (follow DESIGN.md).")
body = {"model": MODEL, "max_tokens": 20000, "stream": True, "thinking": {"type": "between_tools"}, "messages": [{"role": "user", "content": content}]}
req = urllib.request.Request('https://api.anthropic.com/v1/messages', data=json.dumps(body).encode(),
      headers={'x-api-key': KEY, 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
t0 = time.time(); text = []; usage = {}; stop = None
with urllib.request.urlopen(req, timeout=170) as r:
    for line in r:
        line = line.decode().strip()
        if not line.startswith('data:'): continue
        ev = json.loads(line[5:])
        if ev['type'] == 'content_block_delta' and ev['delta'].get('type') == 'text_delta': text.append(ev['delta']['text'])
        elif ev['type'] == 'message_start': usage.update(ev['message']['usage'])
        elif ev['type'] == 'message_delta': usage.update(ev.get('usage', {})); stop = ev['delta'].get('stop_reason')
html = ''.join(text)
if '```' in html: html = html.split('```html')[-1].split('```')[0] if '```html' in html else html.split('```')[1]
od = os.path.join(HERE, 'work', 'out', f'{MODE}_{N}'); os.makedirs(od, exist_ok=True)
open(os.path.join(od, 'index.html'), 'w').write(html)
json.dump({"mode": MODE, "run": N, "model": MODEL, "secs": round(time.time() - t0, 1), "stop": stop, "usage": usage,
           "prompt": content if MODE == 'plain' else content[-900:]}, open(os.path.join(od, 'log.json'), 'w'), indent=1)
print(MODE, N, 'secs', round(time.time() - t0, 1), 'stop', stop, 'in', usage.get('input_tokens'), 'out', usage.get('output_tokens'), 'bytes', len(html))

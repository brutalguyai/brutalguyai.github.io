# Brutal Guy test harness: obra/superpowers vs plain Claude. Resumable agent loop (the laptop shell allows ~3 min per call).
# usage: python3 sp_harness.py <sp|plain> <run#>     -> runs up to ~140 s, saves state, prints CONTINUE or DONE
# Emulates Claude Code + the superpowers plugin: SessionStart context (using-superpowers SKILL.md, as hooks/session-start injects it),
# a Skill tool listing every superpowers skill by name + description, plus bash / write_file / read_file in a private project folder.
# No subagent (Task) tool is provided in either mode. A scripted user answers questions with the same fixed replies in both modes.
import json, os, re, subprocess, sys, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
env = {}
for l in open(os.path.join(HERE, '..', '..', '.env')):
    if '=' in l and not l.startswith('#'): k, v = l.strip().split('=', 1); env[k] = v
KEY = env['ANTHROPIC_API_KEY']; MODEL = 'claude-sonnet-5-5'
MODE, N = sys.argv[1], sys.argv[2]
RUN = os.path.join(HERE, 'work', f'{MODE}_{N}'); PROJ = os.path.join(RUN, 'project'); os.makedirs(PROJ, exist_ok=True)
STATE = os.path.join(RUN, 'state.json'); SK = os.path.join(HERE, 'superpowers', 'skills')
MAX_TOKENS_RUN, MAX_TURNS = 600_000, 80
TASK = open(os.path.join(HERE, 'task.txt')).read()
REPLIES = ["Sounds good. You decide the details; go with your recommendation.",
           "Yes, approved. Please go ahead and build it all the way, with tests.",
           "Please finish the build now without asking me more questions."]
def skills():
    out = []
    for d in sorted(os.listdir(SK)):
        t = open(os.path.join(SK, d, 'SKILL.md')).read(); m = re.search(r'description:\s*(.+)', t)
        out.append((d, m.group(1).strip() if m else ''))
    return out
SYS = ("You are a coding agent working in the user's project folder (the current directory for bash). "
       "Use the tools to read, write and run code. Python 3 and pytest are available. Be concise in messages to the user.")
TOOLS = [
 {"name": "bash", "description": "Run a bash command in the project folder (60 s timeout). Returns stdout+stderr.",
  "input_schema": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}},
 {"name": "write_file", "description": "Write a file (path relative to the project folder).",
  "input_schema": {"type": "object", "properties": {"path": {"type": "string"}, "content": {"type": "string"}}, "required": ["path", "content"]}},
 {"name": "read_file", "description": "Read a file (path relative to the project folder).",
  "input_schema": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}]
if MODE == 'sp':
    TOOLS.append({"name": "Skill", "description": "Load a skill's full instructions. Available skills:\n" +
                  "\n".join(f"- superpowers:{n}: {d}" for n, d in skills()),
                  "input_schema": {"type": "object", "properties": {"skill": {"type": "string"}}, "required": ["skill"]}})
def first_user():
    if MODE != 'sp': return TASK
    us = open(os.path.join(SK, 'using-superpowers', 'SKILL.md')).read().rstrip('\n')
    ctx = ("<system-reminder>SessionStart hook additional context: <EXTREMELY_IMPORTANT>\nYou have superpowers.\n\n**Below is the full content of your "
           "'superpowers:using-superpowers' skill - your introduction to using skills. For all other skills, use the 'Skill' tool:**\n\n" + us +
           "\n</EXTREMELY_IMPORTANT></system-reminder>\n\n")
    return ctx + TASK
def safe(p):
    full = os.path.realpath(os.path.join(PROJ, p))
    if not full.startswith(os.path.realpath(PROJ)): raise ValueError('path outside project')
    return full
def run_tool(name, inp):
    try:
        if name == 'bash':
            r = subprocess.run(inp['command'], shell=True, cwd=PROJ, capture_output=True, text=True, timeout=60)
            return (r.stdout + r.stderr)[-6000:] or '(no output)'
        if name == 'write_file':
            f = safe(inp['path']); os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'w').write(inp['content']); return 'written'
        if name == 'read_file': return open(safe(inp['path'])).read()[-12000:]
        if name == 'Skill':
            n = inp['skill'].split(':')[-1].strip(); p = os.path.join(SK, n, 'SKILL.md')
            return open(p).read() if os.path.exists(p) else f'Unknown skill {n}'
    except subprocess.TimeoutExpired: return 'ERROR: command timed out after 60 s'
    except Exception as e: return f'ERROR: {e}'
st = json.load(open(STATE)) if os.path.exists(STATE) else {"messages": [{"role": "user", "content": first_user()}], "usage": {"input": 0, "output": 0, "cache_read": 0, "cache_write": 0}, "turns": 0, "replies": 0, "events": [], "done": False, "secs": 0.0}
if st['done']: print('DONE'); sys.exit()
t0 = time.time()
while time.time() - t0 < 140:
    msgs = st['messages']
    body = {"model": MODEL, "max_tokens": 16000, "system": SYS, "tools": TOOLS, "messages": msgs, "thinking": {"type": "between_tools"}}
    # cache the conversation prefix
    last = msgs[-1]
    if isinstance(last['content'], list) and last['content']: last['content'][-1]['cache_control'] = {"type": "ephemeral"}
    req = urllib.request.Request('https://api.anthropic.com/v1/messages', data=json.dumps(body).encode(),
          headers={'x-api-key': KEY, 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
    ts = time.time()
    r = json.load(urllib.request.urlopen(req, timeout=170))
    if isinstance(last['content'], list) and last['content']: last['content'][-1].pop('cache_control', None)
    u = r['usage']; st['usage']['input'] += u.get('input_tokens', 0); st['usage']['output'] += u.get('output_tokens', 0)
    st['usage']['cache_read'] += u.get('cache_read_input_tokens', 0) or 0; st['usage']['cache_write'] += u.get('cache_creation_input_tokens', 0) or 0
    st['turns'] += 1; st['secs'] += time.time() - ts
    content = r['content']
    msgs.append({"role": "assistant", "content": content})
    calls = [c for c in content if c['type'] == 'tool_use']
    for c in content:
        if c['type'] == 'text': st['events'].append({"turn": st['turns'], "type": "text", "text": c['text'][:4000]})
    if calls:
        res = []
        for c in calls:
            out = run_tool(c['name'], c['input'])
            st['events'].append({"turn": st['turns'], "type": "tool", "name": c['name'], "input": {k: (v[:3000] if isinstance(v, str) else v) for k, v in c['input'].items()}, "out": out[:1500]})
            res.append({"type": "tool_result", "tool_use_id": c['id'], "content": out})
        msgs.append({"role": "user", "content": res})
    else:
        if st['replies'] < len(REPLIES) and r.get('stop_reason') == 'end_turn' and st['turns'] < MAX_TURNS:
            rep = REPLIES[st['replies']]; st['replies'] += 1
            st['events'].append({"turn": st['turns'], "type": "user", "text": rep}); msgs.append({"role": "user", "content": rep})
        else: st['done'] = True
    tot = st['usage']['input'] + st['usage']['output'] + st['usage']['cache_read'] + st['usage']['cache_write']
    if tot > MAX_TOKENS_RUN or st['turns'] >= MAX_TURNS: st['done'] = True; st['events'].append({"type": "cap", "tokens": tot, "turns": st['turns']})
    json.dump(st, open(STATE, 'w'))
    if st['done']: break
tot = sum(st['usage'].values())
print(('DONE' if st['done'] else 'CONTINUE'), MODE, N, 'turns', st['turns'], 'tokens', tot, 'replies', st['replies'], 'api_secs', round(st['secs']))

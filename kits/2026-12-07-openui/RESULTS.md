# RESULTS: thesysdev/openui (Dec 7 2026)
Repo: https://github.com/thesysdev/openui (19,654 stars; #10 on GitHub Trending today, +1,056 today; #7 this week, +3,232). Captured Dec 7 (episodes/_scout/2026-12-07/trending_daily.html).
What it is: a "Generative UI" framework. Instead of replying with text, the AI writes OpenUI Lang, a compact line-based UI language, and the app renders it (tables, charts, forms). For people building AI chat apps.
Claims tested (README): "OpenUI Lang uses up to 67% fewer tokens than JSON"; comparison table "Tokens 1x vs 3x" and "Latency (60 tok/s) 4.9s vs 14.2s".

## How their benchmark works (benchmarks/README.md, read Dec 7)
- "The LLM always generates OpenUI Lang, then the parsed AST is projected into the other three formats." The JSON files were converted, not written by a model.
- The sample JSON files are pretty-printed (2-space indents, one value per line).
- Latency is "estimated decode latency at a fixed 60 tokens/second", not timed.
- Tokens counted with OpenAI's tiktoken (gpt-5 encoder).

## My test (Claude Sonnet 5.5, Dec 7)
1. Their 7 sample UIs, Claude tokenizer (count_tokens): OpenUI 7,783 vs their pretty JSON 15,170 (-48.7%) vs the same JSON minified 9,397 (-17.2%). Max per screen vs pretty: contact-form -62%.
2. Real generation: their 7 prompts, 3 runs each, OpenUI Lang (their own system prompt) vs component-tree JSON (same component list + their 4 examples converted by their own converter). 42 runs, ou_harness.py, streaming, timed.
   - Claude wrote the JSON minified (0/21 indented).
   - Output tokens total: OpenUI 19,175 vs JSON 20,774 (OpenUI -7.7%).
   - Generation time (total minus time-to-first-token), all 21: OpenUI 107.7 s vs JSON 108.7 s. Median total per screen 6.65 s vs 7.42 s.
   - Valid output: OpenUI 21/21 parsed by their own parser with 0 errors and 0 unresolved refs; JSON 16/21 (5 invalid: dashboard 1+2, settings-panel 1+2, e-commerce 3, all mismatched closing brackets at the end).
3. Same UI, Claude's 21 OpenUI outputs converted to JSON with their converter: OpenUI 19,133 vs pretty JSON 41,353 (-53.7%) vs minified 24,664 (-22.4%).

## Caveats
- One model (Sonnet 5.5), 3 runs per screen; the JSON prompt is my construction (their component list + their examples in JSON).
- Generated screens differ in content between runs and formats, so token totals compare whole answers, not identical UIs (point 3 covers identical UIs).

## Verdict: HALF-TRUE (in my test)
"67% fewer tokens" holds only against pretty-printed JSON; against JSON written by Claude it was ~8% fewer, and it was not faster (108 s vs 109 s). The real plus nobody leads with: 21/21 OpenUI answers parsed, 5/21 JSON answers were broken.

# RESULTS: VoltAgent/awesome-design-md (Dec 7 2026)
Repo: https://github.com/VoltAgent/awesome-design-md @ 7bbe41f (2026-12-06). 136,085 stars; #2 on GitHub Trending weekly, +5,939 stars this week (captured Dec 7, episodes/_scout/2026-12-07/trending_weekly.html).
What it is: a free collection of 134 DESIGN.md files, plain-text notes on how a brand's website looks (colours, type, buttons, spacing), "extracted from real websites".
README claim (quoted): "Copy a DESIGN.md into your project, tell your AI agent 'build me a page that looks like this,' and generate high-quality UI that stays visually consistent with the design language." / "any AI coding agent or Google Stitch instantly understands how your UI should look."

## Test
- Mini project: booking page for "Stillwater Yoga" (hero, 8-class weekly schedule with spots left, booking form with validation + confirmation, 3 INR plans, FAQ), one self-contained index.html.
- Model: claude-sonnet-5-5 via the API (dm_harness.py), no thinking, same task text every run. DESIGN.md runs get the file as a project file plus the README's phrase "Build me a page that looks like this (follow DESIGN.md)". This emulates an agent reading the file; I did not test Claude Code, Cursor or Stitch themselves.
- 9 runs: 3 plain (no file), 3 with design-md/airbnb/DESIGN.md, 3 with design-md/linear.app/DESIGN.md.
- Measured with Playwright (measure.js, val.js, ok.js): every colour actually rendered on screen (text, background, border), fonts, form behaviour, console errors, phone width.

## Numbers
| | plain (3) | Airbnb file (3) | Linear file (3) |
|---|---|---|---|
| Rendered colours that come from the brand file | 8-12% (vs Airbnb tokens) | **100% / 100% / 100%** (11, 12, 12 colours) | **100% / 100% / 100%** (12, 15, 14 colours) |
| Font asked for first | Georgia | 'Airbnb Cereal VF' 3/3 | 'Linear Display' 3/3 |
| Pages that load any font file (@font-face / font link) | 0/3 | 0/3 | 0/3 |
| Booking form: rejects bad email "asha@" | 3/3 | 3/3 | 3/3 |
| Booking form: valid Monday booking shows "You're booked" | 3/3 | 3/3 | 3/3 |
| JS errors | 0 | 0 | 1 run (linear 2: "Cannot set properties of null", booking still worked) |
| Horizontal scroll at 390 px phone width | 0/3 | 0/3 | 0/3 |
| Input tokens per request | 186 | 13,099 | 10,947 |
| Total tokens per page (avg) | 10,600 | 25,707 | 25,675 (= 2.4x plain) |
| Time per page (avg) | 54.8 s | 66.6 s | 74.6 s |

- The DESIGN.md files themselves say the brand fonts are not available: airbnb "Airbnb Cereal VF and Circular are unavailable, **Inter** is the closest open-source substitute"; linear "Linear's custom typeface isn't publicly distributed ... Inter ... is the closest free substitute". The pages list Inter in the fallback stack but load no font, so the page shows whatever the viewer's computer has (e.g. Segoe UI on Windows).
- The look is the brand's (Airbnb pink #ff385c pill buttons; Linear near-black + lavender #5e6ad2), i.e. someone else's brand, not the studio's.
- Screenshots: shots/*_desk.png, *_mob.png, *_ok.png, cmp1.png.

## Verdict: LEGIT* (in my test)
Colours: exactly as promised, 6/6. Catches: the brand font never shows (0/6 load it, the file says it's unavailable), ~2.4x tokens per page, it gives you another company's look, function is unchanged (the plain pages worked just as well).

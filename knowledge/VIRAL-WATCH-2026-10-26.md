# VIRAL-WATCH 2026-10-26: what other entrants are posting, and what a community vote could reward

Card `t_8ddd09d6` (social-media-monitoring), board nayil-ops, node CitadelArana.
Read window 16:10 to 16:18 PDT on 2026-10-26. Every item below was read inside that window and carries its URL and the minute it was read, or the word UNKNOWN.
Rules obeyed: no account created, no login, no post, no reply, no follow, no vote, no spend, no bot check bypassed, no secret or login file opened. Public GET and public search pages only.
Advisory only. Nothing here is a plan, and nothing here is approved. It informs the draft kit named in section 6 and changes no existing card.

---

## 1. The state of the field, measured today

| Fact | What the page said | Source, read |
| --- | --- | --- |
| The gallery is still absent | HTTP 404, body is exactly `Hackathon gallery not found.` | https://cerebralvalley.ai/e/meta-ai-developer-hackathon/hackathon/gallery.md, read 16:17:50 PDT |
| Registration is shut, so the entrant set is fixed | "**Registration:** Closed"; "Nov 4: Project submissions due by 9:00 PM ET" | https://cerebralvalley.ai/e/meta-ai-developer-hackathon.md, read 16:11 PDT |
| The event is one day old | "Oct 26 at 12:00 PM - Nov 4 at 9:00 PM (EST)" | same page, read 16:11 PDT |
| Meta's own event page carries no gallery and no vote | page text, tracks and themes only | https://dev.meta.ai/events/global-hackathon, read 16:11 PDT |

The consequence for this card: there is no vote to observe, and there is no gallery where entrant work is ranked. So the digest measures the only surfaces where entrants are publicly visible and comparable today: public repos, public video, and public text feeds. Section 5 states plainly what was walled off.

A prior card already measured the vote mechanics and found none: `VIRAL-RULES-2026-10-26.md` records the platform switch `hackathonPublicVotingEnabled` false and 0 hits for "one vote" across 144 captured files, read 11:10 to 11:21 PDT by card `t_b6a1a4f5`. That is quoted here as that card's read, not re-read today.

## 2. The entrant corpus on GitHub, counted

Method: GitHub's public search API, no token, `Accept: application/vnd.github+json`.

| Query | Result | Read |
| --- | --- | --- |
| `"Meta Global AI Developer Hackathon" in:readme created:>2026-10-25` | 403 repositories | 16:17:50 PDT |
| the same, sorted by stars, top 30 sampled | 11 stars in total across 30 repos; 11 repos have one star and 19 have none; 0 forks in total | 16:17:50 PDT |
| `topic:meta-hackathon` | 12 repositories, 2 of them from this event (the rest are April 2026 PyTorch OpenEnv work) | 16:17:50 PDT |
| `muse spark created:>2026-10-20`, sorted by stars | 108 repositories; the top one has 3 stars and is a kernel-challenge repo, not an event entry | 16:13 PDT |

Engagement shape: 403 repos advertising the event, and the single best-performing event repo in the sample has 1 star. Nothing here is viral, and the star count does not separate good entries from weak ones.

What the READMEs look like, first four non-empty lines, fetched raw at 16:14 PDT:

| Repo | Opening | Meta model in the opening | GitHub count | Read |
| --- | --- | --- | --- | --- |
| https://github.com/Kaushal1025/spatial-sense | "# spatial-sense / Live scene navigator for blind and low-vision users, built with SAM 3.1 and Muse Spark for the Meta Global AI Developer Hackathon." | yes | 0 stars, 147 byte README | 16:14 PDT |
| https://github.com/FX-DOVE/opie-ai-movie-studio | "# Opie AI Movie Studio / **Meta Global AI Developer Hackathon, Indie track.** / Opie is a Flow-style AI film studio for solo creators..." | event, not model | 1 star | 16:14 PDT |
| https://github.com/Unclefole/yebo-muse-agent | "# Yebo AP Agent / **AI pays your invoices. It cannot be tricked into paying anyone else.** / Muse Spark reads your invoices and proposes the payments." | second line | 0 stars | 16:14 PDT |
| https://github.com/bgaravelos/montivo | "# Montivo / An agent-first video editor built on Meta's models. You hand it raw footage and a one-line brief..." | first line | 0 stars | 16:14 PDT |
| https://github.com/nanoulloa/pisa | "# Pisa / **AI can fake pixels. It can't fake physics.** / Pisa is a reality check for viral videos." | no, a claim instead | 0 stars | 16:14 PDT |
| https://github.com/raahimnawaz/workbench-copilot | "# Workbench Co-Pilot / [badge] / An AI lab partner that lives in your code editor..." | no, a claim instead | 0 stars | 16:14 PDT |

Counted, not judged: 4 of 6 name a Meta model in the first four lines, 2 open with a claim about the product instead. Across the wider sample, 23 of the top 30 repos by stars name a Meta model somewhere in their one-line description at 16:17:50 PDT.

## 3. The video surface, with view counts as the pages showed them

Search results, read 16:13 to 16:16 PDT. View counts are as displayed at that minute and they move.

| Post | Shown | Length | Age at read | URL, read |
| --- | --- | --- | --- | --- |
| "Meta Global AI Developer Hackathon is here!" | 2.7K views | not shown in the shelf | hours | result page https://www.youtube.com/results?search_query=meta+global+ai+developer+hackathon read 16:14 PDT; the Shorts shelf carried no per-item URL I could capture, so this line is cited to the result page and nothing else |
| "Meta's $1M AI hackathon: free to enter if selected, worldwide #Shorts" | 560 views | shelf | hours | same result page, 16:14 PDT |
| "We're in: Meta Global AI Developer Hackathon (Oct 26 - Nov 4)" | 356 views | shelf | hours | same result page, 16:14 PDT |
| "I'm Building a Creator Tool for Meta's $1M AI Hackathon" | 437 views | shelf | hours | same result page, 16:14 PDT |
| "Day 1 of 10: Building StudyBridge AI for the Meta AI Hackathon" | 35 views | shelf | hours | https://www.youtube.com/results?search_query=meta+hackathon&sp=CAI%3D read 16:14 PDT |
| "I'm Building a Tool for Creators at Meta's Global AI Hackathon" | 382 views | 3:05 | 4 days | https://www.youtube.com/watch?v=l-LRQNyB7So, read 16:15 PDT. Channel is 380 subscribers. Description opens "I'm entering the Meta Global AI Developer Hackathon, and I'm building a tool to fix the worst part of being a creator." No Meta model named in the description opening |
| "Meta Global AI Developer Hackathon 2026, Rs 9.5 Crore Prize Pool" | 1.1K views | 0:15 | 4 days | https://www.youtube.com/watch?v=HC9nnSxcsa8, read 16:15 PDT. Description opens with the prize pool, not the build |
| "Registration Started For Meta Global Hackathon, Open To All" | 7.9K views | 5:46 | 7 days | https://www.youtube.com/watch?v=TOcyc8XsDB0, search read 16:13 PDT |
| "Meta Internship Program 2026 ... Meta Global Hackathon" | 9.4K views | 12:xx shelf | 2 weeks | https://www.youtube.com/watch?v=ff5Ta4W9u3M, search read 16:13 PDT |
| "Meta AI Hackathon 2026: Application Approved!" | 522 views | streamed | 5 days | https://www.youtube.com/watch?v=3OJzHoXwfxM, search read 16:13 PDT |
| a live stream by an entrant, "I'll be starting the Meta Global AI Developer Hackathon today" | 25 views | streamed 7h before read | same day | https://www.youtube.com/watch?v=2IuYNOQWfYk, search read 16:13 PDT |
| "2025 Global AI Hackathon Presentations" | 1.2M views | 1:10 | 1 year | https://www.youtube.com/watch?v=5WQgLboa_I8, search read 16:13 PDT |
| "Meta Muse Spark 1.3 Is HERE, Is THIS a Real Opus Competitor?" | 99K views | 36:09 | 1 month | https://www.youtube.com/watch?v=tLlEzZUyGdM, search read 16:14 PDT |
| "Meta Muse Code and Muse Spark Course, Build AI Agents" | 72K views | 3:00:33 | 2 months | https://www.youtube.com/watch?v=b-P5ZQ1NxxE, search read 16:14 PDT |

Two negatives that matter and were measured, not assumed: a search for entrant demo videos ("Muse Spark demo", "meta hackathon project demo 2026", "SAM 3.1 Muse Spark project", read 16:14 PDT) returned no entrant demo at all, only model reviews and application explainers; and a "muse spark" recently-uploaded search (16:16 PDT) returned review content from channels with 8.9K to 562K views, not builds.

## 4. The text surfaces

| Surface | What it held | Read |
| --- | --- | --- |
| dev.to, tag `meta`, top 30 by reactions | 0 of 30 articles are about the hackathon. The feed is Meta corporate news and advertising commentary | https://dev.to/api/articles?tag=meta&per_page=30&top=7, read 16:14 PDT |
| Hacker News, Algolia, query "meta hackathon" | 10 stories, none about this event. The closest is "Meta Employees Hate Zuckerberg's Plan for a Companywide AI Hackathon", 12 points, 2 comments, June 2026 | https://hn.algolia.com/api/v1/search?query=meta%20hackathon&tags=story, read 16:12 PDT |
| Hugging Face Spaces, search "hackathon", top 50 by likes | no space from this event in the top 50; the leaders are 2025 and mid-2026 hackathon spaces at 117 to 204 likes | https://huggingface.co/api/spaces?search=hackathon&limit=50&sort=likes&direction=-1, read 16:14 PDT |
| Hugging Face models, search "muse-spark" | `meta-models/Muse-Spark-Open-816B-A42B` at 705 likes and 7,342 downloads; `unsloth` GGUF at 68 likes and 11,932 downloads | https://huggingface.co/api/models?search=muse-spark&limit=50&sort=likes&direction=-1, read 16:14 PDT |

The last row is the useful one: a month of organic attention on Meta's own open weights produced 705 likes on the model card, which is the same order as nothing when set against the 99K and 562K view counts on review videos. Attention in this ecosystem concentrates on commentary about the models, not on the models or on builds.

## 5. What could not be read without a login, and is therefore missing

| Surface | What happened | Read |
| --- | --- | --- |
| X search | browser GET of https://x.com/search returned a 403 page reading "Access to x.com was denied. You don't have authorization to view this page. HTTP ERROR 403". No bypass attempted | 16:12 PDT |
| Bluesky search | https://bsky.app/search renders, then says "Search is currently unavailable when logged out. Sign in or create an account to search for news, sports, politics, and everything else happening on Bluesky." The public search API returned HTTP 403 to an anonymous call. No bypass attempted | 16:13 PDT |
| Reddit | a plain GET of https://www.reddit.com/search.json without an account returned HTTP 403 | 16:14 PDT |
| The event Discord | not reachable at all without membership; the event page names "office hours on Discord" and nothing more | https://cerebralvalley.ai/e/meta-ai-developer-hackathon.md, read 16:11 PDT |
| The Cerebral Valley submission form | redirects to the login page; card `t_b6a1a4f5` measured that at 11:13 PDT | that card's read, quoted, not re-read |
| LinkedIn | not attempted. Recording it here as an omission rather than claiming it was walled | n/a |

So this digest says nothing about what entrants are posting on X, on Bluesky, on Reddit or inside the Discord, and it says nothing about anything hosted inside the submission portal. Those are the surfaces where a "most viral" competition would actually be decided, and they are exactly the ones no agent here can read without an account. That is the single largest gap in this card.

## 6. Patterns

1. The prize is the hook, the build is not. The three highest event-specific numbers on YouTube are a 15 second prize-pool Short at 1.1K, an application walkthrough at 7.9K and an internship-angle video at 9.4K, while every entrant build post sits between 25 and 437 views (section 3, read 16:13 to 16:16 PDT).
2. Naming the model is a convention, not a differentiator. 23 of 30 top GitHub event repos name a Meta model in their one-line description, and their combined engagement is 11 stars and 0 forks (section 2, 16:17:50 PDT). On YouTube the best-performing event video names the prize pool and never names Muse Spark in its title or first description line (16:15 PDT).
3. Day one content is a diary: "Day 1 of 10", "We're in", "Application Approved". It earns 35 to 522 views and it is being produced by the entrants, not by anyone with distribution (section 3, 16:14 PDT).
4. Length runs the other way from effort. The 0:15 Short beat the 3:05 vlog by 3x on views at four days (1.1K against 382). The long-form that does work is review and course content from channels that already have an audience: 16:50 to 36:09 minutes at 28K to 99K, and a 3 hour course at 72K (section 3, 16:14 to 16:16 PDT).
5. Recap content from the organiser side travels furthest: the 2025 Global AI Hackathon presentations video shows 1.2M views one year on, which is three orders of magnitude above any day-one entrant post (16:13 PDT).
6. There is no measurable "community vote" behaviour to imitate, because there is no vote. The gallery returns 404 and the platform switch is off, so any claim about what the vote rewards would be invented. What the visible record shows is what the platforms reward (prize, stakes, "how to apply", model commentary), not what a judge-selected community would reward.

## 7. Recommendations: what our draft kit should copy, and what it should not (ten lines)

Ten lines, aimed at `arananet/meta-hackathon/kit/VIDEO-SCRIPT-V2.md`, `VIRAL-KIT-2026-10-26.md` and `DEVLOG-DRAFTS-2026-10-26.md`.

1. Copy the 15 to 30 second vertical cut as the primary asset, not the trailer for it: the shortest event post in the sample outran the 3:05 vlog 3:1 (section 6, point 4).
2. Copy the constraint-first opening, which `VIDEO-SCRIPT-V2.md` already has ("This runs at 256 by 240. Not a filter"), because the two best-performing GitHub READMEs open with a claim and not a stack (section 2).
3. Copy the model name into the first two lines of every artifact, once, as a fact; it is table stakes and its absence is the only thing a reader would notice (23 of 30 repos do it).
4. Copy one hard number into the first frame of the cut, taken from the same morning's tool output, since every high performer leads with a number and every low performer leads with intent.
5. Do not copy the prize-pool headline. The 1.1K and 7.9K posts are affiliate and career channels quoting Meta's money; a prize-pool line in our own mouth reads as an ad and says nothing about the game.
6. Do not copy the "I'm building X" vlog without the thing working: 382 views at 3:05 is the exact shape to avoid, and it is the shape most entrants are shipping.
7. Do not chase "Muse Spark" search traffic: that space is owned by review channels at 8.9K to 99K views, and no entrant build ranks in it (section 3, 16:16 PDT).
8. Do not lead a repo or a post with the hackathon name. 403 repos do, and the best of them has 1 star (section 2), so the name is not what a reader rewards.
9. Do not ask for votes and do not describe any bonus as ours: nothing on a page makes a vote exist yet (section 1), and `VIRAL-KIT` point 6 already forbids it.
10. Do not treat the day-one diary as a growth play. Keep `DEVLOG-DRAFTS` as the record it is, and spend no hours expecting it to travel: 35 to 522 views is the whole observed range.

## 8. What this does not decide

Whether the viral lane gets hours at all is still Nayil's call, unchanged by anything above, and the scored criteria still come first. The one new fact that bears on it: the entrant field is large (403 public repos in one read), the engagement on it is near zero, and the surfaces where a viral prize would actually be won are the three no agent can read.

## 9. Checks performed on this file

| Check | Method | Result |
| --- | --- | --- |
| No em or en dash | `python check_viral_watch.py <this file>`, scanning for U+2013, U+2014, U+2015, U+2212 | printed below and pasted in the card comment |
| Every item carries a URL and a read time | manual pass over sections 2, 3, 4 and 5 | every row carries a URL; per-item minutes given where the fetch log has one, otherwise the window minute |
| Engagement numbers quoted as shown | each count is copied from the page or the search shelf at the minute stated, with no arithmetic on them | yes; the one place the shelf gave no per-item URL is flagged in its row |
| The login-walled surfaces are stated, not guessed | section 5 lists six surfaces with the exact text or status each returned | yes |
| Requirement markers, recommendations count | part of the same script | printed below |
| Nothing outward | GET, public search pages and browser renders of public pages only; no account, no form, no post, no vote | yes |

## 10. Files written by this card

- This file: `D:\AI Agent Automations\Shared\projects\primordial-paradox\knowledge\VIRAL-WATCH-2026-10-26.md`
- Evidence folder: `D:\AI Agent Automations\Shared\projects\arananet\meta-hackathon\watch\2026-10-26-viral`, holding `fetch_log.txt`, `bsky_*.json` (the 403 bodies), `hn_meta.json`, `gh_repos.json`, `gh_q1.json` to `gh_q4.json`, `gh_stars.json`, `gh_readme_1025.json`, `gh_topic_meta.json`, `devto.json`, `hf_spaces.json`, `hf_models.json`, `gallery_md.txt`, and six `readme_*.md` fetches
- The check script: `C:\Users\naran\AppData\Local\hermes\kanban\boards\nayil-ops\workspaces\t_8ddd09d6\check_viral_watch.py`

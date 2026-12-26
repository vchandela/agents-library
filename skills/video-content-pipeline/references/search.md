# The full search

Five agents in parallel, each with its own area, all with high effort because the user asked for long thinking (26 Dec 2026). A first run by one agent alone found formats but missed the biggest question viewers had. A run that uses fewer agents says so and why.

## The five areas

| Agent | Looks at | Brings back |
|---|---|---|
| 1. YouTube in the niche | Known channels scored again, plus new ones, in every language the viewers use | Breakouts, first words, format, length |
| 2. Instagram in the niche | Known accounts scored again, plus new ones: beginners, women, institutes, small accounts with one big reel | Breakouts, caption openings |
| 3. What viewers ask | Comments on up to 150 videos across many channels | Questions counted by topic, and which got no reply |
| 4. Neighbouring niches | Creators who serve the same people for another goal | Formats that broke out for two unrelated accounts or more |
| 5. Other countries | The same job or product elsewhere | What worked there that nobody here has made |

Each week the areas stay and the ground moves: agents 1 and 2 score the whole account list again and try at least 10 new accounts each; agent 3 takes videos posted since the last run first; agents 4 and 5 look at accounts the log does not list.

## What every brief says

- The goal, who the viewers are, the agent's area, and the areas the others have.
- The tool and its budget (below), the account list to skip or rescore, and a folder of its own for output.
- The ideas we already have, so it brings new ones, and counts evidence for the old ones.
- The rules in SKILL.md, in full. An agent sees only its brief.
- What to return, under 900 words: how many accounts and videos it tried, scored and could not reach; its best breakouts with link, views, usual, times, likes, comments and first words; new ideas with evidence, opening words in the viewers' own language and the fact to check; accounts to add. Every number comes from a tool's output, and "why it works" is marked as a reading.

## Tools and limits

- `python3 scripts/ideas.py --config <file> score --out <file> yt:@handle ig:name ...`, about 10 to 15 accounts a call.
- `python3 scripts/ideas.py --config <file> comments <video id> ...`
- **Finding channels:** `yt-dlp --flat-playlist --print "%(channel)s|%(channel_id)s|%(view_count)s|%(title)s" "ytsearch30:<query>"`, with many queries, in every language.
- **Finding Instagram names:** web search limited to instagram.com through the search tool's allowed domains (a `site:` query was ignored), names tagged in captions, and links in YouTube descriptions.
- **First words of a video:** `yt-dlp --skip-download --write-auto-subs`, subtitles only. Check the current terms before making this a habit; the official API gives no subtitles for other people's videos.
- **YouTube's daily quota:** scoring a channel costs about 5 units and a video's comments 1. Keep one run under 1,000 units in all.
- **Instagram's hourly limit** is shared by every agent on the same app. It stopped one agent after about 70 accounts (26 Dec 2026). Give Instagram to one agent first; others wait an hour. When it stops, note the names not reached and try them later in the run, never in a tight loop.
- At most three processes at once for each agent.

## Counting questions

Code picks the likely questions; an agent reads each one and gives it a topic. Count a person once for each topic on each video. Then read 30 at random from each big topic and report how many were right. Two false matches to expect: a short word inside a longer one ("cm" inside "pcm"), and one word with two meanings ("company"). Report the number of videos beside each count, because one busy video can make a topic look big.

## Checking the reports

1. Read the saved files, not only the report: recompute views, usual and times for every idea you keep.
2. Merge the same idea from two agents; that is the "repeats" part of its score.
3. A topic with many questions and no video that answers it is worth more than a third version of a hit.
4. Check each fact in its official source before the idea can be ranked as ready. A caption's claim is never the source.
5. News ages fast. Confirm it on the body's own page that day.

## Lessons

Add a dated line the day you learn something, naming no business.

- **26 Dec 2026.** Mixed upload lists hide breakouts: Shorts and long videos have different usual views, so the tool scores them apart.
- **26 Dec 2026.** Counting comments changed the ranking. A question asked by many viewers, half of them unanswered, had not shown up in any breakout.
- **26 Dec 2026.** An account that hides its likes returns 0 or nothing. Write "hidden", not 0.
- **26 Dec 2026.** YouTube's search filter for Shorts returned nothing. Hashtag pages (`https://www.youtube.com/hashtag/<word>/shorts`) found them.
- **26 Dec 2026.** An early tool printed "no data" without the reason, so an agent could not tell a limit from a wrong name. `ideas.py` prints the reason; put it in the report.

# Handover note: The Way Derech Ha Yashar, weekly content

Read this at the start of a new chat. It describes how Chris's weekly work is done, where everything lives and what is still open. (Last updated 5 December 2026, after Parashat Miketz 5787 went live with the new card styles.)

## 1. What exists

| Thing | Where | Notes |
|---|---|---|
| Aliyah-a-Day block (EN + AF) | `aliyah.js`, live on https://thewayderech.co.za/aliyah-a-day | Shows the latest Aliyah dated today or earlier (Africa/Johannesburg time). |
| Permanent Aliyah pages + archive | `5787/<parashah>/<n>/`, `archive/` | Built by `node build.js`. |
| Diverse Studies (56 studies) | `studies/`, index at https://thewaydhymin-eng.github.io/Aliyah/studies/ | Built by `node build-studies.js`. |
| Blog | `blog/`, https://thewaydhymin-eng.github.io/Aliyah/blog/ | Built by `node build-blog.js`. |
| Daily Telegram post | `.github/workflows/telegram-daily.yml`, `tools/telegram.js` | Posts the day's Aliyah (EN + AF, each with its card) once per day. |
| Weekly tools | `tools/weekly/` | `make_cards.py` (image cards), `wa.py` (WhatsApp texts), `pages.py` (review pages). |
| Card photo | `assets/photo/tallit-cutout.png` | Chris and his wife in the blue-and-white tallit, background removed. Other cut-outs: `assets/photo/`. |

Repository: `thewaydhymin-eng/Aliyah` (capital A), served by GitHub Pages at https://thewaydhymin-eng.github.io/Aliyah/. After every push, run the builds that apply and check the live page.

Commit with `git -c user.name="Claude" -c user.email="noreply@anthropic.com" commit` and the session's attribution lines.

## 2. The weekly routine (one Parashah)

1. **Write the week.** Use the `daily-aliyah` skill. Annual-cycle Aliyah boundaries, Hebrew verse numbering, dates Sunday (Aliyah 1) to Shabbat (Aliyah 7). Flag special Shabbatot (Rosh Chodesh, Chanukah and so on). No Scripture pasted means paraphrase with references, never quotes from memory. Each day needs `title` and `waSummary` (EN + AF); Aliyah 7 also needs `deeper`. Save as `data/5787-<parashah>.json` only after approval (see step 5).
2. **WhatsApp texts:** `python3 tools/weekly/wa.py WEEK.json wa.json` (each message is 700 characters at most).
3. **Image cards (new styles from Miketz 5787):** Chris found the old cards boring. Write a card-text file, `tools/weekly/cardtext/5787-<parashah>.json` (copy the Miketz one): per Aliyah and language, `big` + `small` (the closing line split into two punchy parts, for the bold style), `q` + `qh` (question to the reader in "you" form; `qh` is the highlighted end), and `side` + `sref` (short line + verse). Then run `python3 -I tools/weekly/make_cards_v2.py OUTDIR . WEEK.json CARDTEXT.json`. It makes, per Aliyah and language:
   - `-bold`: huge block letters on a strong colour (Facebook);
   - `-question`: big question with a highlighted word (**Telegram card**, and Facebook);
   - `-menorah`: lit menorah + hook, only when `CHANUKAH_DAY1=YYYY-MM-DD` is set and the date falls in Chanukah (Facebook).

   Each Aliyah (1 to 7) has its own colour set, so every day of the week looks different; Chris asked for this. `ROSH_CHODESH=date,date` adds a Rosh Chodesh tag. Send all the cards as separate files. The old `make_cards.py` (dark A / light B) still works if he wants it.
4. **Review pages:** copy the week JSON into `data/` temporarily, run `ALIYAH_DATE=<each date> node tools/telegram.js preview > tg-<date>.txt`, remove it again, then run `python3 tools/weekly/pages.py WEEK.json wa.json TGDIR OUTDIR`. Publish the preview page and the WhatsApp + Telegram page as artifacts and send the cards **as separate files (never a zip)**.
5. **After Chris approves:**
   - put the JSON in `data/`;
   - set `config.json` → `current`;
   - copy the Telegram cards to `assets/cards/5787-<parashah>-<n>.jpg` (English) and `…-<n>-af.jpg` (Afrikaans);
   - run `node build.js`, then commit and push.

   **Telegram format (from Vayechi 5787, Chris approved):** short post per language. Give every day a `teaser` (EN + AF): one line from the day's text that names the question on the website holding the answer, ending with a colon (e.g. “… See which one in question 2:”). With `teaser` present, `tools/telegram.js` posts blessing, hook, reference, `waSummary`, the 5th question, the Action Step with a “Done”/“Klaar” reply line, then the teaser and the link. Without it, the old long format is used.

   **Facebook (from Vayechi 5787, Chris approved):** one post a day with the EN + AF cards together, caption from `python3 -I tools/weekly/fb.py WEEK.json OUTDIR` (both hooks, the 5th question with “Answer in the comments”, the teaser, no link in the post). The link goes in the first comment. Put each day's text in that day's Drive folder as a Google Doc “Facebook post - copy this”; the helper's instructions are in “How to post on Facebook (from 20 December)” in The Way Derech Cards. No Unicode bold. Suggested to Chris: one Reel a week from the Sabbath teaching.

   **Facebook mini-blogs (from Vayechi 5787, Chris approved):** for each day also write a mini-blog (~230 words EN + AF in one post: bold-feeling first line, story from the text with verse refs, Brit Chadashah link, the 5th question, “Answer in the comments”, link in first comment) plus a modern-scene image prompt in Chris's style (burgundy and gold, warm cinematic light, space bottom right for the logo). Chris makes the image himself. Upload as “Facebook mini-blog - copy this” in each day folder. Source: tools/weekly/blogs/. Paraphrase only, no quotation marks around Scripture.

   **Telegram cards: the `-question` card in both languages** (since Miketz 5787; before that, dark A for English and light B for Afrikaans). Chris sometimes sends the two cards he wants for a given night; then copy those to that day's two files.
6. **Deadline:** the week must be approved and live by **Saturday evening**, or Sunday's 00:01 Telegram post has nothing to send. Remind Chris before midnight on Saturday if it isn't.

If Chris posts something to Telegram by hand, add that date to `telegram/posted.json` so it isn't posted twice.

## 3. Telegram timing

- cron-job.org (Chris's own account) calls the workflow's `workflow_dispatch` at 00:01 Africa/Johannesburg, using a GitHub access key Chris made (Actions read/write, the Aliyah repository only).
  - **Open:** the job was firing every 15 minutes instead of daily. Chris was going to fix the schedule; check it if he mentions it.
  - **When the key expires:** cron-job.org shows errors and posting falls back to the slower GitHub timing.
- GitHub's own schedule (13 tries between 00:01 and 03:31) is the backup. A day already in `posted.json` is never posted twice.
- Facebook auto-posting was **cancelled at Chris's request** (24 Nov 2026). Do not set it up again unless he asks.

## 4. GoDaddy codes (each pasted once into an HTML section)

```
<div id="tw-aliyah-root"></div><script src="https://thewaydhymin-eng.github.io/Aliyah/aliyah.js"></script>
<div id="tw-archive-root"></div><script src="https://thewaydhymin-eng.github.io/Aliyah/archive.js"></script>
<div id="tw-studies-root"></div><script src="https://thewaydhymin-eng.github.io/Aliyah/studies.js"></script>
<div id="tw-blog-root"></div><script src="https://thewaydhymin-eng.github.io/Aliyah/blog.js"></script>
```

## 5. Adding content

- **A new study PDF:** Chris drops it in his desktop folder "Diverse studies link Claude" (reachable when the chat is linked to his computer) or attaches it.
  1. Run `python3 tools/convert-study.py in.pdf <dir> <slug>`.
  2. Copy the images and the PDF to `studies/<slug>/` and the JSON to `studies/_data/`.
  3. Add a catalog entry (title, one of the six topics, language, one-line summary).
  4. Run `node build-studies.js && node build.js`.
  5. Check every word against the PDF.
- **A blog post:** save the text as `blog/_posts/<slug>.txt` (title on line 1, Parashah/Aliyah line 2, then paragraphs), add it to `blog/_posts/posts.json`, then run `node build-blog.js && node build.js`.

## 6. Still open

- **Own web address:** studies (and maybe the blog) move to **studies.thewayderech.co.za/<study>**. Waiting on Chris:
  1. He creates an empty public repository named `studies` on GitHub.
  2. After 23 November he adds a CNAME record in Afrihost: Name `studies`, Value `thewaydhymin-eng.github.io`. He will say "Afrihost done".
  3. Then move the studies there, set the custom domain, redirect the old links and update the loader.
- **Stream Deck / OBS (Sabbath teaching):** the four buttons are in the Stream Deck profile **Sabbat-lering**. Offered: linking that profile to OBS so it switches automatically. Not done yet.
- **Facebook series:** planned earlier (two series a week, separate EN and AF posts). Waiting on Chris's sample posts and series names; posts are scheduled by hand in Meta Business Suite.

## 7. New look and question style (from Shemot 5787, Chris approved 25 December 2026)

- **Look:** brick header with the Hebrew Parashah name (`HEB` and `MEAN` in `src/widget.js`: add the coming Parashot), day strip, readings links, one red action block. Photo: `assets/photo/tallit-web.webp`.
- **Questions start in the reader's own week.** Each question has `now` (an everyday scene), `answer` (what the text says) and one `key` line. No action under each question.
- **One action a day** that he can do before closing the page, a different kind each day: `doNow` + `after` (for the person who hesitates), and optionally `message` (WhatsApp button), `say` (words to say aloud) or `timer` (seconds). `actionOfDay` is the full version for Telegram, WhatsApp and Facebook. Chris's test: would I do this myself?
- `lead` = index of the day's main question (cards, Telegram, WhatsApp, Facebook). `quiet: true` leaves out the "Done" reply and share link (Shabbat). `haftarah` and `brit` hold the reading links.
- Older weeks still display in the new look without changes.
- **Copy page every week** (Chris's workflow): `tools/weekly/pages.py WEEK.json wa.json TGDIR OUTDIR fb.json` makes “<Parashah> WhatsApp and Telegram” with WhatsApp, Telegram and Facebook tabs, each text with a Copy button. Publish it as an artifact; he copies from there, not from text files.

## 8. Added with Va’eira 5787 (January 2027)

- **Chris asked:** every new Parashah is made in the same way as Shemot and Va’eira: review page + copy page first, live only after he says "approved", then 28 cards as separate files.
- **Photo:** use the 2027 photo (`"photo": "tallit-2027.webp"` on every day; the cards use `assets/photo/tallit-2027-cutout.png`) until he gives another. The cross on the necklace was removed at his request: never use the original.
- `timerDone` = the words shown when a `timer` ends. Review page: put the photo in as a data URI, because artifacts cannot load it from the site.
- **Numbering:** Hebrew verse numbers (Sefaria). Brit Chadashah books: Yochanan, Matthew/Matteus, Mark/Markus, Acts/Handelinge.
- **Actions used so far** (do not repeat soon): Shemot: message a child, pray over a photo, say one true sentence, three minutes of silence, phone with help, apologise at home, phone off. Va’eira: early bedtime alarm, ask the oldest relative, calendar date, ten-minute timer, keep a promise, delete one thing, ask at the table and listen.
- **Mini-blogs:** 100–120 words per language, English and Afrikaans, easy comment at the end, picture that does not look AI-made. Pictures for Telegraph go in `assets/blog/`.
- Telegram really posts between about 02:30 and 05:30, not at 00:01, unless cron-job.org is set to 00:01 Africa/Johannesburg.

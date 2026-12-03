# Handover note: The Way Derech Ha Yashar, weekly content

Read this at the start of a new chat. It describes how Chris's weekly work is done, where everything lives and what is still open. (Last updated 3 December 2026, after Parashat Vayeshev 5787.)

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
3. **Image cards:** `python3 -I tools/weekly/make_cards.py OUTDIR assets/logo.png WEEK.json assets/photo/tallit-cutout.png`. This makes 28 cards: design A is dark, design B is light, and `-af` marks Afrikaans. The photo stands bottom right at the bigger size Chris chose (`PHOTO_H`, default 450), and it shrinks by itself on days with long headlines.
4. **Review pages:** copy the week JSON into `data/` temporarily, run `ALIYAH_DATE=<each date> node tools/telegram.js preview > tg-<date>.txt`, remove it again, then run `python3 tools/weekly/pages.py WEEK.json wa.json TGDIR OUTDIR`. Publish the preview page and the WhatsApp + Telegram page as artifacts and send the cards **as separate files (never a zip)**.
5. **After Chris approves:**
   - put the JSON in `data/`;
   - set `config.json` → `current`;
   - copy the Telegram cards to `assets/cards/5787-<parashah>-<n>.jpg` (English) and `…-<n>-af.jpg` (Afrikaans);
   - run `node build.js`, then commit and push.

   **Current pairing: the dark card (A) for English and the light card (B) for Afrikaans.** Chris sometimes sends the two cards he wants for a given night; then copy those to that day's two files.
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

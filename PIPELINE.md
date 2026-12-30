# CertsClub Instagram pipeline

Instagram: **@certsclub_official**. Metricool brand: CertsClub, blogId 7183929. Time zone: Asia/Karachi.

## Safety limits
- On 2026-11-20 about 45 posts went out two minutes apart and Instagram restricted the account. **Never bulk-post.**
- Pace set by the owner on 2026-12-30: up to FIVE posts per calendar day, only at 10:00, 13:00, 16:00, 19:00 and 22:00 (one per slot, never closer together). Each run fills only TOMORROW's open slots. Never more than five in a day, and do not catch up on missed days.
- Before scheduling, read the last 7 days of posts with `getScheduledPosts`. If any has status ERROR or a restriction warning, or Instagram is missing from `getBrandSettings`, schedule nothing and tell the owner.
- Only the owner may change the pace.

## Steps
1. **Pick** codes from the top of `queue.txt`, one for each open slot tomorrow, and do steps 2 to 6 for each. If a code is already in `posted.txt` with a date, remove it from the queue and take the next. If the queue is empty, stop and say so.
2. **Research** it on the vendor's official page: questions, duration, price, level, domain weights, retirement date and any replacement version. If the exam is retired, or its question count or weights are not published officially, record the skip reason in `posted.txt`, remove it from the queue and try the next code (check at most 12 codes per run). Never use third-party figures.
3. **Write** `tools/posts/<code-lowercase>.json` in the shape of the existing files: vendor, name, code, hook, facts (Questions/Time/Price/Level), domains (max 10, short names, official weights), tips (4; the last is "Take timed practice tests with explanations"), caption.
4. **Caption**: about 4 short lines plus hashtags. Vary the opening, order and wording; compare with the last 10 captions, including the others in this run, and do not reuse a sentence. Include one useful verified fact, say if the exam is retiring soon, and mention www.certsclub.com once. Use 3 to 5 relevant hashtags including #CertsClub. Examples: `plat-admn-201.json`, `az-104.json`, `sy0-701.json`, `nse4_fgt_ad-7.6.json`. Older files use the retired long template; do not copy it.
5. **Render**: `python3 tools/render.py tools/posts/<code>.json <vendor-lower>/<code-lower> random`. Needs Pillow and the Inter font in `/usr/share/fonts/opentype/inter/`. View every slide; fix overflow and typos. No logo; the URL appears only on the last slide.
6. **Push** slides and JSON to `main`. Build image URLs with the full commit SHA to avoid stale caches: `https://raw.githubusercontent.com/LumiHill1/certsclub-media1/<sha>/<vendor>/<code>/slideN.jpg`. Check that all 5 return HTTP 200.
7. **Schedule** each as a 5-image Instagram POST, autoPublish true, in tomorrow's open slots, earliest first. A slot that already has a post is taken; leave that post alone. Read them back with `getScheduledPosts` to confirm.
8. **Log**: move each scheduled code from `queue.txt` to `posted.txt` with its date and time, commit and push.

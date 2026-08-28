# GA4 realtime latency — verification rules

**The single most important fact about verifying GA4 tracking: realtime is
minutes-slow, not seconds-slow.** An empty `run_realtime_report` result is
*not* proof that an event was dropped. Treating an empty short-wait result as
"dropped" is the #1 cause of wasted debugging time (it cost a full 1.5-hour
session on one site and produced several wrong "dropped" verdicts).

## Safe latency time

- **Do not declare an event "dropped" until you have waited at least
  5 minutes (300 seconds)** after the last browser event you expect to see.
- GA4 ingestion can take anywhere from ~30 s (a direct `/g/collect` hit) to
  several minutes (a GTM-routed browser event). 5 minutes is the safe floor.
- To go faster than 5 minutes, use the canary method below to *measure* the
  current latency instead of guessing.

## Canary (control-hit) method — calibrate instead of guessing

Send a unique, direct collect hit and wait for *it* to appear; that proves
realtime is live and tells you the current latency:

1. Build a unique event name: `jptb_canary_<unix_seconds>`.
2. Send it directly (no GTM, no browser):
   ```
   GET https://www.google-analytics.com/g/collect?v=2&tid=G-XXXXXXXX&cid=987654.123456&en=jptb_canary_1710000000
   ```
   with header `User-Agent: Mozilla/5.0`. Make `cid` and the canary name unique
   per run so it can't collide with a prior test.
3. Poll `ga4_run_realtime_report` (dimension `eventName`, filter on the canary
   name) every ~15 s until it appears. This usually takes 30–60 s and gives you
   the live latency.
4. Now judge the real browser event against that same latency (+ margin). If
   the canary appears but the real event still hasn't after ~5 min, *then* —
   and only then — investigate routing / consent / configuration.

## Checklist — before you conclude an event is "dropped"

1. Confirm the GTM container actually loaded: `google_tag_manager['GTM-XXXX']`
   exists, and a `gtm.js` fetch appears in `performance` entries. Consent can
   gate the snippet behind a `text/plain data-category="…"` block — accept the
   relevant category first.
2. Confirm the trigger fired and the tag sent a hit: instrument `fetch` /
   `sendBeacon` / `XMLHttpRequest` for `/g/collect` and extract the `en=`
   parameter to see the exact event names transmitted.
3. Send a canary hit and confirm it lands in realtime (proves the collection
   path works and measures the current latency).
4. Wait ≥ 5 minutes, then re-query realtime for the real event name.

Only when all four pass and the real event is still absent is "dropped" a
supportable conclusion.

## Never do this

- **Never** create a Custom HTML tag that calls `gtag('event', '<same-name>')`
  to "route" an event: the real gtag.js re-pushes to `dataLayer`, re-fires the
  Custom-Event trigger → infinite recursion → main-thread freeze.
- **Never** blame consent mode for a "missing" event before proving the
  dataLayer → GTM → GA4 routing is sound. A `gcd=…` "denied" flag alone does
  not drop a hit — verify with a direct canary carrying the same flags.
- **Never** load GA4 twice (a direct `gtag.js config` AND a GTM GA4 tag on the
  same measurement id). It creates two gtag contexts and can double-count
  `page_view`. One loader per measurement id.

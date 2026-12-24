<!--
For visitors with a fixed theme, GitHub turns any source that says "prefers-color-scheme: dark"
(or light) into always or never, and drops the rest of its query. So the phone source leaves out
the space, which keeps its width condition, and the first source exists only for that rewrite: it
gives visitors fixed to light the light drawing.
-->

<picture>
  <source media="(prefers-color-scheme: light) and (max-width: 0px)" srcset="assets/sheets-light.svg">
  <source media="(max-width: 600px) and (prefers-color-scheme:dark)" srcset="assets/sheets-phone-dark.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/sheets-dark.svg">
  <source media="(max-width: 600px)" srcset="assets/sheets-phone-light.svg">
  <img src="assets/sheets-light.svg" alt="21,886 exam sheets read by software Fadi Badarni built, drawn with one dot for each sheet.">
</picture>

I'm Fadi, a software engineer in northern Israel. Those sheets are one part of an exam platform that a private institute runs on. I led the pilot, moved them off their old system, trained the staff, and I'm still its only engineer.

It has more than 2,500 student and staff accounts. It has [graded 13,307 essays](https://www.prime-systems.co.il/essay-grader.html), most of them handwritten in Arabic and photographed with a phone. Its AI tutor has answered more than 18,000 student messages. A second platform, for an English exam, runs on the same code: Spring Boot, FastAPI, Next.js and PostgreSQL. All of it is private, so the public repositories here are the small part.

Also live: [Elyael](https://www.elyael.com), a subscription course for a Hebrew exam · [Prime Menus](https://www.prime-menus.com/?lang=en#lp-control), my own product for restaurants · a booking app on the App Store and Google Play · [Sijil](https://sijil-memorial.vercel.app), a public record of homicides in Israel

In other people's code: SerpApi fixed [five parsing bugs I reported](https://github.com/serpapi/public-roadmap/issues?q=author%3AFadiBadarni), and fixes of mine are merged in [their Ruby client](https://github.com/serpapi/serpapi-ruby/pull/54), [Dreamshift](https://github.com/dreamshiftdev/dreamshift/pull/3407) and [a Home Assistant component for Israel's electric company](https://github.com/GuyKh/iec-custom-component/pull/592).

I'm looking for a full-time engineering role. [CV and projects](https://www.prime-systems.co.il/en/fadi) · [LinkedIn](https://www.linkedin.com/in/fadibadarni) · [Email](mailto:fadybd1@gmail.com)

<picture>
  <source media="(prefers-color-scheme: light) and (max-width: 0px)" srcset="assets/ledger-light.svg">
  <source media="(max-width: 600px) and (prefers-color-scheme:dark)" srcset="assets/ledger-phone-dark.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/ledger-dark.svg">
  <source media="(max-width: 600px)" srcset="assets/ledger-phone-light.svg">
  <img src="assets/ledger-light.svg" width="100%" alt="The last twelve months: every hour in which commits landed.">
</picture>

// Nightly build: read commits, draw both themes, each in a wide and a phone version.
//   LEDGER_TOKEN   token that can read the owner's repositories (required unless cached)
//   LEDGER_CACHE   optional path to cache the GitHub read between local runs

import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { collectCommits } from "./github.mjs";
import { buildCells, buildRows, dayKeyFn, hourKeyFn, windowDays } from "./rows.mjs";
import { renderLedger } from "./render.mjs";
import { buildStory } from "./story.mjs";

const here = dirname(fileURLToPath(import.meta.url));
const readJson = (p) => JSON.parse(readFileSync(p, "utf8"));
const config = readJson(join(here, "config.json"));
const fonts = readJson(join(here, "fonts", "fonts.json"));

// A working day runs 06:00 to 06:00, so a commit at 02:00 belongs to the evening before.
const DAY_START_HOURS = 6;
const shift = (date) => new Date(new Date(date).getTime() - DAY_START_HOURS * 3600e3);
const baseDay = dayKeyFn(config.timezone);
const baseHour = hourKeyFn(config.timezone);
const dayKey = (date) => baseDay(shift(date));
const hourKey = (date) => baseHour(shift(date)); // hour 00 = 06:00 on the clock
const today = dayKey(new Date());
const days = windowDays(today);
const since = new Date(Date.parse(`${days[0]}T00:00:00Z`) - 864e5);

let repos;
const cache = process.env.LEDGER_CACHE;
if (cache && existsSync(cache)) {
  repos = readJson(cache);
} else {
  const token = process.env.LEDGER_TOKEN;
  if (!token) throw new Error("LEDGER_TOKEN is not set");
  repos = await collectCommits({ token, since, skipRepo: config.profileRepo });
  if (cache) writeFileSync(cache, JSON.stringify(repos));
}

const rows = buildRows(config, repos, days, dayKey, hourKey);
const { cells, groupHours } = buildCells(rows, config.groups.map((g) => g.id));
const notes = buildStory({ rows, cells, days });

const inWindow = (c) => dayKey(c.date) >= days[0];
// Hours are counted once even when several projects got commits in the same hour.
const stats = {
  hours: cells.length,
  repos: repos.filter((r) => r.commits.some(inWindow)).length,
  activeDays: days.filter((_, i) => rows.some((r) => r.counts[i] > 0)).length,
};

// A token that lost access to the private repositories (wrong scope, expired) would
// silently redraw a near-empty year. Stop instead and leave the last drawing up.
const statsPath = join(here, "stats.json");
const previous = existsSync(statsPath) ? readJson(statsPath) : null;
if (previous && stats.hours < previous.hours * 0.5 && process.env.LEDGER_FORCE !== "1") {
  console.error(
    `ledger: this run sees ${stats.hours} hours across ${stats.repos} repositories, last run saw ` +
      `${previous.hours} across ${previous.repos}. Not redrawing: check that LEDGER_TOKEN can read ` +
      `all repositories (Contents: read-only). Set LEDGER_FORCE=1 if the drop is real.`,
  );
  process.exit(1);
}

const assets = join(here, "..", "assets");
mkdirSync(assets, { recursive: true });
for (const theme of ["dark", "light"]) {
  for (const phone of [false, true]) {
    const svg = renderLedger({ theme, fonts, groups: config.groups, cells, groupHours, notes, days, stats, phone });
    writeFileSync(join(assets, `ledger-${phone ? "phone-" : ""}${theme}.svg`), svg);
  }
}
writeFileSync(statsPath, `${JSON.stringify({ ...stats, at: today }, null, 2)}\n`);
console.log(`ledger: ${stats.hours} hours with commits, ${rows.length} rows, ${stats.activeDays} active days`);

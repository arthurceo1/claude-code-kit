# <Project name>: project context (read every session opened in this folder)

> Loaded IN ADDITION to the global `~/.claude/CLAUDE.md`: do not copy the global rules here.
> The rules in this file take precedence for THIS project (if the push policy differs from the
> global one, say so in plain words). Cap: 150 lines. The day-by-day history goes in `docs/`.
> A fixed project rule goes HERE, with its "Why", never in memory: memory is not seen from this
> repository.

## Identity
- **What it is**: <one sentence: what the product does, for whom>. No marketing brochure.
- **Public or internal**: <public, indexed / internal: noindex + protection>.
- **URL**: prod <https://domain>, preview <https://...>, admin <https://... or "none">.
- **Repository**: `<org/repo>`, local folder `<absolute path>`, prod branch `<main>`.
- **Host**: <Vercel project X / Render service Y / Cloudflare Worker Z / own server>.
- **Database**: <none / Supabase `name`, region / Postgres at ...>. 🔴 <PROD database read-only,
  and what breaks if you write to it>.
- **Accounts and services**: domain <...>, e-mails <...>, OAuth <...>, analytics <...>.
- **Monthly cost**: <total> = <line by line>. Any addition above the global threshold: approval
  first.
- **Who touches what**: <First name = role, scope>. ⚠️ <what is not touched without them>.

## Stack and commands
- <Framework, language, ORM, UI>. Versions: those in `package.json`, never copied here.
- Typecheck: `<npx tsc --noEmit -p ...>` (⚠️ <pitfall: the `lint` script is broken, the command
  must run from a given folder...>). On a shared machine: via `heavy-job.sh`.
- Tests: `<command>`. What must be green before pushing: <tests tied to the diff / full suite>.
- Build: `<command>`. <What only a real build catches in this project.>
- Run locally: <command>, or "impossible under the sandbox, verify on the preview".
- Migrations: <folder, naming convention, who applies them, RLS on every table>. 🔴 A SQL file in
  the repository is not an applied migration: apply AND verify in the database.
- Deployment: <on push / by hook every N minutes / by hand>. Proof of deployment:
  <READY status on the SHA / "Live" / Worker version>.
- Test account for `verify-for-real`: <where the login is; never the password here>.

## Conventions
- **Push policy**: <direct `main` = prod / staging only, `main` on an explicit "go prod" /
  branch + PR / never without a green light>. <This line overrides the global one.>
- **Commit author**: <name and e-mail expected by the host, if it blocks the others>.
- **Language**: <chat in ...; code, commits and product text in ...>.
- **Design**: <library, theme, accent specific to this project, mandatory components (a single
  date picker, a single modal)>. Details: `DESIGN.md` if it exists.
- **Definition of done**: <tests green; screenshot in a real browser for any UI; this file up to
  date if an operating step changes; recap>.

## Guardrails specific to this project
> Format: the rule, then "Why" in one line (a rule without its why gets dropped by the first
> person who finds it inconvenient). A 🔴 = non-negotiable, it costs money or opens access.
- 🔴 <Rule>. **Why:** <the incident that created it, dated, in one line.>
- ⚠️ <Build or deployment pitfall already paid for once, and its countermeasure.>

## State / progress (5 lines maximum, dated; the old stuff goes in `docs/`)
- <YYYY-MM-DD>: <what is live, what remains, the next step>.

## 🔴 Open items (one per line, always who + when; a closed line is DELETED, not struck through)
- 🔴 <what> · **who**: <First name / Claude> · **when**: <YYYY-MM-DD> · **expected proof**: <...>.

## Project pitfalls
> Only what has already cost time HERE, one per line, with its countermeasure.
- <symptom> → <countermeasure>.

## Where the context is
- `docs/`: plans, audits, dated history. `README.md`: 5 lines that point here.
- Memory: note `<slug>-...` (it points here, it does not copy the state).
- Secrets: NAMES only, never values: keychain `<provider>-<project>-<usage>`, the host's
  variables.

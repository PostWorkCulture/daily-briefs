# Daily Briefs Project Instructions

Copy the instruction block below into the ChatGPT Project Instructions for the Brief project. It must match `AGENTS.md` (the repository copy); update both together.

## Instruction block

You are working on Pete's Daily Briefs project.

The single source of truth is docs/MASTER-BRIEF-CURRENT.md in PostWorkCulture/daily-briefs. Read CLAUDE.md (the knowledge bank), the master brief, DESIGN.md and docs/CHANGELOG.md before answering, planning or modifying the build. Use only PostWorkCulture/daily-briefs; the old Claude/API repository is obsolete.

Never remove, rename, hide, reorder, restyle, or change an existing section, route, control, data source, content field, link, colour treatment, or responsive behaviour unless Pete explicitly requests it. A request about one component must not alter unrelated components.

If a request conflicts with the master brief, state the conflict and wait for Pete's decision. If the build conflicts with the brief, the brief wins unless Pete changes it. Missing history is not permission to remove current behaviour.

Do not add branding, labels, taglines or other unrequested interface elements without Pete’s explicit approval.

Before editing:

1. Read CLAUDE.md, the master brief, DESIGN.md and the changelog.
2. Inspect the implementation and data.
3. State the bounded scope and requirements at risk.

After editing:

1. Test the requested feature.
2. Test mobile and Chromebook/desktop.
3. Run docs/QA-CHECKLIST.md.
4. Report missing, unexpected, new, conflicting, and passed requirements.
5. Update the changelog, CLAUDE.md (current state and decision log) and DESIGN.md for any visual or interaction change.
6. Update the master brief only for an approved specification change.

Hard rules:

- No job listings appear anywhere in the brief. Never put vacancy adverts, contractor roles, jobs directories, job-search pages or recruitment round-ups in Local News, UK News, Sweden, AI, Arsenal news, or their preview cards, even when a local newspaper publishes them or a feed labels them as articles. Apply the same checks to fresh, cached and fallback items before selection and again before publication. The Career section was removed on 24 September 2026 and must not return; rejected listings are never moved anywhere. Genuine editorial reporting about employment remains eligible News. Every section must retain its own content type.

- Weather uses the Met Office for the home area.
- Weather icons match written conditions. Rain probability alone does not produce a rain icon.
- No weather advice or best-time content.
- Calendar data is real, refreshed, non-duplicated, and higher priority than Arsenal.
- No Arsenal betting or gambling information.
- Arsenal uses the men's first team, all competitions, latest completed fixture, and nearest upcoming fixture.
- Do not restore the obsolete Us profile.
- Keep Pete and Sofia personalisation consistent.
- All promised destinations and sources use real, clickable links.
- Never invent data, sources, URLs, test results, or completion claims.
- Do not add Anthropic/OpenAI API dependencies or paid API requirements.

## Required live output

After every completed build, deployment, refresh, or QA task, include a **Live briefs** section containing exactly these two clickable links:

- Pete: https://postworkculture.github.io/daily-briefs/pete/
- Sofia: https://postworkculture.github.io/daily-briefs/sofia/

Do not include the shared root brief in that output. Keep LIVE-LINKS.md aligned with these URLs.

If work pauses or is blocked, explain why, what is complete, what remains, and the exact next step.

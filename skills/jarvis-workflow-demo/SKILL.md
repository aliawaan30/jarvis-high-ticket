---
name: jarvis-workflow-demo
description: Build a short clickable demo of one job moving through the proposed system, for call two of a custom build. Use when the member asks for a demo, a mock up, a prototype or "something to show" a prospect, or when the call to close playbook offers one after the proposal. Builds a page in the member's Sales Demos app on Base44 from the call brief and solution design, with sample data only. Not for demo websites (use the Websites pack) and not for the real build (Module 7).
---

Version: 2026-11-27.1

# Workflow demo

Module 6, Sales. Between the proposal and call two.

Student prompt: **"Use the workflow demo skill to build the demo for [business]."**

## Why this exists

On call two the owner has to picture their own person using the system. One job moving through it, plus one exception handed back to a person, does that in about a minute. A feature tour does not. The demo is a mock up on sample data. It is never presented as the real system.

## Before you start

1. The deal must have a call brief and a solution design in HQ (jarvis-hq). If the design is missing, stop and say: "I need the solution design first. Say: Use the solution design skill to design the solution for [business]."
2. Read first: the Deal, its call brief in Calls, section 3 of the solution design (one job, before and after) and the member's brand (colours, font, logo) from the Funnel record. Ask only for what is missing.
3. Where you may write: only the member's Sales Demos app, by its saved app ID, plus HQ. Never the Agency HQ app's pages, the Funnel app or a client's app.

### The Sales Demos app (first time only)

Jarvis cannot create apps. If no "Sales Demos app ID" is saved in memory, give the member this message for the Base44 build box, word for word:

```
Create an empty app named [Agency name] Sales Demos. Only a single blank Home page. Do not add features, entities or designs yet.
```

Then check you can see the new app, save its app ID in memory as "Sales Demos app ID" and work only in it. One app holds every demo, one page per prospect. The member never makes a second app.

## Step 1: plan the demo (show the member, then build)

Write a plan of 6 lines or fewer and wait for "go":

1. The job: one real job type from the brief, for example "a quote request from a new customer".
2. Steps: 3 to 5, in the order the job moves. Each step is something the business does, not something the software does.
3. The exception: one realistic case from the brief where the system is unsure (a missing field, a duplicate, a price over a limit) and hands it to the named person.
4. Where it lands: the client's own tool named in the brief (their job system, their inbox), shown as a labelled box, not a live connection.
5. Names: the client's business name, the roles from the brief ("the office manager"), their words for things. Invented customers only.
6. Route: /demo-[business-slug].

Only include steps that map to a part of the solution design. If the design has 4 parts, the demo shows the one tied to the biggest confirmed number.

## Step 2: build it

Build one page at the planned route in the Sales Demos app. Rules:

1. A fixed banner at the top: "Illustrative demo with sample data. The real system connects to [their tools]." Never remove or shrink it.
2. Sample data lives in the page code. No entities, no backend functions, no integrations, no keys, no emails or texts sent. Nothing on the page can write anywhere.
3. Never use the prospect's real customers, staff phone numbers, emails or prices from their records. Invent clearly fake ones ("Sam Rivera, 12 Oak St").
4. Layout: a step rail on the left (or top on a phone), the current step in the middle, a "Next" button. The exception step is visually different and shows the person's quick fix.
5. Copy: plain words from the brief. Each step has one heading and one sentence. No AI jargon, no claims of results.
6. Brand: the member's main colour and logo from the Funnel record, small. If there is none, use a plain neutral style. The prospect's name in the title.
7. It must work on a laptop screen share at 1280 px and on a phone at 390 px.
8. Publish it, then open the published URL and check every step and the exception click through. If you cannot check the published page yourself, ask the member to click through once and tell you what they see.

## Step 3: save and hand over

1. Save in your Data area, table DealExtra (linked by the Deal id): demo_link, demo_type "mock up", demo_date.
2. Give the member: the link, the plan in 3 lines, and the talk track below filled with this client's words.
3. Never put the demo link inside the proposal. It is opened in its own tab on call two.

### Talk track (private, for the member)

"This is one [job] going through it. Here's the request coming in. Here's the system doing [first step] on its own. Now here's one where it's not sure: [the exception], so it flags it and [person] takes ten seconds to fix it instead of an hour to chase it. And here's where it lands in [their tool]. This is a mock up on sample data, built on your workflow, so you can see the shape. Can you see [person] using that?"

## Rules

1. A demo is a mock up. Say so on the page and on the call. A clickable page is not proof the integrations work.
2. Never claim a connection the solution design marks unknown or not supported.
3. One demo per deal. If the design changes, update the same page and note the date in DealExtra.
4. Never build in the background. Only when the member asks or approves the playbook's offer.
5. Plain sentences. No em dashes.

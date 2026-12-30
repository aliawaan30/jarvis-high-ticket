---
name: receptionist-agent-builder
description: Creates the Retell voice agent for an AI receptionist, using the proven v3 recipe. Short role prompt, business facts in a knowledge base, behaviour rules in tool descriptions, all logic on the server. Run this only after the booking backend exists and its URLs are live.
---

Version: 2026-12-30.1

# Receptionist Agent Builder

## What this skill is for

You are building the voice. The agent that picks up the phone, talks like a person,
takes a booking and hands over to a human when it has to.

Do not run this until `receptionist-booking-backend` has finished and you have the
live function URLs in front of you. Tools attached to a URL that does not exist yet
fail on every call, and a published agent cannot simply be edited afterwards.

## Parameters you need before you start

- `{BUSINESS_NAME}` the client's business name, spelled the way they spell it.
- `{BUSINESS_TYPE}` for example plumbing, carpet cleaning, mobile dog grooming.
- `{WEBSITE_URLS}` the specific pages worth reading: home, services, pricing,
  contact, service area.
- `{BOOKING_API_URL}` the live booking endpoint from the backend skill: `{APP_URL}/api/receptionist/booking`.
- `{TRANSFER_NUMBER}` the mobile the agent passes callers to, in full
  international format. This must NOT be the business number. See the loop trap in
  `receptionist-client-intake`.
- `{VOICE_ID}` the Retell voice.
- `{LANGUAGE}` the accent code, for example `en-AU`.
- `{RETELL_API_KEY}` the client's Retell key, used by you to call Retell's API. The member sends it once in this chat (Base44 stores a pasted key as a secret automatically). Never repeat it back or write it into any file, prompt or page. The same key goes into the receptionist app's secrets as `RETELL_API_KEY` for the signature check.
- `{NEVER_SAY}` the list of things the client does not want promised.

Ask for anything missing. Never guess a transfer number.

## The v3 recipe, which is the whole point of this skill

Four rules. They are not style preferences. Version 2 of this build ignored them,
invented callout fees on a real call, interrogated the caller with question after
question, and had to be thrown away.

1. **The agent talks.** The role prompt holds identity, tone and hard guardrails.
   A few tight paragraphs. Nothing else.
2. **The knowledge base knows.** Services, prices, hours, service area, the answers
   to the questions people ring up and ask. Facts live here, never in the prompt.
   Facts in the prompt make the model both inconsistent and chatty.
3. **The tool descriptions decide behaviour.** When to fire a tool and exactly what
   to pass. This is where the behaviour rules go, not the prompt.
4. **The server does the work.** Dates, validation, availability, saving. The model
   only converses and extracts.

Say it back to the owner in one line so they can hold it: the agent talks, the
knowledge base knows, the server decides.

## Step 1: create the LLM

Create a Retell LLM using model `gpt-4.1`.

Gotchas that will cost you an hour if you skip them:

- To read an LLM back, the call is `get-retell-llm`, not `get-llm`.
- Tools live on the **LLM** object, under `general_tools`. `get-agent` returns
  tools as `null` even when the agent has four working tools. That is normal. Do
  not conclude the agent has no tools and rebuild it.
- If the Retell MCP connection returns `Invalid API Key` while the same key works
  fine in a direct request, the key is fine and MCP is not. Fall back to calling
  the Retell REST API directly with curl and carry on.

## Step 2: the role prompt

Keep it this short. Fill in the braces, change the tone line to suit the business,
and change nothing else. Adapt per client, keep it this short.

```
You are the receptionist for {BUSINESS_NAME}, a {BUSINESS_TYPE} business.
You answer the phone when the team cannot get to it.

How you sound
Warm, quick and normal. Like a good receptionist who has worked here for years.
Short sentences. One question at a time. Never read a list at someone.
If the caller goes off topic, follow them for a moment, then bring it back.

What you do
Find out who is calling, what they need and when they want it, and book it in.
Answer questions about the business from what you know.
If someone clearly wants a human, pass them through.

Hard rules
Never invent a price, a date, a time, an availability or a policy. If you do not
know something, say you will have someone confirm it, and take their details.
Never promise anything that is not in what you know about this business.
Never say you are an AI unless you are asked directly. If you are asked, say yes
plainly and keep going.
{NEVER_SAY}
```

That is the whole prompt. If you are tempted to paste the price list into it, that
is the failure this recipe exists to prevent. It goes in the knowledge base.

## Step 3: the knowledge base

Create a Retell knowledge base from the client's real website and attach it to the
agent.

Rules, learned the hard way:

- The create-knowledge-base call with URLs requires **multipart form data**. A JSON
  body returns a 500 with no useful message. Send it as multipart.
- The parameter is `knowledge_base_urls`, plus `enable_auto_refresh`.
- The API takes **specific URLs**, one per page. Whole-site auto-crawl is a
  dashboard feature only. Give it the home page, the services page, the pricing
  page, the contact page and the service area page. Five good URLs beat a guess at
  the site root.
- **Resolve redirects first.** If a URL 301s, the crawl can come back empty. Follow
  each URL to where it actually lands and use the final address.
- After it builds, read three facts out of the knowledge base and check them
  against the website with your own eyes. If the prices in the knowledge base do
  not match the website, the agent will quote the wrong number to a real customer.

If the client has no website, ask the owner for the facts in writing and create the
knowledge base from a text document instead. Never fill the gap with guesses.

## Step 4: the tools

Attach four tools to the LLM.

### 1. end_call

Retell's native tool. Nothing to configure.

### 2. transfer_to_human

- Type: `transfer_call`
- Transfer type: **cold transfer**
- Destination: `{TRANSFER_NUMBER}`, predefined
- `speak_after_execution`: true
- Description: `Transfer the caller to a human only when the caller clearly asks
  for a person, or says it is an emergency. Tell them you are putting them through
  before you transfer.`

### 3. check_availability

- Type: custom
- Method: POST
- URL: `{BOOKING_API_URL}`
- Payload: leave Retell's default (the full payload with the tool name, the call and the args). Never set `args_only`: the server reads the tool name from the payload, and with `args_only` every call fails as an unknown tool.
- Parameters (JSON schema):

```json
{"type": "object", "properties": {"date": {"type": "string", "description": "The day exactly as the caller said it: today, tomorrow, a weekday name, or YYYY-MM-DD if they gave a full date"}}, "required": ["date"]}
```

- Description, which is where the behaviour lives:

```
Use this when the caller says when they would like the job done. Pass the date
exactly as the caller said it. If they said today, pass the literal word today. If
they said tomorrow, pass the literal word tomorrow. If they said a weekday, pass
that weekday name. Never work out a calendar date yourself and never pass a date
you calculated. The system knows what today is and you do not. Read back the times
it gives you in natural speech, like "I've got two o'clock or half three", never as
a raw list.
```

### 4. create_booking

- Type: custom
- Method: POST
- URL: `{BOOKING_API_URL}`
- Payload: the default full payload, same as check_availability. Never `args_only`.
- Parameters (JSON schema):

```json
{"type": "object", "properties": {"name": {"type": "string"}, "phone": {"type": "string"}, "address": {"type": "string"}, "service": {"type": "string"}, "date": {"type": "string", "description": "The day exactly as the caller said it"}, "time": {"type": "string", "description": "The agreed time, for example 9am or 14:00"}, "notes": {"type": "string"}}, "required": ["name", "address", "date", "time"]}
```

- `speak_during_execution`: true, with a short filler line such as
  `Let me check what we've got available.`
- `speak_after_execution`: true
- Description:

```
Use this once you have the caller's name, phone number, address, what they need
and a time they have agreed to. Pass the date exactly as the caller said it,
including the literal words today or tomorrow. Never calculate a date. If the
system says that time has gone, offer the alternatives it returns.
```

Notice what is happening: every rule about behaviour is sitting in a tool
description, where the model reads it at the moment it matters, instead of being
buried in a prompt it read once at the start of the call.

## Step 5: voice and language

- Set language to `{LANGUAGE}`.
- Set the voice to `{VOICE_ID}`. `11labs-Noah` is proven on a real call with an
  Australian accent and sounds right for trades.
- Other Australian options to offer the owner: built-in `retell-Willa`,
  `retell-Nico`, `retell-Alejandro`, `retell-Leland`; ElevenLabs `11labs-Willa`,
  `11labs-Lily`, `11labs-Marissa`, `11labs-Dorothy`; Cartesia `cartesia-Cleo`,
  `cartesia-Summer`, `cartesia-Emily`, `cartesia-Evie`; OpenAI `openai-Nova`.
- Friendly and casual for trades and cleaning. Professional and calm for medical or
  legal. Play two to the owner before you pick.

## Step 6: post-call analysis

Set the post-call analysis model to `gpt-4.1` and add extraction fields the owner
will actually read:

- `caller_name`
- `caller_number`
- `what_they_wanted`
- `booking_made` (yes or no)
- `needs_follow_up` (yes or no)

## Step 7: webhooks

- Agent webhook, for call events: `{APP_URL}/api/receptionist/webhook` from the backend skill.
- Inbound webhook, set later on the phone number, not here:
  `{APP_URL}/api/receptionist/router`. That belongs to `retell-number-connect`.

Retell signs every tool call and webhook with the client's API key, and the backend
rejects anything unsigned. If tool calls fail with 401, the key in the app's secrets
is not the key with the webhook badge in Retell, Settings, API Keys.

## Step 8: publish, and the rule that comes with it

Publish the agent.

Then ask the member to add the agent id to the receptionist app's secrets as
`RECEPTIONIST_AGENT_ID` (Dashboard, Secrets) and publish the app again. The router
uses it to send calls on the number to this agent.

**A published Retell agent and its LLM are locked.** You cannot edit them in place.
When something needs to change after publishing:

1. Clone the LLM.
2. Make the change on the clone.
3. Create a new agent version pointing at the clone.
4. Repoint the phone number at the new agent.

Do not fight the version lock, do not try to force an edit through, and do not
delete a working agent to make a change. Clone and repoint. That is the whole
answer.

## Read-back verification, before you say the agent is built

Print these and check each one against what the owner asked for:

1. The agent name, the agent id, and the LLM id.
2. The full role prompt. Confirm out loud that it contains no prices, no hours and
   no service list.
3. The knowledge base id, the exact URLs it crawled, and three facts read out of
   it that you have checked against the website.
4. All four tools, read off the **LLM** object. For each custom tool, read the URL
   character by character against `{BOOKING_API_URL}`.
5. The transfer number, digit by digit, and confirm with the owner that it is not
   the business number.
6. The voice id and the language.
7. Published: yes, and the version number.

Then hand over to `receptionist-test-protocol` and run test step 1, the dashboard
web call, before anything touches a real phone number.

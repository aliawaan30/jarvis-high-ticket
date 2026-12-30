---
name: receptionist-test-protocol
description: The four-step test that decides whether an AI receptionist is actually working. Run it in this order on every build, before the owner tells a client anything is live, and again after any change to the agent, the number or the backend.
---

Version: 2026-12-30.1

# Receptionist Test Protocol

## What this skill is for

"It sounded great in the test" is not working. A build is working when all four
steps below pass, in this order, with the exact success signals written next to
them. Anything less and the owner is about to tell a client something that is not
true.

Run the whole protocol on every new build. Run it again after any change to the
agent, the phone number, the trunk or the booking backend.

## Parameters

- `{TWILIO_NUMBER}` the business line, full international format.
- `{OWN_MOBILE}` the mobile the transfer goes to, full international format. On a
  Twilio trial account this must be a verified number.
- `{AGENT_ID}` the published agent.
- `{APP_URL}` the Base44 app, for checking the Booking entity.

## Step 1: the dashboard web call

Open the Retell dashboard and press the Test button to talk to the agent in the
browser.

What you are testing: does it hold a conversation, does the booking flow work, do
the tools actually fire.

Run a full booking out loud. Give a name, a phone number, an address, say what you
need, and ask for tomorrow. Listen for:

- It asks one question at a time. If it interrogates you with three at once, the
  role prompt is too long or the facts are in the prompt instead of the knowledge
  base.
- It quotes prices that match the client's website. If it invents one, the
  knowledge base is wrong or missing.
- It offers real times, and the date it reads back is genuinely tomorrow. If it
  says a date from a different year, the date rule is not in the tool descriptions.

**Success signal:** the conversation feels normal, and both tool calls show as
executed in the call detail, not failed.

**Then the double booking test.** Start a second web call and ask for exactly the
same day and time you just booked, with a different name. The agent must say that
time was just taken and offer the next free times. Then open the app's Booking table:
one row for the first call, none for the second.

**Then the security test.** Send one POST with no signature to
`{APP_URL}/api/receptionist/booking`. It must answer 401 and create nothing. If it
books anything, stop: the backend is missing its signature check.

Delete the test bookings when these pass.

**What this step can NEVER test:** the transfer. Retell's transfer works on phone
calls only. The dashboard Test button is a web call. Pressing it a hundred times
proves nothing about transfers.

Two practical notes:

- **Use a decent microphone**, especially for a client demo. On a noisy laptop mic
  the speech recognition mangles words. On the live build "callout fee" came
  through as "full outfit".
- **Never host a custom web-call test page on a Base44 function.** Base44 functions
  serve HTML with a content security policy that blocks all scripts, so the page is
  dead in the browser, and Retell refuses web calls from a local file. Use the
  dashboard, or host the page on a real site outside Base44 functions.

## Step 2: the real inbound call

Ring `{TWILIO_NUMBER}` from your own phone.

Run a full booking again, properly, as if you were a customer.

**Success signals, all three:**

1. The agent picks up with the right business greeting.
2. A new row appears in the Booking entity in the app, with the right name, phone,
   address, date and time. Check the date is real, not two years ago.
3. The call events show up from the webhook: call started, call ended, and the
   post-call analysis.

If the conversation was fine but no row appeared, the tool URLs are wrong. Read
them back off the LLM object character by character against the live function URL.

## Step 3: the transfer test

This is the step that gets skipped and it is the one that fails on real clients.

Two ways to run it. Either works.

**Option A, the simple one.** Ring `{TWILIO_NUMBER}`, and part way through say
"can you put me through to a human".

**Option B, placed by API.** Create a phone call through Retell with the business
number as the from number, `{OWN_MOBILE}` as the to number, and `{AGENT_ID}` as the
agent override. Then ask for a human on that call.

**Success signal, and it has two halves. Both must happen:**

1. The call ends with a disconnection reason of `call_transfer`.
2. **Your own mobile rings.**

If the call ends with `call_transfer` but nothing rings, it is not working. If you
hear the error "Transfer call cannot be completed, probably don't have the
permission to perform the transfer", that is almost never about permissions. Go to
the troubleshooting tree in `retell-number-connect` and work the four checks in
order, starting with the termination URI character by character.

## Step 4: check the records after every call

After each test call, open the app and Retell and confirm:

- The Booking row exists and every field is right, especially the date.
- The post-call analysis fields are populated: caller name, what they wanted,
  whether a booking was made.
- The call transcript reads like a conversation a customer would be happy with.

Then delete the test bookings so the client's data starts clean.

## What "working" means, in one line

The agent answered a real call on the real number, a real booking row exists with
the right date, and asking for a human made a real mobile ring. Until all three of
those have happened, the build is not finished, whatever the dashboard says.

## Read-back verification

Print a short pass or fail line for each of the four steps, with the actual
evidence next to it: the greeting you heard, the booking row id, the disconnection
reason, and whether the mobile rang. If any line is a fail, say so plainly and name
which skill fixes it. Do not report a build as ready with a fail on the sheet.

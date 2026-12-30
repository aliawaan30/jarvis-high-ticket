---
name: retell-number-connect
description: Connects a Twilio number to a Retell agent. Imports the number as custom telephony with the exact termination URI, binds the inbound agent, sets the inbound webhook, reads the whole config back, and carries the troubleshooting tree for transfers that fail with a permissions error.
---

Version: 2026-12-30.1

# Retell Number Connect

## What this skill is for

The Twilio side is built. This skill joins it to the voice agent, and it is the
place where one wrong character silently breaks transfers.

Read the gotcha below before you do anything else, because it changes the order you
work in.

## Parameters

- `{TWILIO_NUMBER}` in full international format, from `twilio-number-setup`.
- `{TRUNK_DOMAIN}` the trunk's SIP domain, exactly as Twilio shows it.
- `{ACCOUNT_SID}` and `{AUTH_TOKEN}` the Twilio credentials.
- `{AGENT_ID}` the published Retell agent from `receptionist-agent-builder`.
- `{INBOUND_ROUTER_URL}` the live router endpoint from the backend skill: `{APP_URL}/api/receptionist/router`. It needs `RECEPTIONIST_AGENT_ID` in the app's secrets.
- `{NICKNAME}` a name for this number in Retell, for example
  `{BUSINESS_NAME} main line`.
- `{RETELL_API_KEY}` the owner's Retell key.

## THE GOTCHA, read this first

**The Retell update-phone-number call silently ignores changes to the outbound
trunk config.** It returns success. It updates the modification timestamp. It
changes nothing.

The termination URI can only be set at import. So:

- If the termination URI is wrong, you **delete the number in Retell and import it
  again** with the correct value.
- You **never** try to fix a termination URI with an update or a patch. It will
  look like it worked and it will not have worked, and you will spend the next hour
  debugging the wrong thing.

Deleting the number in Retell does not give up the number. Twilio still owns it.
You are only removing Retell's record of it, and you rebuild that record in one
call. What you must restore after re-importing: the inbound agent, the inbound
webhook and the nickname.

## Step 1: import the number

Import `{TWILIO_NUMBER}` into Retell as **custom telephony** with:

- `termination_uri` set to **exactly `{TRUNK_DOMAIN}`**. Not a shortened version.
  Not one with a hyphen or a digit dropped. Character for character.
- Transport: **TCP**.
- The Twilio account SID and auth token, so Retell can place outbound legs.
- `nickname`: `{NICKNAME}`.

Before you send the import, print the termination URI you are about to use on its
own line and compare it to `{TRUNK_DOMAIN}` character by character. This is a ten
second check that prevents the worst bug in this whole build.

## Step 2: bind the inbound agent

Set the inbound agent on the number to `{AGENT_ID}`.

If the owner is running more than one agent version, bind the **published** one,
and check the version number, not just the name.

## Step 3: set the inbound webhook

Set the number's inbound webhook to `{INBOUND_ROUTER_URL}`.

This is what Retell calls when a call arrives, before the agent speaks, and it is
what lets the router hand the agent per-call variables.

## Step 4: read the whole config back and compare it to intent

Fetch the phone number record from Retell and print every field. Then go through
this list line by line:

1. The phone number, digit by digit against `{TWILIO_NUMBER}`.
2. **The termination URI, character by character against `{TRUNK_DOMAIN}`.** Say
   each character out loud. Do not skim it. Do not trust that it looks right.
3. Transport reads TCP.
4. The inbound agent id matches `{AGENT_ID}`, and it is the published version.
5. The inbound webhook matches `{INBOUND_ROUTER_URL}`.
6. The nickname is set.

If any of lines 1 to 3 is wrong, go to the triage tree. Do not patch it.

## The troubleshooting tree: transfer fails with a permissions error

The exact error is: `Transfer call cannot be completed, probably don't have the
permission to perform the transfer.`

Ignore the word "permission". It is almost never about permissions. Work through
these four checks **in this order** and stop at the first one that is wrong.

### Check 1: the termination URI, character by character

Fetch the number record from Retell. Fetch the trunk from Twilio. Put the
termination URI and the trunk domain next to each other and compare them one
character at a time.

This is the cause most of the time. On the live build the trunk domain ended in
`-001` and the imported termination URI did not, so every transfer was dialling a
trunk that does not exist. Nothing in the error message hinted at that.

If they do not match, go to Check 4.

### Check 2: the trunk transfer mode

Read the trunk's transfer mode from Twilio. It must be `enable-all`. If it is
anything else, set it to `enable-all` and test again. Transfers over SIP need it
and it is not on by default.

### Check 3: the IP access control list

Read the trunk's authentication. There must be an IP access control list attached
containing `18.98.16.120/30`, which is the Retell SBC block. If the trunk has no
credentials and no IP list, Twilio rejects Retell's SIP and the call goes nowhere.
Attach the list and test again.

Also confirm outbound dialling to the country is switched on in Twilio's voice
geographic permissions, and on a trial account, that the transfer target is a
verified number.

### Check 4: the termination URI is wrong, so re-import

Not a patch. A delete and re-import.

1. Read the current config and write down the inbound agent id, the inbound webhook
   URL and the nickname. You are about to lose all three.
2. Delete the number in Retell.
3. Import it again with `termination_uri` set to the **correct** `{TRUNK_DOMAIN}`,
   transport TCP.
4. Restore the inbound agent.
5. Restore the inbound webhook.
6. Restore the nickname.
7. Read the whole config back again, character by character.
8. Test the transfer on a real call, not a web call.

## Two limits that will waste your afternoon if you forget them

- **A web call can never test a transfer.** Retell's transfer only works on phone
  calls. The dashboard Test button is a web call, so it will never prove a transfer
  works no matter how many times you press it.
- **A green dashboard test is not a working phone line.** The only proof is a real
  call to the real number. See `receptionist-test-protocol`.

## Read-back verification before you say the number is connected

Print all six lines from Step 4 again, plus:

7. The trunk transfer mode, read from Twilio, showing `enable-all`.
8. The IP access control list contents, showing `18.98.16.120/30`.
9. The origination URL on the trunk, showing `sip:sip.retellai.com`.

Then hand over to `receptionist-test-protocol` and run steps 2 and 3, the real
inbound call and the transfer test.

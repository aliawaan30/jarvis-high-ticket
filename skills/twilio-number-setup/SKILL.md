---
name: twilio-number-setup
description: Sets up the phone side of an AI receptionist in Twilio. Saves the account credentials correctly, buys the local number, builds the elastic SIP trunk with the settings that make transfers work, turns on the right dialling permissions, and reads every value back before handing over to Retell.
---

Version: 2026-12-30.1

# Twilio Number Setup

## What this skill is for

Retell sells phone numbers in the United States and Canada only. Everywhere else,
the number comes from Twilio and gets connected to Retell over SIP. This skill
builds the Twilio side and hands one exact value to the next skill: the trunk
domain.

Get one character of that domain wrong and every transfer fails with an error
message about permissions that has nothing to do with permissions. That happened on
the live build and it cost a full day. This skill exists so it does not happen
again.

## Parameters

- `{COUNTRY}` and `{AREA_CODE}` where the client's number should look local.
- `{ACCOUNT_SID}` the Twilio Account SID.
- `{AUTH_TOKEN}` the Twilio Auth Token.
- `{TRUNK_NAME}` a name for the trunk, unique to this client.
- `{TRUNK_DOMAIN}` the trunk's SIP domain, which Twilio generates. You do not
  choose the format, you read it back exactly as shown.
- `{TWILIO_NUMBER}` the number you buy, in full international format.

## The trial account, said plainly up front

A brand new Twilio account is a trial account, and a trial account is enough to
build and test the whole thing yourself. Tell the owner this before they reach for a
credit card.

What a trial account gives you:

- One elastic SIP trunk. One is all this build needs.
- Outbound calls only to **verified** numbers. The owner verifies their own mobile
  in Twilio, and that same mobile is the transfer target while testing. It lines up
  exactly.

What it will not do:

- A second trunk. Trying returns error `21244`, "Only one trunk allowed for trial
  accounts".
- Outbound to a number that is not verified.

The upgrade happens at the first paying client, and the client's money pays for it.
Do not tell someone to upgrade before they have one.

Buying a local number in some countries also needs identity paperwork approved
first, which is a separate wait. `[VERIFY: confirm the paperwork requirement for
{COUNTRY} on Twilio's own regulatory guidelines page before promising a go-live
date.]`

## Step 1: credentials, and the five second check that saves an hour

The owner needs the **Account SID** and the **Auth Token** from the Twilio console
home page. Save both into the app's secrets.

**Use the Auth Token. Never use a scoped API key.** Scoped keys hit permission walls
on trunking and on messaging, and every wall looks like a different bug. The Auth
Token has full account access and skips all of it.

Then run this check before you make a single API call:

- An Account SID starts with `AC` and is **34 characters** long.
- An Auth Token is **32 characters** long and does not start with `AC`.

If both values start with `AC`, the same value got pasted twice, or an automatic
secret detector grabbed the wrong line. That is exactly what happened on the live
build, and every Twilio call came back with error `20003 Authenticate` while both
values looked correct on screen. Count the characters. Then make one harmless read
call and confirm it returns the account.

## Step 2: buy the number

- Search Twilio's available local numbers for `{COUNTRY}` with `{AREA_CODE}`.
- Buy one that has **Voice** capability.
- Record `{TWILIO_NUMBER}` in full international format, starting with the plus
  sign.

The number costs a few dollars a month. On a real client the Twilio account sits in
the client's business name and the client pays Twilio directly, so this line never
comes out of the owner's pocket.

## Step 3: create the elastic SIP trunk

Create an elastic SIP trunk named `{TRUNK_NAME}` and set exactly these:

- **Transfer mode: `enable-all`.** Without this, a transfer on a real call fails.
  This is not optional and it is not a default.
- **Authentication: IP access control list.** Create an IP access control list
  containing the Retell SBC block `18.98.16.120/30` and attach it to the trunk.
- **No SIP credentials.** The IP list is the whole auth story. Credentials are one
  more secret to manage, leak and rotate. Do not create any.
- **Origination URL: `sip:sip.retellai.com`**, priority 1, weight 10, enabled.
  This is the address Twilio sends incoming calls to, and it is the same for
  everyone.
- **Secure: off.**
- Caller name lookup: off.
- Recording: do not record at the trunk. Retell handles recording.

Then attach `{TWILIO_NUMBER}` to the trunk.

One consequence to know before you attach it: a number attached to a trunk ignores
every other voice setting on that number. That is fine for the overflow and
always-AI routing modes, which is what this build uses. Time-of-day routing needs a
different setup that does not go through the trunk.

## Step 4: note the trunk domain, exactly as shown

Twilio generates a SIP domain for the trunk. It looks like
`something.pstn.twilio.com`.

**Copy it exactly. Do not type it from memory. Do not shorten it. Do not tidy it
up.** On the live build the real domain ended in `-001` and the version typed into
Retell did not, and every transfer failed for a day with an error about permissions.

Read it back to the owner character by character, including any digits or hyphens,
and save it as `{TRUNK_DOMAIN}`.

## Step 5: dialling permissions

Turn on outbound voice dialling to `{COUNTRY}` in Twilio's voice geographic
permissions. Without it, the agent cannot dial out to transfer a caller, and the
failure looks like a Retell problem when it is a Twilio setting.

On a trial account, also verify the owner's own mobile as a caller ID, because
that is the only number the account is allowed to dial while testing.

## Step 6: read every value back

Print these, one per line, and compare each against the console with the owner
watching:

1. `{ACCOUNT_SID}` first four and last four characters, and its length. Should be
   34, starting `AC`.
2. Auth token length. Should be 32.
3. `{TWILIO_NUMBER}` in full international format, digit by digit.
4. The trunk name and trunk SID.
5. **`{TRUNK_DOMAIN}`, read character by character.** Then have the owner read the
   domain off the Twilio screen out loud while you compare. This one value is the
   whole reason this section exists.
6. Trunk transfer mode. Must read `enable-all`.
7. The IP access control list, and the block inside it. Must read
   `18.98.16.120/30`.
8. The origination URL. Must read `sip:sip.retellai.com`.
9. That the number is attached to the trunk.
10. That outbound dialling to `{COUNTRY}` is enabled.
11. On a trial account, that the owner's mobile shows as a verified number.

Only when all eleven read back correctly do you hand `{TRUNK_DOMAIN}` and
`{TWILIO_NUMBER}` to `retell-number-connect`.

## Things you never do

- Never create a scoped API key for this build.
- Never create SIP credentials when an IP access control list will do.
- Never retype the trunk domain from memory.
- Never tell someone to upgrade Twilio before they have a paying client.
- Never promise a go-live date before the country's identity paperwork is approved.

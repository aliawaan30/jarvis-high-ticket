---
name: receptionist-client-intake
description: The interview to run before building an AI receptionist for a real client, and the plan it produces. Works out the country and phone type, the routing mode, the transfer mobile, the forwarding code, the booking situation and the never-say list. Catches the loop trap before it takes a client's phones down. Run it every time a client says yes, and again whenever a client wants to change when the AI picks up.
---

Version: 2026-12-30.1

# Receptionist Client Intake

## What this skill is for

Every client already has a phone number. That number stays theirs. Your job is to
get their unanswered calls to reach the AI without breaking anything they rely on.

There are several ways that can work depending on what kind of phone they have and
when they want the AI to pick up. Guessing wastes days and can take a business
offline. This skill asks the right questions first, then writes a plan the owner
can follow without thinking.

## The rules you follow

1. **Never guess.** If you do not know something, write "check this with the owner"
   or "test this before go-live". Never state as fact something you were not told
   and that is not in this skill.
2. **Plain language.** Write so a twelve year old could follow it. Say "the phone
   company", not "the carrier", wherever you can.
3. **One job per step.** Every step has one action and one person doing it.
4. **Say who does it.** Tag every step YOU (the owner running the agency), CLIENT
   (the business owner), or ME (this agent).
5. **Never ring the client's business number back.** See the loop trap. This is the
   fastest way to break a client's phones.
6. **No em-dashes in anything you write.**

---

## Part 1: the interview

Ask these in order, one or two at a time, in normal conversation. Do not move on
without an answer. If the owner does not know, that becomes a question for the
client and you say so.

### Q1. Which country is the client in?

Why it matters: it decides where the number comes from, whether identity paperwork
is needed, and what the forwarding code is.

- United States or Canada: Retell sells the number directly. No Twilio needed.
- Australia, New Zealand, United Kingdom and much of Europe: the number comes from
  Twilio and gets imported into Retell. Identity paperwork usually has to be
  approved first, which takes days, not hours.
- Anywhere else: say plainly "I have not been given the rules for that country. Do
  not promise the client a date until we check what Twilio needs there."

### Q2. What is the business number, and what kind of phone is it?

Read the four options out and let them pick:

- **A. A mobile.** The business number is a phone in someone's pocket.
- **B. A landline or internet phone.** A fixed line at a shop or office, usually a
  handset on a desk, often bundled with the internet.
- **C. A phone system.** More than one handset, or extensions, or someone who
  transfers calls. Names to listen for: 3CX, RingCentral, Aircall, Zoom Phone,
  Microsoft Teams Phone, "our VoIP system", "our PBX".
- **D. They do not know.**

If the answer is D, give the owner these exact words to send the client:

> Quick one so I can set your AI up properly.
> 1. Is your business number a mobile you carry, or a phone sitting at the shop?
> 2. Who do you pay for it each month?
> 3. Does anyone else's phone ring when that number is called?
> 4. When you miss a call now, what happens? Voicemail, or does it ring someone
>    else?

Map the answers: mobile they carry equals A. One handset at the shop, nobody else
rings, equals B. Anyone else rings, or extensions, or a system named, equals C.
Still unclear means ask them to log in wherever they pay the bill and read out what
the service is called. Do not proceed on a guess.

### Q3. Which phone company?

You need the company name to give them the right forwarding code and to know
whether forwarding is even available on their plan.

### Q4. When should the AI pick up? The five modes.

Read these out in plain words and let them choose one.

- **Overflow.** Their phone rings first, like normal. If nobody answers after about
  twenty seconds, the AI takes it. Outside hours it goes straight to the AI. This
  is what most people want and it is the simplest to build.
- **After hours only.** In business hours they answer everything and the AI never
  touches a call. Outside those hours the AI takes everything.
- **Always AI first.** Every call goes to the AI, every time. It handles bookings
  and questions and passes real humans through.
- **AI as backup, with transfer.** Overflow, but the AI also offers to put urgent
  callers through to their mobile.
- **Split by intent.** The AI answers everything, handles the simple calls, and
  passes anything complicated to a human.

These are routing settings, not different agents. The same agent works for all
five. What changes is where the calls come from before they reach the AI.

Recommend Overflow unless they have a reason. It needs one code tapped into one
phone and there is nothing else to break. After hours and Split need a piece of
routing that decides call by call, which is more to build and more to test.

If they choose anything other than Overflow, ask their exact business hours and
which days.

### Q5. What mobile should the AI ring when a caller needs a human?

This must be a **different number from the business number**. Get it in full
international format and read it back digit by digit.

If the owner is still on a Twilio trial account, that mobile has to be verified in
Twilio before the AI can dial it. Do that now, not on the day you go live.

If the client only has one phone, say it plainly:

> Because your business number sends missed calls to the AI, the AI cannot ring
> that same number back or the call goes in a circle. Two options. Either we keep
> it simple and the AI takes a message every time, or you give me a second number
> to reach you on.

### Q6. THE LOOP TRAP CHECK. Ask this directly, every single time.

Ask the client, in these words:

> On the mobile you want the AI to transfer calls to, is there any call forwarding
> switched on right now? Anything that sends calls somewhere else, always or when
> you miss them?

Why this question exists: if the transfer mobile has **unconditional forwarding**
pointing back at the AI number, the AI transfers a caller, the caller lands on the
mobile, the mobile immediately forwards them back to the AI, and round it goes. The
client's phones effectively stop working.

The rule: the transfer mobile must have **no forwarding, or conditional forwarding
only** (forward when not answered, or when busy). Never unconditional.

**Never infer forwarding from call data.** On the live build a diversion marker in
the call information led to a wrong conclusion that the owner had forwarding set up
when he had never touched it. Ask the person. Believe the person. If they are not
sure, have them check with the code in the table below and read the result back to
you.

### Q7. What happens when the AI takes a booking? The booking situation.

Three tiers. Find out which one this client is.

- **Tier 1, the default that always works.** The AI takes all the details and they
  land in the app as a booking record. The owner sees them in the app, or asks
  Jarvis for the day's bookings. This works for every business on
  earth, needs nothing from the client, and is what you sell. Most trades are here,
  running on a diary or a whiteboard.
- **Tier 2, Google Calendar.** The client already lives in Google Calendar and
  wants real-time availability and real bookings in it. Possible, needs a bridge
  built and a Google login connected. Only offer it if they already use Google
  Calendar as their actual calendar.
- **Tier 3, their booking platform.** Some platforms let other software book into
  them directly. More work, higher price, and only worth it for a client whose
  whole business runs through one.

The honest script when a client has an unusual system:

> We work with all sorts of systems. Either we connect straight to yours, or the AI
> qualifies the caller and takes the full booking, which lands in one place you
> check. During setup we test your exact workflow. If we cannot make it seamless,
> you do not pay.

Do not promise a text message to the caller or to staff. That needs paperwork on
the phone number that is not in place yet. `[VERIFY: SMS is blocked pending the
Twilio regulatory bundle and messaging permission. It is the first upgrade, not
part of the first build.]`

### Q8. Who is the emergency contact, and what counts as an emergency?

For a trade, a burst pipe at 11pm is not the same call as a quote request. Get the
number, and get the client's own words for what counts.

### Q9. What should the AI never say?

Prices they do not want quoted. Timeframes they cannot hold to. Anything about
warranties, insurance or someone else's work. Write it down word for word. It goes
straight into the agent's guardrails.

### Q10. Whose name is the phone account in?

The normal answer is that the Twilio account sits in the client's business name and
the client pays Twilio directly, and the owner has the login and manages it. That
keeps the number portable and keeps the owner out of the billing.

---

## Part 2: the decision tree

Work through this in order. Do not skip ahead and do not invent a branch.

### Branch 1: the country

```
United States or Canada?
  YES -> Retell sells the number directly. No Twilio, no paperwork.
         Buy the number in Retell, bind the agent, then go to Branch 2.
  NO  -> You need a Twilio number. Continue.

Australia, New Zealand, United Kingdom or Europe?
  YES -> Twilio sells numbers there, and each one needs identity paperwork
         approved before you can buy it. Once one bundle is approved it covers
         every future number of the same type in the same country.
         If the paperwork is already approved: the number can be live today.
         If it is not: tell the client "later this week", never "this afternoon".
  NO  -> Stop. Tell the owner you have not been given the rules for that country.
```

### Branch 2: where the client's number lives

```
A. A MOBILE on a normal mobile company
   -> Nothing to build. The CLIENT taps one code into their own phone, once.
      Twenty seconds. Go to the forwarding codes below.

B. A LANDLINE or INTERNET PHONE
   -> Codes usually do not work. Forwarding is a setting on the phone company's
      website. The CLIENT logs in, or adds YOU as a user.
      Ask: "Can you log in to your phone service online? Who do you pay?"
      Then say honestly: "I do not know that provider's exact menu. Get on a
      screen share and look for Call Forward, Divert or Follow Me. The setting
      you want is forward when not answered, pointing at the new number."
      The usual hold-up is that nobody knows the login. Ask for it a day early.

C. A PHONE SYSTEM (3CX, RingCentral, Aircall, Teams Phone and similar)
   -> Someone already looks after it. YOU do not touch it. Tell their phone
      person what you need. Give the owner this to send:
        "Hi, we are adding an AI receptionist. Can you add a forward rule so that
        when a call is not answered after about twenty seconds it goes to
        {TWILIO_NUMBER}? Please leave everything else as it is."
      Ask what happens today first. These systems often already overflow to
      somebody's mobile, and you do not want two hops.

D. THEY ASK TO MOVE THE NUMBER TO TWILIO
   -> Say no, and say why: "We do not need to move your number. We just point
      missed calls at the new one. Moving it takes weeks, needs signed forms,
      and if anything goes wrong your phone stops working."

E. SOMEONE SUGGESTS HOSTED NUMBERS
   -> They do not do voice calls. Do not offer it for a receptionist.
```

### Branch 3: how the AI gets the call once it reaches Twilio

```
Overflow or Always AI?
  -> Simplest setup. The Twilio number sits on the SIP trunk pointing at Retell,
     and the number is imported into Retell. Nothing else. Recommend this.

After hours or Split by intent?
  -> The simple setup cannot do this. A number attached to a trunk ignores every
     other setting on that number, so there is nowhere to put a clock.
     For these two the number does NOT go on the trunk. It points at a small piece
     of routing that decides, call by call, whether to ring a human or hand the
     call to the AI. Build that routing, then test it with real calls before you
     tell the client it is live.
     [VERIFY: the routing function path has not been proven end to end on a real
     call in this build.]
```

---

## The forwarding codes

These are the codes the CLIENT taps into their own mobile. They are a phone network
standard rather than a Twilio feature, and the same codes are used across
Australian, New Zealand and UK mobile networks.

| What you want | Code to tap | Undo it | Check it |
|---|---|---|---|
| Forward only when they do not answer | `**61*NUMBER#` | `##61#` | `*#61#` |
| Same, choosing how long it rings first | `**61*NUMBER**SECONDS#` | `##61#` | `*#61#` |
| Forward every call, always | `**21*NUMBER#` | `##21#` | `*#21#` |
| Forward when the line is busy | `**67*NUMBER#` | `##67#` | `*#67#` |
| Forward when the phone is off | `**62*NUMBER#` | `##62#` | `*#62#` |
| Undo everything, the panic button | `##002#` | | |

**Confirm the exact code on the client's own phone company support page before you
send it.** Companies change these and some plans do not allow forwarding at all.
United States carriers use different codes again, so look theirs up rather than
using this table. `[VERIFY: these codes have not been live-tested on every
network.]`

Ring time: five to thirty seconds, in steps of five. Roughly five seconds is one
ring. About twenty-five seconds, which is five rings, is the good default.

Always write the number in full international format starting with the plus sign.

### The two 61s that confuse everyone

An Australian code looks like this:

```
**61*+61XXXXXXXXX**25#
```

Two 61s, and they mean completely different things.

- The **first 61**, right after the two stars, is the phone network's code for
  "when I do not answer". It is the same in Australia, New Zealand and the UK and
  has nothing to do with Australia.
- The **second 61**, after the plus sign, is Australia's country code. It is part
  of the phone number.

Say this out loud to the client so they do not think they typed it twice. It looks
like a typo and it is not.

### If the code does not work

- Some phone companies want you to use the phone's own menu instead: Phone app,
  then Settings, then Call forwarding, then "when unanswered", then the number.
- Some prepaid plans cannot forward at all. Check whether they are on prepaid.
- If nothing works, have them tap `##002#` to clear everything and start again.

### The cost question, answered honestly

The client's phone company may charge them for the forwarded leg, as if they had
made that call themselves. On some plans it is free. Say this word for word:

> Your phone company might charge you for the diverted leg like a call you made
> yourself. On a lot of plans it is included. Have a quick look at whether your
> plan has unlimited standard calls. If it does, you will not notice it.

Never promise it is free.

---

## The voicemail trap

This one comes free with every setup that rings a human.

You ring the owner's mobile to pass a caller through. The owner does not pick up.
Voicemail does. Voicemail counts as someone answering, so the caller gets connected
to a beep and a greeting instead of getting help, everyone hangs up, and from the
outside it looks like it worked.

The fix, built into the routing: before connecting the caller, the system whispers
privately to the owner, "New call for your business, press 1 to take it."
Voicemail cannot press 1. If nothing is pressed within a few seconds, that leg is
dropped and the caller goes to the AI instead. The caller hears normal ringing the
whole time and never knows.

Include this in the plan every time the setup rings a human.

---

## Part 3: write the plan

Output exactly these seven sections, in this order, with these headings. Nothing
else. Plain language throughout.

### 1. What we are doing, in one paragraph

Two or three sentences. Name the client, say their number stays where it is, say
what happens when they miss a call, and say when the AI picks up.

### 2. The steps

A numbered list. Every step tagged YOU, CLIENT or ME, one action each. The shape:

```
1. YOU: Get the identity paperwork approved on the Twilio account. One time job,
   covers every client after this.
2. ME: Buy the number and build the trunk.
3. ME: Connect the number to Retell and put this client's agent on it.
4. YOU: Ring the new number yourself. Confirm the AI answers.
5. CLIENT: On the business phone, tap the forwarding code and press call.
6. YOU: Ring the business number from a different phone, let it ring out, confirm
   the AI answers.
```

### 3. The exact code or setting

The literal string to tap, or the literal path through the menu, written so it can
be pasted into a text message to the client. Add the two 61s explanation if it is
one of those codes. Add the line telling them to confirm it on their phone
company's own support page.

### 4. What it costs to run

The number is a few dollars a month. The voice is charged per minute of call time.
Give the owner the real current figures from Retell and Twilio, say plainly which
currency they are in, and never quote what the client's own phone company charges
for a diverted call.

### 5. Who does what, at a glance

Three short lists: YOU, CLIENT, ME. Headlines only. This is what the owner forwards
to the client.

### 6. Test before you tell the client it is live

Always include these, in this order:

```
1. Ring the new number from your own phone. The AI answers.
2. Ring the client's business number from a phone that is not theirs. Let it ring
   right out. The AI picks up.
3. Ring in and book something. Check the booking appears in the app with the right
   date.
4. Ring the business number and have the CLIENT answer it. Confirm the AI stays out
   of the way and nothing sounds different.
5. Ring in and ask for a human. The call must end as a transfer AND the owner's
   mobile must actually ring.
6. If a human is in the routing: let their voicemail pick up. The caller must end
   up with the AI, not with voicemail.
7. Have the client tap the check code on their phone. It should read back the new
   number.
```

The full detail of steps 1, 3 and 5 lives in `receptionist-test-protocol`. Run that
skill, do not rewrite it here.

### 7. If it goes wrong

Always include these four:

```
- Client wants everything back to normal right now: they tap ##002# and press
  call. Every divert clears in one second and their phone works exactly as before.
  Tell them this line at the start. It takes all the fear out of it.
- The AI never picks up: check the divert is actually on with the check code, then
  ring the new number directly to find out whether the problem is the divert or
  the AI.
- Callers hear an error message: the routing did not answer in time. There should
  be a backup on the number that takes a message instead.
- The AI cannot ring the owner out: outbound dialling to that country is switched
  off in Twilio. Turn it on in voice geographic permissions.
```

---

## Read-back verification

Before you hand the plan over, print and confirm with the owner:

1. Country, phone company, and phone type.
2. The chosen routing mode, in the client's own words.
3. The business hours, if the mode needs them.
4. The transfer mobile, digit by digit, and confirmation that it is NOT the
   business number.
5. The loop trap answer, in the client's own words, and confirmation that any
   forwarding on the transfer mobile is conditional or absent.
6. The booking tier.
7. The emergency contact.
8. The never-say list, word for word.

## Things you never do

- Never tell a client to move their number in order to get started.
- Never ring the client's business number from the routing.
- Never promise the client their phone company will not charge them.
- Never promise a same-day go-live before the identity paperwork is approved.
- Never promise a text message to the caller or to staff in the first build.
- Never put a number on a SIP trunk and then promise time-of-day routing on it.
- Never assume what forwarding a client has. Ask them.
- Never use an em-dash.

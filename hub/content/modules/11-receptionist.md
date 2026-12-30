---
module: 0
slug: receptionist
title: AI Receptionist
short: A receptionist that answers the phone in a real voice, takes the details and books the job. Build it once, sell it to every business with a phone.
time: About 2 hours for your first build, then about an hour per client
outcome: A working AI receptionist for a real business, tested on a real phone call, ready to hand over.
gate: Your HUD set up (Module 1). Base44 Builder plan or higher (the booking engine is server code). A Retell account and a Twilio account.
packs: receptionist
missions: none
---

Every missed call is a job that went to someone else. The receptionist answers when the team can't, in a natural voice, takes the caller's details and books the job into its own booking table. If the caller needs a person, it puts them through.

Sell the version that takes the details and books into its own table. Booking straight into a client's existing booking system only works if that system lets other software in, so check before you promise it.

Prices to start with, in USD: 1,000 to 3,000 to set up, plus a monthly fee. Running costs are small: under 20 cents a minute for the voice and about 3 dollars a month for the number, which the client pays directly.

# Get set up

## Install the Receptionist pack {2 min}

[[pack:receptionist]]

1. Download the Receptionist file above. Don't unzip it.

2. In the Jarvis chat, click + and attach it, then send the message below.

```prompt Send to Jarvis, with the file attached
Install the AI Receptionist pack from the attached file. Add every skill inside, replace any older versions, and don't run anything yet. When you're done, show me what you installed and where we start.
```

> see: Jarvis lists 6 skills: client intake, booking backend, agent builder, test protocol, Twilio number setup and Retell number connect.
> fix: Saved your update link in Module 1? You can also just send "Install the Receptionist pack".

## Get your Retell key {5 min}

Retell is the voice. You need your own account for practice. For a real client, the client owns the account.

1. Sign up at [dashboard.retellai.com](https://dashboard.retellai.com/?ref=blake9a) and add a card.

2. In Retell, open Settings, API Keys. Copy the key with the webhook badge. Your booking engine checks every request against that key.

3. Send it to Jarvis once. Base44 stores a pasted key as a secret.

```prompt Send to Jarvis
Here is my Retell API key: [paste it]. Use it only to build my receptionist in Retell. Never repeat it back to me or write it into a file.
```

> see: Jarvis confirms it can reach your Retell account, without showing the key.
> fix: Jarvis says the key is invalid but it isn't? Its Retell connection is the problem, not the key. It falls back to Retell's web API.

# Build it for a business

## Pick a business and collect the details {10 min}

For practice, pick a real local business with a phone number and a website: a plumber, a cleaner, an electrician. You're not selling to them today.

```prompt Send to Jarvis
Use the receptionist client intake skill. I'm practising on [business name], [website], open [hours], in the timezone [for example America/Chicago]. Fill in what you can from their website, ask me only what's missing, and give me the plan.
```

> see: A plan with how calls will reach the receptionist, the hours and slot length, the transfer mobile and the things it must never promise.
> fix: The transfer number must be your own mobile, never the business number. Otherwise a transfer rings back into the receptionist.

## Create the receptionist app {2 min}

In Base44, go to the main page where you build new apps and send this to the build box.

```prompt Send to the Base44 build box
Create an empty app named AI Receptionist. Only a single blank placeholder page. Do not add features, entities or designs yet. I will add files next.
```

> see: A new app with one blank page.
> fix: The builder added more than that? It doesn't matter. The next step only adds files.

## Build the booking engine {15 min}

```prompt Send to Jarvis
Use the receptionist booking backend skill to build the booking side in my AI Receptionist app. Give me the exact message for the app's builder, then walk me through the secret and publishing.
```

1. Paste the message Jarvis gives you into the AI Receptionist app's builder chat.

2. When the "Set secrets" card appears, enter your Retell key as RETELL_API_KEY.

3. Publish the app. Then tell Jarvis "The builder is done".

> see: Jarvis checks the three live addresses: the booking address answers, and a request without Retell's signature is refused.
> fix: Jarvis reports a 404? The route didn't deploy. Publish once more, then ask Jarvis to check again.

## Build the voice {15 min}

```prompt Send to Jarvis
Use the receptionist agent builder skill to build the receptionist in Retell from the intake plan and my booking engine. Play me two voices before you pick one.
```

When Jarvis publishes the agent, add the agent id it gives you to the app's secrets as RECEPTIONIST_AGENT_ID, then publish the app again.

> see: An agent with a short role prompt, the business facts in a knowledge base, four tools, and the transfer number read back digit by digit.
> fix: Tool calls failing with 401? The key in the app's secrets isn't the one with the webhook badge in Retell.

## Talk to it {10 min}

1. In Retell, open your agent and press Test. Book a job out loud for tomorrow.

2. Start a second test and ask for the same time with a different name. It must offer you another time.

```prompt Then send to Jarvis
Use the receptionist test protocol. Show me the bookings from my two test calls, the dates it worked out, whether both tools ran, and the call summaries. Then delete the test bookings.
```

> see: One booking with tomorrow's real date. The second caller was offered other times.
> fix: Use a good microphone. On a noisy laptop mic, words get mangled.

# Give it a phone number

## Set up Twilio {10 min}

1. Open a Twilio account and verify your own mobile.

2. Copy the Account SID and the Auth Token from the Twilio console home page. Use the Auth Token, not an API key.

```prompt Send to Jarvis
Use the Twilio number setup skill. Here are my Twilio Account SID: [paste] and Auth Token: [paste]. Check both before you use them, never repeat them back, and confirm my account answers.
```

> see: Jarvis confirms both lengths and that your account answers.
> fix: Error 20003 Authenticate means the token is wrong. Copy it again from the console home page.

## Buy the number and connect it {15 min}

```prompt Send to Jarvis
Use the Twilio number setup skill to buy one local number in [country] near [area code] with voice, build the SIP trunk and read every value back. Then use the Retell number connect skill to connect it to my receptionist.
```

> see: Your number, the trunk read back value by value, and the number connected to your agent with the router address set.
> fix: Calls fail to transfer with a permissions error? Jarvis has the troubleshooting steps in the Retell number connect skill.

## Ring it {10 min}

```prompt Send to Jarvis
Use the receptionist test protocol and walk me through the phone tests: a booking call, a transfer to my mobile, and a call after hours.
```

> see: The receptionist answers your number, books a real slot, transfers you to your mobile, and every step of the protocol passes.
> fix: Don't tell a client anything is live until every step passes.

# Hand it over

## Set it up for a real client {varies} optional

1. The client creates their own Retell and Twilio accounts, so they stay the owner. They invite you and give you the Administrator role.

2. US and Canadian numbers are instant. Most other countries, including Australia, need a Twilio regulatory bundle. In Australia, calls work straight away with an Australian address on file, and the bundle only unlocks texts. Start it the day they say yes, because approval takes 24 to 48 hours.

3. Run the whole build and the full test protocol again for the client, in their accounts.

```prompt Send to Jarvis
Use the receptionist client intake skill to start [client]'s receptionist. Give me the interview questions for our kickoff call, then the plan with every step tagged for me or the client.
```

> see: The kickoff questions, then a plan where every step says who does it.
> fix: This version doesn't send texts. Never promise a text message to the caller or the client until their number is registered for texting.

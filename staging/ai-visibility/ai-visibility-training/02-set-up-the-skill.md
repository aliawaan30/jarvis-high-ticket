# Lesson 2: Set Up the Skill and Run Your First Check

Jarvis gets a new skill for this work. It includes a website checker: plain code that reads a website exactly the way Google and the AI crawlers do. It catches things you'd never see by looking at the site in your browser.

## Step 1. Get the skill

Send this to Jarvis:

```text
Update my Jarvis 2.0 skills.
```

You should see: Jarvis lists what changed and confirms jarvis-ai-visibility is installed.

If it isn't listed, tell us in your Discord channel before going further.

## Step 2. Check Jarvis has the whole skill

Send this to Jarvis:

```text
Use the AI visibility skill. List the modes you can run, the reference files you have, and confirm you can find the website checker script. Copy the checker to your working folder as visibility_check.py. Don't run anything yet.
```

You should see "checker ready" and:

1. **Free course:** two modes, Snapshot and Coach, and 5 reference files.
2. **High ticket program:** six modes (Snapshot, Full audit, Foundation Sprint, Monthly Care, Sell, Coach), 15 reference files, and the premium report designer.

If Jarvis can't find the script or any reference file, send: "Update my Jarvis 2.0 skills" once more, then repeat this step.

## Step 3. Run your first check on a demo site

We'll use one of the course's own demo websites, so nobody is affected.

Send this to Jarvis:

```text
Use the AI visibility skill. Run the website checker on https://austin-peak-vibe.base44.app with --city "Austin". Then explain each result to me in one plain sentence: what it checked, what it found, and whether it matters.
```

You should see: a list of website checks (W1 to W8), each with pass, partial, fail or not checked, plus a few facts like the platform (Base44) and which AI crawlers are allowed.

Notice two things:

1. It flags the **free base44.app address**. Search engines treat those as test sites. For a real client, the first fix is always their own domain.
2. It shows the **crawler view** and the **browser view**. On Base44 they often differ, because Base44 serves crawlers a ready-made copy of each page. If the crawler view has plenty of text, that's good: AI crawlers can read the site.

## Step 4. Run it on a real local business

Pick any local business website in your target city. A plumber, dentist or roofer is ideal.

Send this to Jarvis:

```text
Use the AI visibility skill. Run the website checker on [website] with --name "[business name]" --phone "[phone from their Google listing]" --city "[city]". Then tell me the three most important problems, with the evidence for each.
```

You should see: three problems, each with proof from the checker. Not opinions.

## Why we trust the checker over "looking"

1. It reads robots.txt, the file that can block ChatGPT's crawler. You can't see that by browsing.
2. It reads the code behind the page for business details (called structured data).
3. It compares pages to each other and flags copy and paste city pages, which Google treats as spam.

## Check yourself

1. The checker says the crawler view is nearly empty. What does that mean for AI answers?
2. A site blocks GPTBot in robots.txt. Is it hidden from ChatGPT search?
3. What's the first fix for any client on a free subdomain?

Answers: 1. AI crawlers that don't run scripts see a blank page, so they can't quote the business. 2. No. GPTBot is for training. ChatGPT search uses OAI-SearchBot. Blocking OAI-SearchBot is the problem. 3. Connect their own domain.

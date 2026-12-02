# Jarvis AI visibility checker. Plain code, no AI. Python 3 standard library only.
# Reads a business website the way search engines and AI crawlers do, and reports
# the website checks (W1 to W8) of the Visibility Score with evidence.
#
# Usage:
#   python3 visibility_check.py <website_url> [--name "Business Name"] [--phone "+1 512 555 0100"]
#                               [--city "Austin"] [--max-pages 15]
#
# Prints JSON. Every check has: id, status (pass, partial, fail, unknown), points, max, evidence.
# "unknown" means the checker could not tell. Never treat unknown as fail.

import sys, re, json, time, html, argparse, difflib, urllib.request, urllib.parse, urllib.error
from html.parser import HTMLParser

BROWSER_UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
GOOGLEBOT_UA = "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"

# Crawlers that matter for search and AI answers. Token is matched against robots.txt groups.
AI_BOTS = [
    ("Googlebot", "Google Search, AI Overviews and AI Mode", True),
    ("Bingbot", "Bing, Copilot, and the Bing index ChatGPT search draws on", True),
    ("OAI-SearchBot", "ChatGPT search answers", True),
    ("ChatGPT-User", "ChatGPT reading a page a user asked about", True),
    ("PerplexityBot", "Perplexity answers", True),
    ("Claude-SearchBot", "Claude search answers", True),
    ("Applebot", "Siri, Spotlight and Apple Maps", True),
    ("GPTBot", "OpenAI model training only. Blocking it does not remove the site from ChatGPT search", False),
    ("ClaudeBot", "Anthropic model training only", False),
    ("Google-Extended", "Gemini training only. Does not affect Google Search or AI Overviews", False),
]

LOCAL_TYPES = {
    "localbusiness", "homeandconstructionbusiness", "professionalservice", "plumber", "electrician",
    "hvacbusiness", "roofingcontractor", "generalcontractor", "housepainter", "locksmith",
    "movingcompany", "dentist", "physician", "medicalbusiness", "medicalclinic", "legalservice",
    "attorney", "realestateagent", "autorepair", "automotivebusiness", "beautysalon", "hairsalon",
    "dayspa", "healthandbeautybusiness", "restaurant", "foodestablishment", "cafeorcoffeeshop",
    "store", "lodgingbusiness", "hotel", "veterinarycare", "childcare", "accountingservice",
    "financialservice", "insuranceagency", "exercisegym", "sportsactivitylocation",
    "emergencyservice", "cleaningservice", "landscaping", "pestcontrol", "physiotherapy",
    "optician", "pharmacy", "notary", "travelagency", "entertainmentbusiness", "storage",
}

NOT_SERVICE_WORDS = ("about", "contact", "blog", "news", "privacy", "terms", "cookie", "career", "job",
                     "login", "account", "cart", "checkout", "faq", "review", "testimonial", "gallery",
                     "team", "sitemap", "policy", "thank", "search", "tag", "category", "author", "feed",
                     "wp-", "cdn-cgi", "admin")

BOT_CHALLENGE = ("just a moment...", "cf-chl", "challenge-platform", "captcha", "attention required",
                 "access denied", "verify you are human")


def fetch(url, ua, timeout=15, limit=3_000_000):
    started = time.time()
    req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",
                                               "Accept-Language": "en"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read(limit)
            charset = r.headers.get_content_charset() or "utf-8"
            return {"ok": True, "status": r.status, "url": r.geturl(), "headers": dict(r.headers),
                    "body": body.decode(charset, "replace"), "seconds": round(time.time() - started, 2)}
    except urllib.error.HTTPError as e:
        try:
            body = e.read(200_000).decode("utf-8", "replace")
        except Exception:
            body = ""
        return {"ok": False, "status": e.code, "url": url, "headers": dict(e.headers or {}), "body": body,
                "seconds": round(time.time() - started, 2), "error": f"HTTP {e.code}"}
    except Exception as e:
        return {"ok": False, "status": 0, "url": url, "headers": {}, "body": "",
                "seconds": round(time.time() - started, 2), "error": str(e)[:200]}


def fetch_any(url):
    # Crawler first. Some firewalls block anything claiming to be Googlebot from a non-Google
    # address, so fall back to a normal browser before calling a page unreadable.
    r = fetch(url, GOOGLEBOT_UA)
    if not r["ok"] and r["status"] in (0, 401, 403, 429, 503):
        r2 = fetch(url, BROWSER_UA)
        if r2["ok"] or r2["status"] != 0:
            return r2
    return r


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.meta = {}
        self.canonical = ""
        self.h1, self.h2 = [], []
        self.ld = []
        self.links = []
        self.images = 0
        self.images_no_alt = 0
        self.text = []
        self.lang = ""
        self._stack = []
        self._skip = 0
        self._cur = None
        self._buf = []

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag == "html":
            self.lang = a.get("lang", "")
        if tag in ("script", "style", "noscript", "template", "svg"):
            self._skip += 1
            if tag == "script" and "ld+json" in a.get("type", "").lower():
                self._cur = "ld"
                self._buf = []
            return
        if tag == "meta":
            key = (a.get("name") or a.get("property") or a.get("http-equiv") or "").lower()
            if key:
                self.meta[key] = a.get("content", "")
        elif tag == "link" and "canonical" in a.get("rel", "").lower():
            self.canonical = a.get("href", "")
        elif tag == "a" and a.get("href"):
            self.links.append(a["href"])
        elif tag == "img":
            self.images += 1
            if not a.get("alt", "").strip():
                self.images_no_alt += 1
        if tag in ("title", "h1", "h2"):
            self._cur = tag
            self._buf = []

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript", "template", "svg"):
            if tag == "script" and self._cur == "ld":
                self.ld.append("".join(self._buf))
                self._cur = None
            self._skip = max(0, self._skip - 1)
            return
        if tag == self._cur and tag in ("title", "h1", "h2"):
            val = re.sub(r"\s+", " ", "".join(self._buf)).strip()
            if tag == "title":
                self.title = val
            elif tag == "h1":
                self.h1.append(val)
            else:
                self.h2.append(val)
            self._cur = None

    def handle_data(self, data):
        if self._cur == "ld":
            self._buf.append(data)
            return
        if self._skip:
            return
        if self._cur in ("title", "h1", "h2"):
            self._buf.append(data)
        if self._cur != "title":
            self.text.append(data)

    def visible_text(self):
        return re.sub(r"\s+", " ", " ".join(self.text)).strip()


def parse(body):
    p = Page()
    try:
        p.feed(body)
    except Exception:
        pass
    return p


def ld_items(blocks):
    items, errors = [], 0
    for raw in blocks:
        try:
            data = json.loads(raw.strip())
        except Exception:
            errors += 1
            continue
        stack = [data]
        while stack:
            d = stack.pop()
            if isinstance(d, list):
                stack.extend(d)
            elif isinstance(d, dict):
                if "@type" in d:
                    items.append(d)
                if "@graph" in d:
                    stack.append(d["@graph"])
    return items, errors


def types_of(item):
    t = item.get("@type", [])
    return [x for x in (t if isinstance(t, list) else [t]) if isinstance(x, str)]


def is_local(item):
    for t in types_of(item):
        tl = t.lower()
        if tl in ("service", "webpage", "website", "organization", "breadcrumblist", "faqpage", "offer"):
            continue
        if tl in LOCAL_TYPES or tl.endswith("business") or tl.endswith("contractor") or tl.endswith("service"):
            return True
    return False


def digits(s):
    d = re.sub(r"\D", "", s or "")
    return d[-9:] if len(d) >= 9 else d


def norm(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def robots_rules(txt):
    groups, agents, rules, last_was_agent = [], [], [], False
    for line in txt.splitlines():
        line = line.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        k, v = [x.strip() for x in line.split(":", 1)]
        k = k.lower()
        if k == "user-agent":
            if not last_was_agent and agents:
                groups.append((agents, rules))
                agents, rules = [], []
            agents.append(v.lower())
            last_was_agent = True
        elif k in ("allow", "disallow"):
            rules.append((k, v))
            last_was_agent = False
        else:
            last_was_agent = False
    if agents:
        groups.append((agents, rules))
    return groups


def root_blocked(groups, token):
    t = token.lower()
    # A group applies when its user-agent equals the bot's token (Applebot-Extended is not Applebot).
    match = [r for a, r in groups if any(x == t for x in a if x != "*")]
    if not match:
        match = [r for a, r in groups if "*" in a]
    if not match:
        return False
    rules = [x for r in match for x in r]
    allow_root = any(k == "allow" and v in ("/", "/*") for k, v in rules)
    disallow_root = any(k == "disallow" and v in ("/", "/*") for k, v in rules)
    return disallow_root and not allow_root


def sitemap_urls(base, robots_txt, host, cap=200):
    cands = re.findall(r"(?im)^\s*sitemap:\s*(\S+)", robots_txt or "") or [urllib.parse.urljoin(base, "/sitemap.xml")]
    urls, seen, status = [], set(), []
    queue = list(cands[:3])
    while queue and len(urls) < cap:
        sm = queue.pop(0)
        if sm in seen:
            continue
        seen.add(sm)
        r = fetch_any(sm)
        status.append({"url": sm, "status": r["status"]})
        if not r["ok"]:
            continue
        locs = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", r["body"])
        if "<sitemapindex" in r["body"]:
            queue.extend(locs[:5])
        else:
            for u in locs:
                if urllib.parse.urlparse(u).netloc.replace("www.", "") == host and u not in urls:
                    urls.append(html.unescape(u))
    return urls, status


def word_list(text, cap=900):
    return re.findall(r"[a-z0-9']+", text.lower())[:cap]


def similarity(a, b):
    # Share of wording two pages have in common, in order. Swapping only a city name keeps it high.
    # Shared menus and footers sit at the start and end of every page, so trim the common
    # opening and closing words first and compare what is left.
    if not a or not b:
        return 0.0
    i = 0
    while i < min(len(a), len(b)) and a[i] == b[i]:
        i += 1
    j = 0
    while j < min(len(a), len(b)) - i and a[-1 - j] == b[-1 - j]:
        j += 1
    a2, b2 = a[i:len(a) - j], b[i:len(b) - j]
    if min(len(a2), len(b2)) < 60:
        return 0.0 if (i + j) < 60 else 1.0
    return difflib.SequenceMatcher(None, a2, b2, autojunk=False).ratio()


def platform(body, headers):
    b = body.lower()
    hs = " ".join(f"{k}:{v}" for k, v in headers.items()).lower()
    for name, marks in [("Base44", ("meta-base44", "base44")), ("WordPress", ("wp-content", "wp-json")),
                        ("Wix", ("wix.com", "_wixcss")), ("Squarespace", ("squarespace",)),
                        ("Shopify", ("cdn.shopify.com",)), ("Webflow", ("webflow.com", "website-files.com")),
                        ("Duda", ("dudaone", "multiscreensite")), ("GoDaddy", ("godaddy", "secureservercdn")),
                        ("Framer", ("framerusercontent.com", "framer.com")), ("Weebly", ("weebly.com",))]:
        if any(m in b or m in hs for m in marks):
            return name
    return "unknown"


def check(cid, label, status, points, mx, evidence):
    return {"id": cid, "label": label, "status": status, "points": points, "max": mx, "evidence": evidence}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--name", default="")
    ap.add_argument("--phone", default="")
    ap.add_argument("--city", default="")
    ap.add_argument("--max-pages", type=int, default=15)
    args = ap.parse_args()

    url = args.url if args.url.startswith("http") else "https://" + args.url
    out = {"input": vars(args), "checked_at": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()),
           "could_not_read": [], "checks": [], "facts": {}, "pages": [], "warnings": []}

    browser = fetch(url, BROWSER_UA)
    crawler = fetch(url, GOOGLEBOT_UA)
    if not browser["ok"] and not crawler["ok"]:
        out["could_not_read"].append({"url": url, "reason": browser.get("error") or crawler.get("error")})
        print(json.dumps(out, indent=2))
        return
    pb, pc = parse(browser["body"]), parse(crawler["body"])
    tb, tc = pb.visible_text(), pc.visible_text()
    # The crawler view is what search and AI systems read. Use the richer of the two.
    main_p, main_r, main_t = (pc, crawler, tc) if len(tc) >= len(tb) else (pb, browser, tb)
    final = main_r["url"]
    parsed = urllib.parse.urlparse(final)
    host = parsed.netloc.replace("www.", "")
    low = (browser["body"] + crawler["body"])[:400_000].lower()
    # Some firewalls block any request that only claims to be a crawler, and let real crawlers
    # (verified by their network address) through. Our fake-crawler request can't tell the difference.
    crawler_low = crawler["body"][:200_000].lower()
    crawler_gated = len(tb) >= 400 and len(tc) < 120 and (
        crawler["status"] in (401, 403, 429, 503)
        or any(m in crawler_low for m in BOT_CHALLENGE + ("checking search engine crawler", "verify", "bot")))
    if any(m in low for m in BOT_CHALLENGE) and len(main_t) < 400:
        out["could_not_read"].append({"url": final, "reason": "bot challenge or access block"})

    robots = fetch_any(urllib.parse.urljoin(final, "/robots.txt"))
    robots_txt = robots["body"] if robots["ok"] and "<html" not in robots["body"][:500].lower() else ""
    robots_unreadable = not robots["ok"] and robots["status"] not in (404, 410)
    groups = robots_rules(robots_txt)
    llms = fetch(urllib.parse.urljoin(final, "/llms.txt"), BROWSER_UA)
    sm_urls, sm_status = sitemap_urls(final, robots_txt, host)

    noindex_meta = "noindex" in main_p.meta.get("robots", "").lower()
    noindex_hdr = "noindex" in str(main_r["headers"].get("X-Robots-Tag", "")).lower()
    free_host = any(host.endswith(h) for h in ("base44.app", "netlify.app", "vercel.app", "wixsite.com",
                                                "squarespace.com", "webflow.io", "github.io", "pages.dev",
                                                "framer.website", "weebly.com", "godaddysites.com"))
    bots = []
    for token, purpose, matters in AI_BOTS:
        bots.append({"bot": token, "purpose": purpose, "needed_for_visibility": matters,
                     "blocked_at_root": root_blocked(groups, token) if robots_txt else False})
    blocked_needed = [b["bot"] for b in bots if b["needed_for_visibility"] and b["blocked_at_root"]]

    items, ld_errors = ld_items(main_p.ld)
    local_items = [i for i in items if is_local(i)]
    site_digits = set(digits(m) for m in re.findall(r"\+?\d[\d\s().\-]{7,}\d", main_t))
    site_digits |= set(digits(h[4:]) for h in main_p.links if h.lower().startswith("tel:"))
    site_digits.discard("")

    out["facts"] = {
        "final_url": final, "https": parsed.scheme == "https", "platform": platform(low, main_r["headers"]),
        "free_subdomain": free_host, "response_seconds": main_r["seconds"], "html_bytes": len(main_r["body"]),
        "text_chars_browser_view": len(tb), "text_chars_crawler_view": len(tc),
        "crawler_request_status": crawler["status"], "crawler_gated_by_firewall": crawler_gated,
        "title": main_p.title, "meta_description": main_p.meta.get("description", ""),
        "h1": main_p.h1[:5], "canonical": main_p.canonical, "lang": main_p.lang,
        "og_title": main_p.meta.get("og:title", ""), "og_image": bool(main_p.meta.get("og:image")),
        "viewport": bool(main_p.meta.get("viewport")), "noindex": noindex_meta or noindex_hdr,
        "images": main_p.images, "images_missing_alt": main_p.images_no_alt,
        "jsonld_types": sorted({t for i in items for t in types_of(i)}), "jsonld_parse_errors": ld_errors,
        "phones_on_page": sorted(site_digits)[:10],
        "robots_txt": "found" if robots_txt else (f"could not read (HTTP {robots['status']})" if robots_unreadable else f"not found (HTTP {robots['status']})"),
        "sitemap": sm_status, "sitemap_url_count": len(sm_urls),
        "llms_txt": "found" if llms["ok"] and "<html" not in llms["body"][:300].lower() else "not found",
        "crawlers": bots,
    }

    # Crawl a sample of pages.
    targets = [u for u in sm_urls if u.rstrip("/") != final.rstrip("/")]
    if not targets:
        for href in main_p.links:
            u = urllib.parse.urljoin(final, href.split("#")[0])
            pu = urllib.parse.urlparse(u)
            if pu.scheme.startswith("http") and pu.netloc.replace("www.", "") == host and u.rstrip("/") != final.rstrip("/") and u not in targets:
                targets.append(u)
    pages = [{"url": final, "title": main_p.title, "description": main_p.meta.get("description", ""),
              "h1": main_p.h1[:2], "words": len(main_t.split()), "_sh": word_list(main_t),
              "city": bool(args.city and args.city.lower() in main_t.lower())}]
    for u in targets[:max(0, args.max_pages - 1)]:
        r = fetch_any(u)
        if not r["ok"]:
            out["could_not_read"].append({"url": u, "reason": r.get("error")})
            continue
        p = parse(r["body"])
        t = p.visible_text()
        its, _ = ld_items(p.ld)
        pages.append({"url": r["url"], "title": p.title, "description": p.meta.get("description", ""),
                      "h1": p.h1[:2], "words": len(t.split()), "_sh": word_list(t),
                      "city": bool(args.city and args.city.lower() in t.lower()),
                      "jsonld_types": sorted({x for i in its for x in types_of(i)})})
    dupes = []
    for i in range(len(pages)):
        for j in range(i + 1, len(pages)):
            s = similarity(pages[i]["_sh"], pages[j]["_sh"])
            if s >= 0.6 and min(pages[i]["words"], pages[j]["words"]) > 80:
                dupes.append({"a": pages[i]["url"], "b": pages[j]["url"], "similarity": round(s, 2)})
    titles = {}
    for p in pages:
        if p["title"]:
            titles.setdefault(p["title"].lower(), []).append(p["url"])
    dup_titles = [v for v in titles.values() if len(v) > 1]
    for p in pages:
        p.pop("_sh", None)
    out["pages"] = pages
    candidates = []
    for p in pages[1:]:
        path = urllib.parse.urlparse(p["url"]).path.lower().strip("/")
        if path and not any(w in path for w in NOT_SERVICE_WORDS) and p["words"] >= 150:
            candidates.append(p["url"])
    out["facts"]["possible_service_or_area_pages"] = candidates
    out["facts"]["near_duplicate_pages"] = dupes
    out["facts"]["duplicate_titles"] = dup_titles

    C = out["checks"]
    # W1 own domain, https, indexable, crawlable by the bots that matter (4)
    probs = []
    if free_host:
        probs.append("free subdomain, search engines treat it as a test site")
    if parsed.scheme != "https":
        probs.append("not https")
    if noindex_meta or noindex_hdr:
        probs.append("homepage is set to noindex")
    if blocked_needed:
        probs.append("robots.txt blocks " + ", ".join(blocked_needed))
    if robots_unreadable:
        out["warnings"].append(f"robots.txt could not be read (HTTP {robots['status']}); crawler access is unknown, check it by hand")
    if not probs:
        C.append(check("W1", "Own domain, https, indexable, open to search and AI crawlers", "pass", 4, 4,
                       "https, indexable, no needed crawler blocked" + ("" if robots_txt else " (no robots.txt found, so nothing is blocked)")))
    else:
        severe = (noindex_meta or noindex_hdr) or "OAI-SearchBot" in blocked_needed or "Googlebot" in blocked_needed or "Bingbot" in blocked_needed
        C.append(check("W1", "Own domain, https, indexable, open to search and AI crawlers",
                       "fail" if severe else "partial", 0 if severe else 2, 4, "; ".join(probs)))
    # W2 readable without running scripts (2)
    if crawler_gated:
        C.append(check("W2", "Content readable without JavaScript", "unknown", 0, 2,
                       f"the site's firewall blocked our test request that claimed to be a crawler (HTTP {crawler['status']}), "
                       f"while the browser view has {len(tb)} characters of text. Real Google and AI crawlers are usually verified "
                       "by their network address and let through, so this does NOT show that AI can't read the site. "
                       "Confirm with Search Console URL inspection or Bing Webmaster Tools before saying anything to the owner"))
        out["warnings"].append("Crawler test request was blocked by a bot firewall; crawler access is unknown, not failed")
    elif len(tc) >= 400:
        C.append(check("W2", "Content readable without JavaScript", "pass", 2, 2,
                       f"crawler view has {len(tc)} characters of text (browser view {len(tb)})"))
    elif len(tc) >= 120:
        C.append(check("W2", "Content readable without JavaScript", "partial", 1, 2,
                       f"crawler view has only {len(tc)} characters of text; check that key content is in the served HTML"))
    else:
        C.append(check("W2", "Content readable without JavaScript", "fail", 0, 2,
                       f"crawler view is nearly empty ({len(tc)} characters). AI crawlers that do not run scripts see a blank page"))
    # W3 dedicated service pages (5): the checker lists candidates; Jarvis confirms against the client's real services.
    C.append(check("W3", "Dedicated page for each main service", "unknown", 0, 5,
                   f"{len(candidates)} possible service or area pages found (listed in facts). Confirm each against the client's top services"))
    # W4 location relevance (2)
    if args.city:
        city_in_head = args.city.lower() in (main_p.title + " " + " ".join(main_p.h1)).lower()
        city_pages = sum(1 for p in pages if p["city"])
        if city_in_head and (city_pages >= 2 or len(pages) == 1):
            C.append(check("W4", "City or area named in titles, headings and content", "pass", 2, 2,
                           f"city in homepage title or H1, and in {city_pages} of {len(pages)} pages read"))
        elif city_pages:
            C.append(check("W4", "City or area named in titles, headings and content", "partial", 1, 2,
                           f"city found in {city_pages} of {len(pages)} pages, " + ("in" if city_in_head else "not in") + " homepage title or H1"))
        else:
            C.append(check("W4", "City or area named in titles, headings and content", "fail", 0, 2,
                           f"'{args.city}' not found on any page read"))
    else:
        C.append(check("W4", "City or area named in titles, headings and content", "unknown", 0, 2, "no --city given"))
    # W5 phone on site matches the listing (2)
    if args.phone:
        want = digits(args.phone)
        if want and want in site_digits:
            C.append(check("W5", "Phone on site matches the Google listing", "pass", 2, 2, "listing phone found on the homepage"))
        elif site_digits:
            C.append(check("W5", "Phone on site matches the Google listing", "fail", 0, 2,
                           f"homepage shows other numbers ({len(site_digits)} found), not the listing phone"))
        else:
            C.append(check("W5", "Phone on site matches the Google listing", "fail", 0, 2, "no phone number found on the homepage"))
    else:
        C.append(check("W5", "Phone on site matches the Google listing", "unknown", 0, 2, "no --phone given"))
    # W6 LocalBusiness structured data with matching details (2)
    if local_items:
        li = local_items[0]
        have = [k for k in ("name", "address", "telephone", "url", "openingHoursSpecification", "areaServed", "sameAs") if li.get(k) or (k == "openingHoursSpecification" and li.get("openingHours"))]
        tel_ok = (not args.phone) or digits(str(li.get("telephone", ""))) == digits(args.phone)
        name_ok = (not args.name) or norm(args.name) in norm(str(li.get("name", ""))) or norm(str(li.get("name", ""))) in norm(args.name)
        ok = {"name", "address", "telephone"} <= set(have) and tel_ok and name_ok
        C.append(check("W6", "LocalBusiness structured data with matching details",
                       "pass" if ok else "partial", 2 if ok else 1, 2,
                       f"type {types_of(li)}, has {have}" + ("" if tel_ok else "; telephone does not match listing") + ("" if name_ok else "; name does not match")))
    else:
        C.append(check("W6", "LocalBusiness structured data with matching details", "fail", 0, 2,
                       "no LocalBusiness type found" + (f" (types present: {out['facts']['jsonld_types']})" if items else " (no structured data at all)")))
    # W7 titles and descriptions (1)
    desc = main_p.meta.get("description", "")
    missing_desc = sum(1 for p in pages if not p["description"])
    if main_p.title and 20 <= len(main_p.title) <= 70 and desc and not dup_titles and missing_desc == 0:
        C.append(check("W7", "Unique, descriptive titles and descriptions", "pass", 1, 1, f"{len(pages)} pages read, no duplicates or gaps"))
    else:
        bits = []
        if not main_p.title:
            bits.append("homepage has no title")
        elif not 20 <= len(main_p.title) <= 70:
            bits.append(f"homepage title is {len(main_p.title)} characters")
        if missing_desc:
            bits.append(f"{missing_desc} of {len(pages)} pages have no meta description")
        if dup_titles:
            bits.append(f"{len(dup_titles)} titles repeated across pages")
        C.append(check("W7", "Unique, descriptive titles and descriptions", "fail", 0, 1, "; ".join(bits)))
    # W8 trust pages (2): about and contact
    paths = " ".join(urllib.parse.urlparse(urllib.parse.urljoin(final, h)).path.lower() for h in main_p.links) + " " + " ".join(sm_urls).lower()
    about, contact = "about" in paths or "our-story" in paths or "team" in paths, "contact" in paths
    st = "pass" if about and contact else ("partial" if about or contact else "fail")
    C.append(check("W8", "About and Contact pages", st, {"pass": 2, "partial": 1, "fail": 0}[st], 2,
                   f"about page {'found' if about else 'not found'}, contact page {'found' if contact else 'not found'}"))

    if dupes:
        out["warnings"].append(f"{len(dupes)} pairs of near-duplicate pages (60 percent or more of the wording in common). Possible doorway pages: review before building more area pages")
    if len(tb) < 200 and len(tc) >= 400:
        out["warnings"].append("Browser view is empty but crawler view has content: the site serves crawlers a prerendered copy (normal on Base44)")
    if not out["facts"]["viewport"]:
        out["warnings"].append("No mobile viewport tag")
    if ld_errors:
        out["warnings"].append(f"{ld_errors} structured data blocks could not be parsed (invalid JSON)")
    got = sum(c["points"] for c in C if c["status"] != "unknown")
    mx = sum(c["max"] for c in C if c["status"] != "unknown")
    out["website_points"] = {"scored": got, "of_checked": mx, "unchecked_max": sum(c["max"] for c in C if c["status"] == "unknown")}
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()

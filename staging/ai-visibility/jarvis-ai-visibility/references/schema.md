# Structured data (JSON-LD)

## What it does and does not do

1. It tells search engines exactly who the business is: name, type, address, phone, hours, area served, and the profiles that belong to it. That consistency helps engines and AI tools match the business across the web.
2. Google says structured data is not required for its AI features and there is no special AI markup. A 2026 Ahrefs study of 1,885 pages found no lift in AI citations from schema alone. So it is hygiene, not a growth lever. Do it right once, then spend effort on reviews, pages and mentions.
3. FAQ rich results ended in Google Search on 7 May 2026. FAQPage markup is still valid and harmless, but it no longer changes how the result looks. Do not sell it.
4. Every value must match what is visible on the page and the NAP master. Never mark up reviews or ratings the business collected about itself (Google calls these self-serving and ignores or penalises them). Never mark up anything not on the page.

## Pick the type

Use the most specific schema.org type that is true: Plumber, Electrician, HVACBusiness, RoofingContractor, GeneralContractor, HousePainter, Locksmith, MovingCompany, Dentist, Physician or MedicalClinic, Attorney or LegalService, RealEstateAgent, AutoRepair, BeautySalon, HairSalon, DaySpa, Restaurant, VeterinaryCare, AccountingService. If none fits, use LocalBusiness or ProfessionalService.

## Template: business with a public address (homepage and Contact page)

```json
{
  "@context": "https://schema.org",
  "@type": "HVACBusiness",
  "@id": "https://www.example.com/#business",
  "name": "Northline Climate",
  "url": "https://www.example.com/",
  "telephone": "+1-512-555-0142",
  "email": "hello@example.com",
  "image": "https://www.example.com/images/team.jpg",
  "logo": "https://www.example.com/images/logo.png",
  "description": "Family owned HVAC company in Austin, Texas, founded in 2009. Repairs, servicing and installs for homes across Austin, Round Rock and Pflugerville.",
  "address": {
    "@type": "PostalAddress",
    "streetAddress": "100 Example St",
    "addressLocality": "Austin",
    "addressRegion": "TX",
    "postalCode": "78701",
    "addressCountry": "US"
  },
  "geo": { "@type": "GeoCoordinates", "latitude": 30.2672, "longitude": -97.7431 },
  "openingHoursSpecification": [
    { "@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday","Tuesday","Wednesday","Thursday","Friday"], "opens": "07:00", "closes": "19:00" },
    { "@type": "OpeningHoursSpecification", "dayOfWeek": "Saturday", "opens": "08:00", "closes": "14:00" }
  ],
  "areaServed": [
    { "@type": "City", "name": "Austin" },
    { "@type": "City", "name": "Round Rock" },
    { "@type": "City", "name": "Pflugerville" }
  ],
  "priceRange": "$$",
  "sameAs": [
    "https://www.google.com/maps?cid=REPLACE_WITH_REAL_CID",
    "https://www.yelp.com/biz/REPLACE",
    "https://www.facebook.com/REPLACE"
  ]
}
```

## Service area business (no public address)

Same as above, but leave out streetAddress and postalCode, keep addressLocality, addressRegion and addressCountry, and leave out geo. List the real areas in areaServed.

## Service pages

On each service page, add a Service item that points to the business:

```json
{
  "@context": "https://schema.org",
  "@type": "Service",
  "name": "AC repair",
  "serviceType": "Air conditioning repair",
  "provider": { "@id": "https://www.example.com/#business" },
  "areaServed": { "@type": "City", "name": "Austin" },
  "url": "https://www.example.com/ac-repair"
}
```

## Rules

1. Replace every example value. Never ship "example.com" or REPLACE.
2. Phone in international format.
3. sameAs: only profiles that belong to the business and are live. The Google Maps link comes from the listing's Share button.
4. Hours must match the Google listing.
5. Test with Google's Rich Results Test or the Schema Markup Validator, then run visibility_check.py and confirm W6 passes on the live site.

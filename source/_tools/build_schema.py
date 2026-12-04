"""Regenerate the home page JSON-LD. FAQPage is built FROM the visible <details> markup,
so schema text always matches on-page text exactly (Google requirement, handover §8).
Usage: python3 _tools/build_schema.py index.html"""
import re, json, sys, html
path = sys.argv[1]
src = open(path, encoding='utf-8').read()

def text(s):
    s = re.sub(r'<[^>]+>', '', s)
    return html.unescape(re.sub(r'\s+', ' ', s)).strip()

faq = []
for m in re.finditer(r'<details class="faq-item"[^>]*>\s*<summary>(.*?)</summary>\s*<div class="faq-a">(.*?)</div>\s*</details>', src, re.S):
    faq.append({"@type": "Question", "name": text(m.group(1)),
                "acceptedAnswer": {"@type": "Answer", "text": text(m.group(2))}})

SITE = "https://www.trunrth.co.za"
ORG = SITE + "/#organization"
places = ["Middelburg", "eMalahleni (Witbank)", "Secunda", "Belfast", "Hendrina", "Bethal", "Ermelo",
          "Standerton", "Lydenburg", "Mbombela (Nelspruit)"]
area = [{"@type": "City", "name": p, "containedInPlace": {"@type": "State", "name": "Mpumalanga"}} for p in places]
area += [{"@type": "State", "name": "Mpumalanga"}, {"@type": "State", "name": "Gauteng"}, {"@type": "Country", "name": "South Africa"},
         {"@type": "GeoCircle", "geoMidpoint": {"@type": "GeoCoordinates", "latitude": -25.7751, "longitude": 29.4645}, "geoRadius": 250000}]
address = {"@type": "PostalAddress", "addressLocality": "Middelburg", "addressRegion": "Mpumalanga", "addressCountry": "ZA"}

graph = [
  {"@type": "Organization", "@id": ORG, "name": "TruNrth Intelligence", "alternateName": "TruNrth",
   "url": SITE + "/", "email": "admin@trunrth.co.za", "telephone": "+27823030857",
   "slogan": "Intelligence for the Visionary",
   "description": "Bespoke business software and automation systems for South African companies, built in Middelburg, Mpumalanga.",
   "logo": {"@type": "ImageObject", "url": SITE + "/logo.png", "width": 1089, "height": 252},
   "image": SITE + "/og-image.png", "address": address,
   "contactPoint": [{"@type": "ContactPoint", "contactType": "sales", "email": "admin@trunrth.co.za",
                     "telephone": "+27823030857", "areaServed": "ZA", "availableLanguage": ["en", "af"]}],
   "sameAs": ["https://www.linkedin.com/company/trunrth-intelligence"]},
  {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": "TruNrth Intelligence",
   "inLanguage": "en-ZA", "publisher": {"@id": ORG}},
  {"@type": ["ProfessionalService", "LocalBusiness"], "@id": SITE + "/#localbusiness", "name": "TruNrth Intelligence",
   "url": SITE + "/", "image": SITE + "/og-image.png", "logo": SITE + "/logo.png",
   "telephone": "+27823030857", "email": "admin@trunrth.co.za", "address": address,
   "geo": {"@type": "GeoCoordinates", "latitude": -25.7751, "longitude": 29.4645},
   "areaServed": area,
   "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
      "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "09:00", "closes": "17:00"}],
   "knowsAbout": ["Custom business software", "Business process automation", "WhatsApp order automation",
                  "Depot and distribution systems", "Accounting practice software", "Construction operations software",
                  "Procurement systems", "Workforce and timesheet systems", "Farm and agribusiness software"],
   "parentOrganization": {"@id": ORG}, "sameAs": ["https://www.linkedin.com/company/trunrth-intelligence"]},
  {"@type": "WebPage", "@id": SITE + "/#webpage", "url": SITE + "/", "name": "Business Software & Automation in Mpumalanga | TruNrth",
   "isPartOf": {"@id": SITE + "/#website"}, "about": {"@id": ORG}, "inLanguage": "en-ZA"},
  {"@type": "FAQPage", "@id": SITE + "/#faq", "mainEntity": faq},
]
ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)
out, n = re.subn(r'(<script type="application/ld\+json">)(.*?)(</script>)', lambda m: m.group(1) + "\n" + ld + "\n" + m.group(3), src, count=1, flags=re.S)
assert n == 1
open(path, 'w', encoding='utf-8').write(out)
print(f"FAQ questions in schema: {len(faq)}")

"""Builds docs/index.html from lists.json. Run: python build.py"""
import json, html, re
from pathlib import Path
HERE = Path(__file__).parent
G = {
 "Dental": "cosmetic-dentist|Cosmetic dentists;pediatric-dentist|Pediatric dentists;emergency-dentist|Emergency dentists;orthodontist|Orthodontists;oral-surgeon|Oral surgeons;endodontist|Endodontists;endodontists-root-canal-specialists|Root canal specialists;periodontist|Periodontists;prosthodontist|Prosthodontists;dental-implant-provider|Dental implant providers;denture-care-center|Denture care centers",
 "Senior and home care": "senior-living-facility|Senior living facilities;assisted-living-facility|Assisted living facilities;nursing-home|Nursing homes;memory-care-facility|Memory care facilities;adult-day-care-center|Adult day care centers;adult-foster-care-service|Adult foster care services;geriatric-care-clinics|Geriatric care clinics;home-health-care-agencies|Home health care agencies;hospice-palliative-care-providers|Hospice and palliative care",
 "Primary and urgent care": "family-medicine-practices|Family medicine practices;internal-medicine-clinics|Internal medicine clinics;pediatric-clinics|Pediatric clinics;urgent-care-clinic|Urgent care facilities;urgent-care-clinics|Urgent care clinics;urgent-care-centers-distinct-from-urgent-care-clinics|Urgent care centers;telemedicine-providers|Telemedicine providers",
 "Medical specialists": "cardiology-clinics|Cardiology clinics;dermatologists|Dermatologists;gastroenterology-centers|Gastroenterology centers;neurology-groups|Neurology groups;oncology-practices|Oncology practices;allergists-immunologists|Allergists and immunologists;podiatrists|Podiatrists;pain-management-clinics|Pain management clinics;sleep-disorder-centers|Sleep disorder centers;dialysis-centers|Dialysis centers;hyperbaric-oxygen-therapy-centers|Hyperbaric oxygen therapy",
 "Surgery": "surgeons|Surgeons;surgery-center|Surgery centers;plastic-surgeon|Plastic surgeons;plastic-surgery|Plastic surgery practices",
 "Eye care": "optometrists|Optometrists;lasikeye-surgeon|LASIK and eye surgeons;lasik-refractive-surgery-centers|LASIK and refractive centers",
 "Rehab and therapy": "physical-therapy-clinic|Physical therapy clinics;occupational-therapy-practices|Occupational therapy practices;speech-language-pathology-clinics|Speech-language pathology;early-intervention-therapy-speechotpt|Early intervention therapy;chiropractors|Chiropractors;massage-therapists|Massage therapists;prosthetics-orthotics-providers|Prosthetics and orthotics",
 "Mental health and addiction": "addiction-treatment-center|Addiction treatment centers;mental-health-counselors|Mental health counselors",
 "Women's health and fertility": "obgyn-practices|OB-GYN practices;fertility-ivf-clinics|Fertility and IVF clinics;genetic-counseling-services|Genetic counseling services",
 "Aesthetics and weight loss": "aesthetic-clinics|Aesthetic clinics;laser-hair-removal-service|Laser hair removal;iv-therapy-clinic|IV therapy clinics;weight-loss-coaching-centers|Weight loss centers",
 "Natural medicine": "acupuncture-clinic|Acupuncture clinics;acupuncture-school|Acupuncture schools;naturopathic-physicians|Naturopathic physicians",
 "Imaging, pharmacy and support": "diagnostic-imaging-center|Diagnostic imaging centers;imaging-radiology-centers-mrict|MRI, CT and radiology centers;pharmacies|Pharmacies;medical-billing-coding-services|Medical billing and coding;wireless-wearable-medical-devices|Wearable medical devices",
 "Veterinary": "emergency-veterinarian|Emergency veterinarians;veterinary-dentist|Veterinary dentists",
 "Other": "college-admissions-counseling|College admissions counseling",
}
NICHE_EMOJI = dict(zip(G, "🦷 🏡 🩺 👨‍⚕️ 🏥 👁️ 🏃 🧠 🤰 ✨ 🌿 🔬 🐾 🎓".split()))
EMOJI = {k: v for v, ks in {
 "😁": "cosmetic-dentist", "🧒": "pediatric-dentist", "🚨": "emergency-dentist emergency-veterinarian", "😬": "orthodontist", "🦷": "oral-surgeon endodontist endodontists-root-canal-specialists periodontist prosthodontist dental-implant-provider denture-care-center",
 "🏡": "senior-living-facility", "🤝": "assisted-living-facility", "🛏️": "nursing-home", "🧠": "memory-care-facility neurology-groups", "☀️": "adult-day-care-center", "🏠": "adult-foster-care-service home-health-care-agencies", "👵": "geriatric-care-clinics", "🕊️": "hospice-palliative-care-providers",
 "👨‍👩‍👧": "family-medicine-practices", "🩺": "internal-medicine-clinics", "👶": "pediatric-clinics fertility-ivf-clinics", "🚑": "urgent-care-clinic urgent-care-clinics urgent-care-centers-distinct-from-urgent-care-clinics", "📱": "telemedicine-providers",
 "❤️": "cardiology-clinics", "🧴": "dermatologists", "🔎": "gastroenterology-centers", "🎗️": "oncology-practices", "🤧": "allergists-immunologists", "🦶": "podiatrists", "💊": "pain-management-clinics pharmacies", "😴": "sleep-disorder-centers", "🩸": "dialysis-centers", "🫁": "hyperbaric-oxygen-therapy-centers",
 "🏥": "surgeons surgery-center", "💉": "plastic-surgeon plastic-surgery", "👓": "optometrists", "👁️": "lasikeye-surgeon lasik-refractive-surgery-centers",
 "🏃": "physical-therapy-clinic", "🖐️": "occupational-therapy-practices", "🗣️": "speech-language-pathology-clinics", "🧩": "early-intervention-therapy-speechotpt", "🦴": "chiropractors", "💆": "massage-therapists", "🦿": "prosthetics-orthotics-providers",
 "🌱": "addiction-treatment-center", "💬": "mental-health-counselors", "🤰": "obgyn-practices", "🧬": "genetic-counseling-services",
 "✨": "aesthetic-clinics laser-hair-removal-service", "💧": "iv-therapy-clinic", "⚖️": "weight-loss-coaching-centers", "🌿": "acupuncture-clinic naturopathic-physicians", "🎓": "acupuncture-school college-admissions-counseling",
 "🩻": "diagnostic-imaging-center imaging-radiology-centers-mrict", "🧾": "medical-billing-coding-services", "⌚": "wireless-wearable-medical-devices", "🐾": "veterinary-dentist"}.items() for k in ks.split()}
def title(s): return re.sub(r"(?<![\w'])[a-z]\w*", lambda m: m[0] if m[0] in ("and", "of") else m[0].capitalize(), s)
L = {x["slug"]: x for x in json.loads((HERE/"lists.json").read_text(encoding="utf-8"))}
placed = [i.split("|")[0] for v in G.values() for i in v.split(";")]
assert len(placed) == 72 and set(placed) == set(L), set(placed) ^ set(L)
assert set(EMOJI) == set(L), set(EMOJI) ^ set(L)
assert title("OB-GYN practices") == "OB-GYN Practices" and title("women's care and speech-language") == "Women's Care and Speech-Language"
assert len({x["id"] for x in L.values()}) == 72

def rows(x):  # listed count, unless the file is clearly smaller than the listing says
    return x["claimed"] if x["est"] >= .8 * x["claimed"] else x["est"]
def short(n): return f"{n/1e6:.1f}M" if n >= 1e6 else f"{n/1e3:.0f}K" if n >= 1e4 else f"{n/1e3:.1f}K"
def size(b): return f"{b/1e9:.1f} GB" if b >= 1e9 else f"{b/1e6:.0f} MB"
slug = lambda s: re.sub(r"[^a-z]+", "-", s.lower()).strip("-")
e = html.escape
def url(x): return f"https://drive.usercontent.google.com/download?id={x['id']}&amp;export=download&amp;confirm=t"
nav, secs, cards = ['<button type="button" data-niche="" aria-pressed="true"><span><span aria-hidden="true">📋</span> All Niches</span><span class="n">72</span></button>'], [], []
for g, v in G.items():
    g, ge = title(g), NICHE_EMOJI[g]
    items = sorted(((s, title(n)) for s, n in (i.split("|") for i in v.split(";"))), key=lambda i: -rows(L[i[0]]))
    nav.append(f'<button type="button" data-niche="{slug(g)}" aria-pressed="false"><span><span aria-hidden="true">{ge}</span> {e(g)}</span><span class="n">{len(items)}</span></button>')
    tr = "".join(f'''<tr data-find="{e((n+" "+L[s]["name"]+" "+g).lower())}"><th scope="row"><span aria-hidden="true">{EMOJI[s]}</span> {e(n)}</th><td class="n">{short(rows(L[s]))}</td><td class="n">{size(L[s]["size"])}</td><td class="act"><a class="btn" href="{url(L[s])}" rel="noreferrer" aria-label="Download {e(n)} CSV, {size(L[s]["size"])}">Download CSV</a></td></tr>''' for s, n in items)
    for s, n in items:
        x, r = L[s], rows(L[s])
        cards.append((n.lower(), f'''<li class="card" data-group="{slug(g)}" data-find="{e((n+" "+x["name"]+" "+g).lower())}" data-name="{e(n.lower())}" data-rows="{r}" data-size="{x["size"]}"><span class="emoji" aria-hidden="true">{EMOJI[s]}</span><h2>{e(n)}</h2><p class="in">{e(g)}</p><p class="big"><span class="n">{short(r)}</span> rows</p><dl class="facts"><div><dt>With phone</dt><dd class="n">{x["phone"]}%</dd></div><div><dt>With website</dt><dd class="n">{x["web"]}%</dd></div><div><dt>File size</dt><dd class="n">{size(x["size"])}</dd></div></dl><a class="btn" href="{url(x)}" rel="noreferrer" aria-label="Download {e(n)} CSV, {size(x["size"])}">Download CSV</a></li>'''))
    secs.append(f'<section class="sheet" data-group="{slug(g)}" aria-labelledby="h-{slug(g)}"><h2 id="h-{slug(g)}"><span aria-hidden="true">{ge}</span> {e(g)}</h2><table><thead><tr><th scope="col">List</th><th scope="col" class="n">Rows</th><th scope="col" class="n">File size</th><th scope="col"><span class="visually-hidden">Download</span></th></tr></thead><tbody>{tr}</tbody></table></section>')
t = (HERE/"template.html").read_text(encoding="utf-8")
(HERE/"docs/index.html").write_text(t.replace("{{NAV}}", "\n".join(nav)).replace("{{CARDS}}", "\n".join(c for _, c in sorted(cards))).replace("{{SECTIONS}}", "\n".join(secs)), encoding="utf-8")
print("built", len(G), "niches,", len(placed), "lists")

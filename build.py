#!/usr/bin/env python3
"""Build centralctjunkremoval.com: homepage, service pages, town pages, hubs, sitemap.

Usage: python3 build.py OUT_DIR [--preview] [--staging HOST]
--preview writes links as page.html so the pages work as plain files.
--staging HOST builds the client preview served at HOST (e.g. ccjr.brightclimb.com):
  every page gets noindex and CNAME is HOST. Go-live: rebuild WITHOUT --staging.
Every slug matches the old Hostinger site so existing Google rankings carry over.
"""
import json, os, sys, html, datetime

OUT = sys.argv[1]
PREVIEW = '--preview' in sys.argv
STAGING = sys.argv[sys.argv.index('--staging') + 1] if '--staging' in sys.argv else None
SITE = 'https://centralctjunkremoval.com'
PHONE, TEL, EMAIL = '(860) 775-6314', '+18607756314', 'info@centralctjunkremoval.com'
GMAPS = 'https://www.google.com/maps?cid=27008466599920550'
HOURS = 'Open 7 days, 8 AM to 7 PM'
TODAY = datetime.date.today().isoformat()
e = html.escape

def link(slug):
    if slug == '':
        return 'index.html' if PREVIEW else '/'
    return f'{slug}.html' if PREVIEW else f'/{slug}'

# ---------- data ----------
# category, name, slug, one-line, paragraph, what we take, photo
C, I, D, Y = 'Clean-outs', 'Single items', 'Demolition', 'Yard and outdoor'
SERVICES = [
 (I,'Junk Removal','junk-removal-ct','Full-service junk removal for homes and businesses.','Point at it and it\'s gone. We remove furniture, appliances, boxes, yard waste and everything in between, load it ourselves and leave the space swept.',['Furniture and mattresses','Appliances and electronics','Boxes, bags and household clutter','Construction and renovation debris'],'trailer-loaded'),
 (I,'Junk Hauling','junk-hauling-ct','Same-week hauling for piles big and small.','Got a pile by the curb, in the driveway or behind the garage? We haul it away in one trip and take donations and recycling to the right places.',['Curbside and driveway piles','Leftover moving junk','Contractor and DIY debris','Bulk trash the town won\'t take'],'bristol-load'),
 (I,'Appliance Removal','appliance-removal-ct','Fridges, washers, dryers, stoves and more.','We disconnect-ready haul old appliances from kitchens, basements and garages. Metal gets recycled and refrigerators are handled the right way.',['Refrigerators and freezers','Washers and dryers','Stoves, ovens and dishwashers','Water heaters and AC units'],'furniture-load'),
 (C,'Attic Clean Outs','attic-clean-outs-ct','We carry it down so you don\'t have to.','Attics fill up slowly and empty hard. We bring everything down the stairs safely, sort donations from trash and leave the attic broom clean.',['Boxes and stored furniture','Old holiday decorations','Insulation-free debris and clutter','Inherited items'],'estate-dumpster'),
 (Y,'Backyard Cleanup','backyard-clean-outs-ct','Reclaim the yard from years of stuff.','Old play sets, broken furniture, brush piles and bags of debris. We clear the yard and haul everything away in one visit.',['Broken patio furniture','Brush and yard waste bags','Old grills and play equipment','Scrap wood and metal'],'yard-load'),
 (C,'Barn Clean Out','barn-clean-outs-ct','Barns, outbuildings and workshops cleared.','We clear barns of old equipment, hay, scrap and decades of storage, and haul it away so the space is usable again.',['Old tools and equipment','Scrap metal and wood','Hay, feed bags and debris','Stored furniture'],'estate-dumpster'),
 (C,'Basement Clean Outs','basement-clean-outs-ct','Wet boxes, old furniture, whatever\'s down there.','We carry everything up and out of the basement, from soggy boxes to old exercise machines, and leave the floor swept.',['Old furniture and mattresses','Water-damaged boxes','Exercise equipment','Paint-free clutter and storage'],'basement-before'),
 (D,'Bathroom Demolition','bathroom-demolition-ct','Tear-out and haul-away before your remodel.','We remove vanities, tubs, toilets, tile and drywall and haul every bit of debris away, so your contractor starts with a clean room.',['Tubs, showers and toilets','Vanities and cabinets','Tile and drywall','All demolition debris'],'trailer-loaded'),
 (Y,'Brush Removal','brush-removal-ct','Branches, brush piles and storm debris.','We load and haul brush piles, cut branches and overgrowth so your yard is clear without renting a dumpster.',['Brush and branch piles','Cut limbs and logs','Overgrowth and vines','Leaf and yard waste bags'],'yard-before'),
 (C,'Clutter Cleanup','clutter-clean-up-ct','A fresh start for any room.','We help you clear clutter room by room. You decide what stays, we haul what goes and donate what we can.',['Room-by-room clutter','Old clothes and toys','Paper and boxes','Furniture you no longer use'],'basement-before'),
 (C,'Commercial Clean Outs','commercial-clean-outs','Offices, retail spaces and warehouses.','We clear commercial spaces fast so you can move in, move out or turn over a unit on schedule.',['Office furniture and cubicles','Retail fixtures and shelving','Warehouse junk and pallets','Electronics and equipment'],'estate-dumpster'),
 (Y,'Debris Clearing','debris-clearing-ct','Construction, renovation and storm debris.','We clear debris from job sites, renovations and storms, and haul it away so the property is safe and clean.',['Wood, drywall and scrap','Roofing and siding debris','Storm-damaged material','Concrete-free job site junk'],'trailer-loaded'),
 (D,'Deck Demolition','deck-demolition-ct','Old decks torn down and hauled away.','We take apart rotting or unsafe decks board by board, pull the railings and stairs, and haul all of it away.',['Deck boards and framing','Railings and stairs','Lattice and skirting','All lumber and hardware'],'yard-load'),
 (I,'Elliptical Removal','elliptical-removal-ct','Heavy machines out of basements and bedrooms.','Ellipticals are awkward and heavy. We take them apart if needed and carry them out without scuffing your walls.',['Ellipticals of any brand','Disassembly when needed','Upstairs and basement removal','Recycling of metal parts'],'furniture-load'),
 (C,'Estate Clean Outs','estate-clean-outs-ct','Respectful clean-outs for families and executors.','We handle estate clean-outs with care: setting aside items you want to keep, donating what we can and clearing the rest.',['Whole-home clean-outs','Donation drop-offs','Coordination with realtors','Broom-clean finish'],'estate-dumpster'),
 (I,'Exercise Equipment Removal','exercise-equipment-removal','Treadmills, bikes, weights and home gyms.','We remove heavy exercise equipment from anywhere in the house, including basements and second floors.',['Treadmills and ellipticals','Exercise bikes and rowers','Weight benches and racks','Home gym machines'],'furniture-load'),
 (D,'Fence Removal','fence-removal-ct','Old fences pulled and hauled.','We take down wood, chain-link and vinyl fencing, pull posts where possible and haul every piece away.',['Wood and vinyl fence panels','Chain-link fencing','Posts and gates','All fence debris'],'yard-load'),
 (C,'Foreclosure Clean Outs','foreclosure-clean-outs','Fast turnovers for banks, investors and realtors.','We clear foreclosed and abandoned properties quickly so they can be listed, repaired or rented.',['Whole-property clean-outs','Left-behind furniture and trash','Garage and yard debris','Broom-clean finish'],'estate-dumpster'),
 (I,'Furniture Removal','furniture-removal-ct','Couches, sectionals, dressers and more.','We carry out furniture from any room, including tight stairways, and donate pieces that are still in good shape.',['Couches, sectionals and recliners','Dressers, beds and mattresses','Tables, desks and chairs','Patio furniture'],'furniture-load'),
 (C,'Garage Clean Out','garage-clean-outs-ct','Get your car back in the garage.','We clear years of garage clutter, from old tools and bikes to boxes and paint-free junk, and sweep up before we leave.',['Boxes and stored items','Old bikes, tools and equipment','Shelving and workbenches','Scrap and recycling'],'crew-loading'),
 (Y,'Green Waste Removal','green-waste-removal-ct','Leaves, brush and yard waste bags.','We pick up bagged leaves, brush, clippings and garden waste and take them to proper green-waste disposal.',['Leaf and lawn bags','Brush and clippings','Garden and landscape waste','Small stumps and logs'],'yard-before'),
 (C,'Hoarder Home Cleanout','hoarder-homes-cleanout-ct','Discreet, judgment-free help.','We work at your pace, room by room, with respect and discretion, and haul everything away so the home is livable again.',['Room-by-room clearing','Discreet unmarked scheduling on request','Donation and recycling','Broom-clean finish'],'basement-before'),
 (I,'Hot Tub Removal','hot-tub-removal-ct','Old hot tubs cut up and hauled away.','We disconnect-ready remove old hot tubs and spas, cutting them down when needed to get them out of the yard.',['Hot tubs and spas','Covers and steps','Cutting down for removal','Haul-away of all pieces'],'yard-load'),
 (C,'House Clean Outs','house-clean-outs','Whole-house clean-outs, top to bottom.','Moving, downsizing or selling? We clear the whole house, attic to basement, and leave it ready for the next step.',['Every room, attic and basement','Garage and yard','Donation drop-offs','Broom-clean finish'],'estate-dumpster'),
 (D,'Kitchen Demolition','kitchen-demolition-ct','Cabinets, counters and appliances out.','We tear out cabinets, countertops and old appliances and haul the debris, so your remodel starts on time.',['Cabinets and countertops','Old appliances','Flooring and drywall','All demolition debris'],'trailer-loaded'),
 (I,'Lawn Mower Removal','lawn-mower-removal-ct','Dead mowers and yard machines.','We pick up old push mowers, riding mowers, snow blowers and other yard equipment and recycle the metal.',['Push and riding mowers','Snow blowers','Trimmers and yard tools','Metal recycling'],'bristol-load'),
 (D,'Light Demolition','light-demolition-ct','Small tear-downs without the big contractor.','We handle light demolition like sheds, decks, interior tear-outs and fences, and haul away all of the debris.',['Sheds and playsets','Decks and fences','Interior tear-outs','All debris hauled'],'crew-loading'),
 (I,'Mattress Removal','mattress-removal','Mattresses and box springs, any size.','We remove mattresses and box springs from any room and recycle them where possible.',['Mattresses of any size','Box springs and frames','Futons and sleeper sofas','Recycling where possible'],'furniture-load'),
 (C,'Office Clean Outs','office-clean-outs','Office furniture, files and equipment.','We clear offices of desks, chairs, cubicles and old equipment, after hours if you need it.',['Desks, chairs and cubicles','Filing cabinets','Old electronics','Breakroom appliances'],'estate-dumpster'),
 (D,'Pool Removal','pool-removal-ct','Above-ground pools taken down and hauled.','We take down above-ground pools, including walls, liners and decking, and haul all of it away.',['Above-ground pool walls and frames','Liners and covers','Pool decks and steps','All debris hauled'],'yard-load'),
 (C,'Property Clean Outs','property-clean-outs-ct','Rentals, flips and turnovers.','We clear rental units and investment properties between tenants or before a sale, fast.',['Tenant turnovers','Flip and renovation prep','Garage, yard and basement','Broom-clean finish'],'estate-dumpster'),
 (C,'Shed Clean Outs','shed-clean-outs','Clear the shed without the headache.','We empty sheds of old tools, mowers, scrap and junk, and haul it all away.',['Old tools and equipment','Mowers and yard machines','Scrap and debris','Shelving and storage'],'bristol-load'),
 (D,'Shed Demolition','shed-demolition-ct','Old sheds torn down and gone.','We tear down old sheds, load every board and panel, and leave the spot ready for something new.',['Wood, metal and vinyl sheds','Floor frames and platforms','Contents removal','All debris hauled'],'crew-loading'),
 (C,'Storage Clean Outs','storage-clean-outs','Storage spaces cleared out.','We clear out storage rooms, closets and spare spaces and haul away what you don\'t need.',['Boxes and bins','Old furniture','Seasonal items','Donation drop-offs'],'basement-before'),
 (C,'Storage Unit Clean Outs','storage-unit-clean-outs-ct','Stop paying rent on stuff you don\'t use.','We meet you at the storage facility, empty the unit and haul everything away so you can close it out.',['Full storage unit clean-outs','Furniture and boxes','Donation drop-offs','Unit left empty and swept'],'trailer-loaded'),
 (Y,'Storm Cleanup','storm-cleanup-ct','Fast help after Connecticut storms.','After a storm we haul away fallen branches, damaged furniture and debris so you can get back to normal.',['Fallen limbs and brush','Damaged outdoor furniture','Water-damaged items','Fence and shed debris'],'yard-before'),
 (D,'Swing Set Removal','swing-set-removal','Old playsets taken apart and hauled.','We take apart wooden and metal swing sets and playsets and haul every piece away.',['Wood and metal swing sets','Playsets and forts','Trampolines','All hardware and lumber'],'yard-load'),
 (I,'Treadmill Removal','treadmill-removal-ct','Treadmills out of any room.','Treadmills are heavy and awkward. We take them apart if needed and carry them out safely.',['Treadmills of any brand','Disassembly when needed','Basement and upstairs removal','Metal recycling'],'furniture-load'),
 (I,'Weight Bench Removal','weight-bench-removal-ct','Benches, racks and weights.','We remove weight benches, squat racks, plates and dumbbells from home gyms anywhere in the house.',['Weight benches and racks','Plates and dumbbells','Home gym machines','Metal recycling'],'furniture-load'),
]

COUNTY = {
 'Middlesex': 'Centerbrook Chester Clinton Cromwell|Deep River|Durham|East Haddam|East Hampton|Essex|Haddam|Ivoryton|Killingworth|Middle Haddam|Middlefield|Middletown|Old Saybrook|Portland|Rockfall|Westbrook',
 'Hartford': 'Avon|Berlin|Bloomfield|Bristol|Burlington|East Hartford|East Windsor|Enfield|Farmington|Glastonbury|Hartford|Manchester|Marlborough|New Britain|Newington|Plainville|Rocky Hill|Southington|West Hartford|Wethersfield|Windsor|Windsor Locks',
 'New Haven': 'Branford|Cheshire|East Haven|Guilford|Hamden|Madison|Meriden|Middlebury|Milford|Naugatuck|New Haven|North Branford|North Haven|Orange|Oxford|Prospect|Seymour|Southbury|Wallingford|Waterbury|West Haven|Wolcott',
 'Tolland': 'Ellington',
}
TOWN_COUNTY = {}
for c, s in COUNTY.items():
    for t in s.replace('Centerbrook Chester Clinton Cromwell', 'Centerbrook|Chester|Clinton|Cromwell').split('|'):
        TOWN_COUNTY[t] = c
TOWNS = sorted(TOWN_COUNTY)
def town_slug(t):
    return ('chesire' if t == 'Cheshire' else t.lower().replace(' ', '-')) + '-ct-junk-removal'
# towns where we have real job photos in the Drive
TOWN_PHOTO = {'Marlborough': 'yard-before', 'Middlefield': 'carport-before', 'Bristol': 'bristol-load', 'Middletown': 'furniture-load'}

REVIEWS = [
 ('Same day service. Called at noon had items picked up at 4. Texted us when they were on way and called when they arrived.', 'J. V.'),
 ('They showed up on time and the price was fair with no hidden fees! I\'d definitely recommend, thanks guys!', "D'Andrea C."),
 ('Arrived when they said they would, communicated clearly from start to finish and accommodated additional last minute items.', 'Christine B.'),
 ('Mike and his team were absolutely wonderful. Very professional, courteous, and hardworking.', 'Nancy L.'),
 ('They showed up on time, were professional, and got everything out quickly without any hassle. The price was fair.', 'Eddie F.'),
]
ITEMS = ['Furniture','Appliances','Mattresses','Garage or basement','Whole house or estate','Yard waste or brush','Hot tub','Shed, deck or fence','Something else']
FAQ = [
 ('How much does junk removal cost?', 'Every job is priced individually. The price depends on what\'s going, how much there is, where it sits (a second floor or crawl space takes more work than a driveway pile) and how it has to be disposed of. Send photos through the quote form or by text and we\'ll give you a firm price before any work starts.'),
 ('Do I need to bring anything outside?', 'No. Point to it and we carry it out from wherever it is: attics, basements, upstairs bedrooms, sheds and backyards.'),
 ('How soon can you come?', 'We\'re open 7 days, 8 AM to 7 PM. Many jobs are done the same week, and we fit in same-day pickups when the schedule allows. Call or text to check today\'s openings.'),
 ('What can\'t you take?', 'Hazardous materials like paint, chemicals, fuel, propane tanks and asbestos. If you\'re not sure about an item, ask and we\'ll tell you straight.'),
 ('Do I have to be home?', 'Not always. For outdoor piles, garages and curbside items we can often work from photos and a confirmed quote by text.'),
 ('Do you work with landlords, realtors and businesses?', 'Yes. We handle rental turnovers, estate and foreclosure clean-outs, office clean-outs and contractor debris.'),
]

# ---------- building blocks ----------
def stars(n=5):
    return '<span class="stars" aria-hidden="true">' + '★' * n + '</span>'

def business_ld():
    return {
      '@context': 'https://schema.org', '@type': 'LocalBusiness', '@id': SITE + '/#business',
      'name': 'Central CT Junk Removal', 'url': SITE + '/', 'telephone': '+1-860-775-6314', 'email': EMAIL,
      'logo': SITE + '/assets/logo.webp', 'image': [SITE + '/assets/jobs/crew-team.webp', SITE + '/assets/crew-trailer.webp'],
      'description': 'Locally owned junk removal and light demolition based in Middletown, Connecticut.',
      'address': {'@type': 'PostalAddress', 'addressLocality': 'Middletown', 'addressRegion': 'CT', 'addressCountry': 'US'},
      'areaServed': [{'@type': 'City', 'name': t + ', CT'} for t in TOWNS],
      'openingHoursSpecification': [{'@type': 'OpeningHoursSpecification', 'dayOfWeek': ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'], 'opens': '08:00', 'closes': '19:00'}],
      'hasMap': GMAPS,
      'sameAs': ['https://www.facebook.com/people/Central-CT-Junk-Removal/61583485568930/', 'https://www.instagram.com/centralctjunkremoval/', 'https://www.tiktok.com/@centralctjunkremoval', 'https://x.com/Centralctjunk', GMAPS],
    }

def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace('</', '<\\/') + '</script>'

def crumbs_ld(items):
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + ('/' if s == '' else '/' + s)} for i, (n, s) in enumerate(items)]}

def faq_ld(faqs):
    return {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faqs]}

def head(title, desc, slug, extra_ld=(), img='assets/jobs/crew-team.webp', search=None):
    canon = SITE + ('/' if slug == '' else '/' + slug)
    lds = ''.join(ld(x) for x in extra_ld)
    s = f'<meta name="claude:search" content="{e(search)}">\n' if search else ''
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
{'<meta name="robots" content="noindex">' + chr(10) if STAGING else ''}{s}<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Central CT Junk Removal">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{SITE}/{img}">
<meta name="twitter:card" content="summary_large_image">
<meta name="geo.region" content="US-CT">
<meta name="geo.placename" content="Middletown">
<link rel="icon" href="assets/favicon.png">
<link rel="apple-touch-icon" href="assets/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Display:wght@700;800;900&family=Public+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/site.css">
{ld(business_ld())}{lds}
</head>
<body>
'''

def header():
    return f'''<div class="util"><div class="wrap"><span class="hide">Locally owned in Middletown, CT. {HOURS}.</span><a href="tel:{TEL}">Call or text {PHONE}</a></div></div>
<header>
  <div class="wrap hd">
    <a class="brand" href="{link('')}" aria-label="Central CT Junk Removal home"><img src="assets/logo.webp" alt="Central CT Junk Removal logo" width="56" height="56"><span><b>Central CT</b><small>Junk Removal</small></span></a>
    <nav aria-label="Main"><a href="{link('')}#jobs">Before &amp; after</a><a href="{link('')}#videos">Videos</a><a href="{link('services-junk-removal-ct')}">Services</a><a href="{link('junk-removal-service-locations-ct')}">Service area</a><a href="{link('')}#reviews">Reviews</a><a href="{link('')}#faq">FAQ</a></nav>
    <a class="call" href="tel:{TEL}"><span>Call or text</span><b>{PHONE}</b></a>
    <a class="btn" href="{link('request-quote')}">Free quote</a>
  </div>
</header>
'''

def footer():
    pop = [('Furniture removal','furniture-removal-ct'),('Appliance removal','appliance-removal-ct'),('Garage clean-outs','garage-clean-outs-ct'),('Estate clean-outs','estate-clean-outs-ct'),('Hot tub removal','hot-tub-removal-ct'),('Shed demolition','shed-demolition-ct')]
    towns = ['Middletown','Cromwell','Meriden','Wallingford','Glastonbury','Hartford']
    return f'''<section class="cta">
  <img class="logo-bg" src="assets/logo.webp" alt="" aria-hidden="true">
  <div class="wrap">
    <div><h2>Let's clear it out.</h2><p>Free quotes, 7 days a week.</p></div>
    <div class="acts"><a class="btn w" href="{link('request-quote')}">Get my free quote</a><a class="btn o" href="tel:{TEL}">{PHONE}</a></div>
  </div>
</section>
<footer>
  <div class="wrap">
    <div class="fb"><img src="assets/logo.webp" alt="Central CT Junk Removal logo" loading="lazy" width="84" height="84"><p>Locally owned junk removal and light demolition from Middletown, CT.</p><p><a href="tel:{TEL}">{PHONE}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a><br>{HOURS}</p></div>
    <div><h4>Popular</h4><ul>{''.join(f'<li><a href="{link(s)}">{n}</a></li>' for n, s in pop)}</ul></div>
    <div><h4>Towns</h4><ul>{''.join(f'<li><a href="{link(town_slug(t))}">{t}</a></li>' for t in towns)}<li><a href="{link('junk-removal-service-locations-ct')}">All towns</a></li></ul></div>
    <div><h4>Company</h4><ul><li><a href="{link('services-junk-removal-ct')}">All services</a></li><li><a href="{link('request-quote')}">Request a quote</a></li><li><a href="{GMAPS}" target="_blank" rel="noopener">Google reviews</a></li><li><a href="https://www.facebook.com/people/Central-CT-Junk-Removal/61583485568930/" target="_blank" rel="noopener">Facebook</a></li><li><a href="https://www.instagram.com/centralctjunkremoval/" target="_blank" rel="noopener">Instagram</a></li><li><a href="https://www.tiktok.com/@centralctjunkremoval" target="_blank" rel="noopener">TikTok</a></li></ul></div>
    <div class="legal"><span>© {datetime.date.today().year} Central CT Junk Removal, Middletown, CT</span><a href="https://brightclimb.com" target="_blank" rel="noopener">Powered by Bright Climb</a></div>
  </div>
</footer>
<div class="mbar"><a class="btn o" style="color:#fff" href="tel:{TEL}">Call</a><a class="btn o" style="color:#fff" href="sms:{TEL}">Text</a><a class="btn" href="{link('request-quote')}">Quote</a></div>
<datalist id="townlist"></datalist>
<script>window.CCJR={json.dumps({'towns': TOWNS, 'items': ITEMS})};</script>
<script src="assets/site.js"></script>
</body>
</html>
'''

FORM_HIDDEN = f'''<input type="hidden" name="_subject" value="New quote request from centralctjunkremoval.com">
      <input type="hidden" name="_template" value="table">
      <input type="hidden" name="_captcha" value="false">
      <input type="text" name="_honey" style="display:none" tabindex="-1" autocomplete="off" aria-hidden="true">
      <input type="hidden" name="Items" id="itemsField">'''

def big_form(page_label):
    return f'''<form class="q" id="qform" action="https://formsubmit.co/{EMAIL}" method="POST" enctype="multipart/form-data" novalidate>
      {FORM_HIDDEN}
      <input type="hidden" name="Page" value="{e(page_label)}">
      <div class="qhead"><h3>Free quote</h3><span id="qcount">Step 1 of 3</span></div>
      <div class="prog"><i class="on"></i><i></i><i></i></div>
      <div class="step on" data-s="1">
        <p class="ql">What needs to go?</p>
        <div class="chips" id="chips"></div>
        <label class="f" for="details">Anything we should know? <em>(optional)</em></label>
        <textarea class="t" id="details" name="Details" placeholder="Second-floor couch, old fridge in the garage..."></textarea>
      </div>
      <div class="step" data-s="2">
        <p class="ql">Where and when?</p>
        <div class="two">
          <div><label class="f" for="town">Town</label><input class="t" id="town" name="Town" list="townlist" autocomplete="address-level2"></div>
          <div><label class="f" for="when">When</label><select class="t" id="when" name="Timing"><option>As soon as possible</option><option>This week</option><option>Next week</option><option>I'm flexible</option></select></div>
        </div>
        <label class="f" for="addr">Street address <em>(optional)</em></label>
        <input class="t" id="addr" name="Address" autocomplete="street-address">
        <label class="f">Photos <em>(optional, but they speed up your quote)</em></label>
        <label class="drop" for="photos"><svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#1b3a8a" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 7h3l2-3h6l2 3h3v13H4z"/><circle cx="12" cy="13" r="4"/></svg><span><b>Add photos</b>The pile, the room or the item</span><input type="file" id="photos" name="attachment" accept="image/*" multiple></label>
        <div class="thumbs" id="thumbs"></div>
      </div>
      <div class="step" data-s="3">
        <p class="ql">Where do we send your quote?</p>
        <label class="f" for="name">Name</label>
        <input class="t" id="name" name="Name" autocomplete="name">
        <div class="two">
          <div><label class="f" for="phone">Mobile number</label><input class="t" id="phone" name="Phone" type="tel" inputmode="tel" autocomplete="tel"></div>
          <div><label class="f" for="email">Email <em>(optional)</em></label><input class="t" id="email" name="email" type="email" autocomplete="email"></div>
        </div>
        <label class="f" for="pref">Best way to reach you</label>
        <select class="t" id="pref" name="Contact preference"><option>Text me</option><option>Call me</option><option>Email me</option></select>
      </div>
      <div class="step done" data-s="4" id="done"></div>
      <p class="err" id="qerr" role="alert"></p>
      <div class="qnav" id="qnav"><button type="button" class="btn back" id="qback" hidden>Back</button><button type="submit" class="btn" id="qnext">Next</button></div>
      <p class="qalt">Rather talk to a person? Call or text <a href="tel:{TEL}">{PHONE}</a></p>
    </form>'''

def side_form(page_label, town=''):
    return f'''<form class="q mini" id="qform" action="https://formsubmit.co/{EMAIL}" method="POST" enctype="multipart/form-data" novalidate>
      {FORM_HIDDEN}
      <input type="hidden" name="Page" value="{e(page_label)}">
      <div class="qhead"><h3>Free quote</h3><span>{stars()} 5.0 on Google</span></div>
      <div class="step on" data-s="1">
        <label class="f" for="details">What needs to go?</label>
        <textarea class="t" id="details" name="Details" placeholder="A couch, an old fridge, a garage full..."></textarea>
        <div class="two">
          <div><label class="f" for="town">Town</label><input class="t" id="town" name="Town" list="townlist" value="{e(town)}" autocomplete="address-level2"></div>
          <div><label class="f" for="name">Name</label><input class="t" id="name" name="Name" autocomplete="name"></div>
        </div>
        <label class="f" for="phone">Mobile number</label><input class="t" id="phone" name="Phone" type="tel" inputmode="tel" autocomplete="tel">
        <label class="drop" for="photos" style="margin-top:14px"><svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#1b3a8a" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 7h3l2-3h6l2 3h3v13H4z"/><circle cx="12" cy="13" r="4"/></svg><span><b>Add photos</b>Optional, speeds up your quote</span><input type="file" id="photos" name="attachment" accept="image/*" multiple></label>
        <div class="thumbs" id="thumbs"></div>
      </div>
      <div class="step done" data-s="2" id="done"></div>
      <p class="err" id="qerr" role="alert"></p>
      <div class="qnav" id="qnav"><button type="submit" class="btn" id="qnext">Get my free quote</button></div>
      <p class="qalt">Or call or text <a href="tel:{TEL}">{PHONE}</a></p>
    </form>'''

def reviews_band(n=3):
    figs = ''.join(f'<figure>{stars()}<blockquote>{e(q)}</blockquote><figcaption>{e(a)}, Google review</figcaption></figure>' for q, a in REVIEWS[:n])
    return f'''<section class="revs" id="reviews">
  <div class="wrap">
    <div class="top">
      <div class="score">5.0<small>{stars()} from 50 Google reviews</small></div>
      <a class="more" href="{GMAPS}" target="_blank" rel="noopener">Read every review on Google</a>
    </div>
    <div class="rgrid">{figs}</div>
  </div>
</section>'''

def faq_block(faqs, title='Good questions'):
    items = ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faqs)
    return f'<section class="faq" id="faq"><div class="wrap"><h2>{title}</h2><div>{items}</div></div></section>'

def ba_slider(before, after, label):
    return f'''<div class="ba" style="--x:50%">
          <img src="assets/jobs/{after}.webp" alt="{e(label)}, after" loading="lazy">
          <img src="assets/jobs/{before}.webp" class="bf" alt="{e(label)}, before" loading="lazy">
          <div class="hd2"></div><span class="lb b">Before</span><span class="lb a">After</span>
          <input type="range" min="0" max="100" value="50" aria-label="{e(label)} before and after slider">
        </div>'''

def page_hero(h1, intro, crumbs, img, alt):
    cr = ' <span aria-hidden="true">/</span> '.join(
        (f'<a href="{link(s)}">{e(n)}</a>' if i < len(crumbs) - 1 else f'<span>{e(n)}</span>') for i, (n, s) in enumerate(crumbs))
    return f'''<section class="phero">
  <div class="wrap">
    <div class="pl">
      <nav class="crumbs" aria-label="Breadcrumb">{cr}</nav>
      <h1>{h1}</h1>
      <p class="sub">{intro}</p>
      <div class="proof"><a class="gbadge" href="{GMAPS}" target="_blank" rel="noopener"><b>5.0</b>{stars()}<span>50 Google reviews</span></a><span>{HOURS}</span></div>
      <div class="acts"><a class="btn" href="#quote">Get my free quote</a><a class="btn o" href="tel:{TEL}">{PHONE}</a></div>
    </div>
    <figure class="pimg"><img src="assets/jobs/{img}.webp" alt="{e(alt)}" fetchpriority="high"></figure>
  </div>
</section>'''

def write(slug, content):
    name = 'index.html' if slug == '' else slug + '.html'
    with open(os.path.join(OUT, name), 'w') as f:
        f.write(content)

# ---------- service pages ----------
def service_page(svc):
    cat, name, slug, line, para, takes, img = svc
    lname = name.lower()
    title = f'{name} in Central CT | Central CT Junk Removal'
    desc = f'{name} in Middletown and central Connecticut. {line} Locally owned, 5.0 on Google, open 7 days. Free quotes: {PHONE}.'
    related = [s for s in SERVICES if s[0] == cat and s[2] != slug][:6]
    near = ['Middletown','Cromwell','Meriden','Wallingford','Glastonbury','Durham','Portland','Middlefield','Berlin','Rocky Hill','Haddam','East Hampton']
    faqs = [
      (f'How much does {lname} cost?', f'Every {lname} job is priced individually, based on what\'s going, how much there is, where it sits and how it has to be disposed of. Send a few photos and we\'ll give you a firm price before any work starts.'),
      (f'How fast can you do {lname}?', 'We\'re open 7 days, 8 AM to 7 PM. Most jobs are done the same week, and we fit in same-day pickups when the schedule allows.'),
      ('Do you do the lifting?', 'Yes. Our crew does all the lifting and loading from wherever the items are, then sweeps up before we leave.'),
    ]
    svc_ld = {'@context': 'https://schema.org', '@type': 'Service', 'name': name, 'serviceType': name,
              'provider': {'@id': SITE + '/#business'}, 'areaServed': {'@type': 'State', 'name': 'Connecticut'},
              'url': SITE + '/' + slug, 'description': para}
    body = page_hero(f'{e(name)} in Central CT', e(para),
                     [('Home', ''), ('Services', 'services-junk-removal-ct'), (name, slug)], img, f'Central CT Junk Removal job: {lname}')
    body += f'''<section class="pbody" id="quote">
  <div class="wrap">
    <div class="pmain">
      <h2>What we take</h2>
      <ul class="ticks">{''.join(f'<li>{e(t)}</li>' for t in takes)}</ul>
      <h2>How {e(lname)} works</h2>
      <ol class="mini-steps">
        <li><b>Send a few details.</b> Use the form, call or text {PHONE}. Photos get you the fastest price.</li>
        <li><b>Get your price.</b> Every job is quoted on its own, up front, before we lift anything.</li>
        <li><b>We load, haul and sweep.</b> We text when we're on the way, do all the lifting and leave the space clean.</li>
      </ol>
      <h2>Why choose us for {e(lname)}</h2>
      <p>We're a locally owned crew based in Middletown, not a franchise call center. The people who quote your job are the people who show up to do it, and customers keep pointing out the same things in their reviews: on-time arrival, clear communication and fair pricing with no hidden fees.</p>
      <h2>Related services</h2>
      <div class="chips-links">{''.join(f'<a href="{link(s[2])}">{e(s[1])}</a>' for s in related)}</div>
      <h2>{e(name)} near you</h2>
      <p>We serve about 70 towns across Middlesex, Hartford and New Haven counties and the shoreline.</p>
      <div class="chips-links">{''.join(f'<a href="{link(town_slug(t))}">{t}</a>' for t in near)}<a href="{link('junk-removal-service-locations-ct')}">All towns</a></div>
    </div>
    <aside class="pside">{side_form(name)}</aside>
  </div>
</section>'''
    body += reviews_band() + faq_block(faqs, f'{e(name)} questions')
    return head(title, desc, slug, [crumbs_ld([('Home', ''), ('Services', 'services-junk-removal-ct'), (name, slug)]), svc_ld, faq_ld(faqs)], f'assets/jobs/{img}.webp') + header() + '<main>' + body + '</main>' + footer()

# ---------- town pages ----------
def town_page(t):
    slug = town_slug(t)
    county = TOWN_COUNTY[t]
    neighbors = [x for x in TOWNS if TOWN_COUNTY[x] == county and x != t]
    # pick the 8 neighbors closest in the alphabetical ring so every town links to a different set
    i = TOWNS.index(t)
    ring = sorted(neighbors, key=lambda x: min(abs(TOWNS.index(x) - i), len(TOWNS) - abs(TOWNS.index(x) - i)))[:8]
    img = TOWN_PHOTO.get(t, ['trailer-loaded','crew-loading','furniture-load','estate-dumpster','yard-load','bristol-load'][i % 6])
    home = t == 'Middletown'
    intro = (f'Our home base. We\'re a locally owned junk removal crew from Middletown, CT, hauling furniture, appliances and clean-outs all over town, 7 days a week.' if home else
             f'Locally owned junk removal for {t}, CT and the rest of {county} County. Furniture, appliances, clean-outs and light demolition. We do all the lifting.')
    title = f'Junk Removal {t} CT | Central CT Junk Removal'
    desc = f'Junk removal in {t}, CT: furniture, appliances, garage and estate clean-outs, light demolition. Locally owned, 5.0 on Google, open 7 days. Free quotes: {PHONE}.'
    popular = ['furniture-removal-ct','appliance-removal-ct','garage-clean-outs-ct','basement-clean-outs-ct','estate-clean-outs-ct','hot-tub-removal-ct','shed-demolition-ct','mattress-removal','yard-waste' ]
    pop = [s for s in SERVICES if s[2] in popular]
    faqs = [
      (f'Do you pick up junk in {t}?', f'Yes. {t} is part of our regular service area in {county} County. Call or text {PHONE} or send a quote request with a few photos.'),
      (f'How much is junk removal in {t}?', 'Every job is priced individually, based on what\'s going, how much there is, where it sits and how it has to be disposed of. You get a firm price before we start.'),
      (f'Can you come today in {t}?', 'We\'re open 7 days, 8 AM to 7 PM and fit in same-day pickups when the schedule allows. Call or text to check today\'s openings.'),
    ]
    job_note = ''
    if t == 'Marlborough':
        job_note = f'<h2>A recent {t} job</h2><p>Drag the handle to see a yard full of debris bags cleared in one visit.</p>' + ba_slider('yard-before', 'yard-after', f'Yard debris removal in {t}')
    elif t == 'Middlefield':
        job_note = f'<h2>A recent {t} job</h2><div class="pair"><figure><img src="assets/jobs/carport-before.webp" alt="Carport full of bikes, furniture and junk in {t}, before" loading="lazy"><figcaption>Before</figcaption></figure><figure><img src="assets/jobs/carport-after.webp" alt="The same carport in {t}, cleared, after" loading="lazy"><figcaption>After</figcaption></figure></div>'
    body = page_hero(f'Junk Removal in {t}, CT', e(intro), [('Home', ''), ('Service area', 'junk-removal-service-locations-ct'), (t, slug)], img, f'Central CT Junk Removal crew and trailer, serving {t}, CT')
    body += f'''<section class="pbody" id="quote">
  <div class="wrap">
    <div class="pmain">
      <h2>What we haul in {t}</h2>
      <p>From a single couch to a whole-house clean-out, we handle it start to finish: lifting, loading, hauling and a clean sweep. Usable items get donated when local charities will take them and metals get recycled.</p>
      <div class="chips-links">{''.join(f'<a href="{link(s[2])}">{e(s[1])}</a>' for s in pop)}<a href="{link('services-junk-removal-ct')}">All services</a></div>
      {job_note}
      <h2>Why {t} customers call us</h2>
      <ul class="ticks"><li>Locally owned, based in Middletown, not a franchise</li><li>Every job priced up front, before any work starts</li><li>We text when we're on the way</li><li>Open 7 days, 8 AM to 7 PM</li></ul>
      <h2>Also serving near {t}</h2>
      <div class="chips-links">{''.join(f'<a href="{link(town_slug(x))}">{x}</a>' for x in ring)}<a href="{link('junk-removal-service-locations-ct')}">All towns</a></div>
    </div>
    <aside class="pside">{side_form('Town: ' + t, t)}</aside>
  </div>
</section>'''
    body += reviews_band() + faq_block(faqs, f'Junk removal in {t}: questions')
    return head(title, desc, slug, [crumbs_ld([('Home', ''), ('Service area', 'junk-removal-service-locations-ct'), (t, slug)]), faq_ld(faqs)], f'assets/jobs/{img}.webp') + header() + '<main>' + body + '</main>' + footer()

# ---------- hubs ----------
def services_hub():
    slug = 'services-junk-removal-ct'
    groups = ''
    for cat in [C, I, D, Y]:
        items = ''.join(f'<li><a href="{link(s[2])}"><b>{e(s[1])}</b><span>{e(s[3])}</span></a></li>' for s in SERVICES if s[0] == cat)
        groups += f'<div class="hubgroup"><h2>{cat}</h2><ul class="hublist">{items}</ul></div>'
    body = page_hero('Junk removal services', 'One couch or a whole house. Clean-outs, single-item pickups, light demolition and yard cleanup across central Connecticut.', [('Home', ''), ('Services', slug)], 'trailer-loaded', 'Loaded Central CT Junk Removal trailer')
    body += f'<section class="pbody" id="quote"><div class="wrap"><div class="pmain">{groups}</div><aside class="pside">{side_form("Services hub")}</aside></div></section>' + reviews_band()
    return head('Junk Removal Services in CT | Central CT Junk Removal', 'Every junk removal service we offer in central Connecticut: clean-outs, furniture and appliance removal, light demolition and yard cleanup. Free quotes: ' + PHONE + '.', slug, [crumbs_ld([('Home', ''), ('Services', slug)])], 'assets/jobs/trailer-loaded.webp') + header() + '<main>' + body + '</main>' + footer()

def towns_hub():
    slug = 'junk-removal-service-locations-ct'
    cols = ''
    for c in ['Middlesex', 'Hartford', 'New Haven', 'Tolland']:
        ts = [t for t in TOWNS if TOWN_COUNTY[t] == c]
        cols += f'<div class="hubgroup"><h2>{c} County</h2><div class="chips-links">' + ''.join(f'<a href="{link(town_slug(t))}"{" class=home" if t == "Middletown" else ""}>{t}</a>' for t in ts) + '</div></div>'
    body = page_hero('Where we work', 'Based in Middletown and serving about 70 towns across Middlesex, Hartford and New Haven counties and the shoreline.', [('Home', ''), ('Service area', slug)], 'bristol-load', 'Central CT Junk Removal trailer on a job in Bristol, CT')
    body += f'''<section class="pbody" id="quote"><div class="wrap"><div class="pmain">
      <label class="f" for="tq">Check your town</label><input class="t" id="tq" list="townlist" placeholder="e.g. Cromwell"><p class="tres" id="tres" aria-live="polite"></p>
      <div id="tlist">{cols}</div></div><aside class="pside">{side_form("Service area hub")}</aside></div></section>''' + reviews_band()
    # tlist anchors need data-t for the checker
    body = body.replace('<div id="tlist">', '<div id="tlist" class="tl2">')
    for t in TOWNS:
        body = body.replace(f'href="{link(town_slug(t))}"', f'href="{link(town_slug(t))}" data-t="{t.lower()}"', 1)
    return head('Junk Removal Service Area | Central CT Junk Removal', 'Junk removal in Middletown and about 70 central Connecticut towns in Middlesex, Hartford and New Haven counties. Find your town. Free quotes: ' + PHONE + '.', slug, [crumbs_ld([('Home', ''), ('Service area', slug)])], 'assets/jobs/bristol-load.webp') + header() + '<main>' + body + '</main>' + footer()

def quote_page():
    slug = 'request-quote'
    body = f'''<section class="qsec qpage" id="quote"><div class="wrap">
    <div><nav class="crumbs" aria-label="Breadcrumb"><a href="{link('')}">Home</a> <span aria-hidden="true">/</span> <span>Request a quote</span></nav>
      <h1>Your free quote in about a minute.</h1>
      <p class="lede">Every job is priced on its own: what's going, how much there is, where it sits and how it gets disposed of. Photos let us give you a firm number fast.</p>
      <div class="proof light"><a class="gbadge" href="{GMAPS}" target="_blank" rel="noopener"><b>5.0</b>{stars()}<span>50 Google reviews</span></a></div>
      <ul><li><i>1</i><div><b>Tell us what's going</b>Pick what applies and add a few photos.</div></li><li><i>2</i><div><b>Get your price</b>We text or call back with a quote. No obligation.</div></li><li><i>3</i><div><b>Pick a time</b>We text when we're on the way and handle all the lifting.</div></li></ul>
      <p style="margin-top:24px">Prefer to talk? Call or text <a href="tel:{TEL}"><b>{PHONE}</b></a> or email <a href="mailto:{EMAIL}">{EMAIL}</a>. {HOURS}.</p>
    </div>
    {big_form('Request a quote page')}
  </div></section>''' + reviews_band()
    return head('Request a Free Junk Removal Quote | Central CT Junk Removal', 'Get a free junk removal quote in about a minute. Tell us what\'s going, add photos, and we\'ll text or call back with your price. ' + PHONE + '.', slug, [crumbs_ld([('Home', ''), ('Request a quote', slug)])]) + header() + '<main>' + body + '</main>' + footer()

REELS = ['DgVjM6zuxOY', 'Ddjf2sLuVJN']
def reels_html():
    if PREVIEW:  # the preview viewer blocks Instagram frames, so show link cards there
        return ''.join(f'<a class="reelcard" href="https://www.instagram.com/reel/{r}/" target="_blank" rel="noopener"><img src="assets/jobs/{img}.webp" alt="" loading="lazy"><span>Watch on Instagram</span></a>' for r, img in zip(REELS, ['yard-before', 'crew-loading']))
    return ''.join(f'<iframe src="https://www.instagram.com/reel/{r}/embed/" title="Central CT Junk Removal job video on Instagram" loading="lazy" allowtransparency="true" scrolling="no"></iframe>' for r in REELS)

def home():
    gallery = [('crew-loading','Our crew loading a trailer at a Middlefield clean-out'),('furniture-load','Furniture and appliances loaded up in Middletown'),('estate-dumpster','An estate clean-out, dumpster filled and hauled'),('trailer-loaded','A full trailer of furniture from a Marlborough clean-out'),('bristol-load','Trailer loaded and strapped on a Bristol job'),('basement-before','A basement full of junk before we cleared it')]
    gal = ''.join(f'<figure><img src="assets/jobs/{f}.webp" alt="{e(a)}" loading="lazy"><figcaption>{e(a)}</figcaption></figure>' for f, a in gallery)
    svc_cards = ''
    for cat, hero in [(C,'estate-dumpster'),(I,'furniture-load'),(D,'crew-loading'),(Y,'yard-load')]:
        lis = ''.join(f'<li><a href="{link(s[2])}">{e(s[1])}<span aria-hidden="true">›</span></a></li>' for s in SERVICES if s[0] == cat)
        svc_cards += f'<div><h3>{cat}</h3><ul>{lis}</ul></div>'
    tl = '<br>'.join(f'<a href="{link(town_slug(t))}" data-t="{t.lower()}"{" class=home" if t == "Middletown" else ""}>{t}</a>' for t in TOWNS)
    body = f'''<section class="hero">
  <div class="l">
    <h1>Junk removal in Middletown <em>&amp; central CT</em></h1>
    <p class="sub">Locally owned junk removal and light demolition. Point at it and our crew does the rest: lifting, loading, hauling and a clean sweep before we leave.</p>
    <div class="proof">
      <a class="gbadge" href="{GMAPS}" target="_blank" rel="noopener"><b>5.0</b>{stars()}<span>50 Google reviews</span></a>
      <span>{HOURS}</span>
    </div>
    <div class="acts"><a class="btn" href="#quote">Get my free quote</a><a class="btn o" href="tel:{TEL}">{PHONE}</a></div>
  </div>
  <div class="r">
    <img src="assets/jobs/crew-team.webp" alt="Two Central CT Junk Removal crew members giving a thumbs up next to a fully loaded company trailer" fetchpriority="high">
    <p class="tagline"><b>The people who quote your job are the people who show up.</b>Locally owned, not a franchise call center.</p>
  </div>
</section>
<section class="qsec" id="quote">
  <div class="wrap">
    <div>
      <h2>Your free quote in about a minute.</h2>
      <p class="lede">Every job is priced on its own: what's going, how much there is, where it sits and how it gets disposed of. Photos let us give you a firm number fast.</p>
      <ul>
        <li><i>1</i><div><b>Tell us what's going</b>Pick what applies and add a few photos.</div></li>
        <li><i>2</i><div><b>Get your price</b>We text or call back with a quote. No obligation.</div></li>
        <li><i>3</i><div><b>Pick a time</b>We text when we're on the way and handle all the lifting.</div></li>
      </ul>
    </div>
    {big_form('Homepage')}
  </div>
</section>
<section class="jobs" id="jobs">
  <div class="wrap">
    <div class="head"><h2>Before. After.</h2><p>Real jobs from our crew. Drag the handle across the photo.</p></div>
    <div class="jgrid">
      <div>{ba_slider('yard-before', 'yard-after', 'Yard debris removal in Marlborough')}<p class="cap">Marlborough: a yard full of debris bags, cleared in one visit.</p></div>
      <div class="side">
        <div class="pair"><figure><img src="assets/jobs/carport-before.webp" alt="Carport packed with bikes, furniture and junk in Middlefield, before" loading="lazy"><figcaption>Before</figcaption></figure><figure><img src="assets/jobs/carport-after.webp" alt="The same Middlefield carport cleared out, after" loading="lazy"><figcaption>After</figcaption></figure></div>
        <p class="cap">Middlefield: a packed carport, emptied and hauled away.</p>
        <div class="note"><h3>Got a mess like this?</h3><p>Snap a photo and send it with your quote request, or text it to {PHONE}. We'll price the job from the picture.</p><a class="btn w" href="#quote">Send photos for a quote</a></div>
      </div>
    </div>
    <div class="gallery">{gal}</div>
  </div>
</section>
{reviews_band()}
<section class="reels" id="videos">
  <div class="wrap">
    <div class="head"><h2>Watch us work</h2><p>Real jobs from our Instagram. <a href="https://www.instagram.com/centralctjunkremoval/" target="_blank" rel="noopener">Follow @centralctjunkremoval</a></p></div>
    <div class="rgrid2">{reels_html()}
    </div>
  </div>
</section>
<section class="why">
  <div class="wrap">
    <div><h2>Why central CT calls us</h2><p class="lede">We're a local crew from Middletown, not a franchise. The people who quote your job are the people who show up to do it.</p><figure class="whyimg"><img src="assets/crew-trailer.webp" alt="A Central CT Junk Removal crew member strapping a load onto the company trailer" loading="lazy"></figure></div>
    <div class="wlist">
      <div><h3>Fair, upfront price</h3><p>You hear the number before we lift anything. The price we quote is the price you pay.</p><q>The price was fair and they didn't try to add any extra charges.</q></div>
      <div><h3>We text on the way</h3><p>You get a heads-up before we arrive, so you're not stuck waiting all day.</p><q>Texted us when they were on way and called when they arrived.</q></div>
      <div><h3>We do the heavy lifting</h3><p>Attics, basements, backyards, second floors. You point, we carry.</p><q>Got everything out quickly without any hassle.</q></div>
      <div><h3>Open 7 days</h3><p>8 AM to 7 PM, weekends included. Quick pickups when the schedule allows.</p><q>Called at noon had items picked up at 4.</q></div>
    </div>
  </div>
</section>
<section class="svc" id="services">
  <div class="wrap">
    <div class="head"><h2>What we haul</h2><p>One couch or a whole house. Homes, landlords, realtors, contractors and businesses. <a href="{link('services-junk-removal-ct')}">See all services</a></p></div>
    <div class="sgrid">{svc_cards}</div>
  </div>
</section>
<section class="area" id="area">
  <div class="wrap">
    <div>
      <h2>Based in Middletown</h2>
      <p>We cover Middlesex, Hartford and New Haven counties and the shoreline. Type your town to check.</p>
      <label class="f" for="tq">Your town</label>
      <input class="t" id="tq" list="townlist" placeholder="e.g. Cromwell">
      <p class="tres" id="tres" aria-live="polite"></p>
    </div>
    <div class="tlist" id="tlist">{tl}</div>
  </div>
</section>
{faq_block(FAQ)}'''
    return head('Junk Removal Middletown CT | Central CT Junk Removal',
                'Locally owned junk removal in Middletown and central Connecticut. 5.0 on Google. Furniture, appliances, clean-outs and light demolition. Open 7 days, 8 AM to 7 PM. Free quotes: ' + PHONE + '.',
                '', [faq_ld(FAQ)], 'assets/jobs/crew-team.webp',
                search='Homepage for a locally owned junk removal crew in Middletown, Connecticut. Visitors see the crew beside a loaded trailer, read real five-star reviews, drag a before and after slider, request a free quote with photos and find their town. Navy, black and white with tall condensed signage lettering.') + header() + '<main id="top">' + body + '</main>' + footer()

def simple_page(slug, title, h1, text, noindex=True):
    return head(title, text, slug).replace('<link rel="canonical"', '<meta name="robots" content="noindex">\n<link rel="canonical"' if noindex and not STAGING else '<link rel="canonical"') + header() + f'''<main><section class="phero solo"><div class="wrap"><div class="pl"><h1>{h1}</h1><p class="sub">{text}</p><div class="acts"><a class="btn" href="{link('')}">Back to the homepage</a><a class="btn o" href="tel:{TEL}">{PHONE}</a></div></div></div></section></main>''' + footer()

# ---------- write ----------
os.makedirs(OUT, exist_ok=True)
write('', home())
write('services-junk-removal-ct', services_hub())
write('junk-removal-service-locations-ct', towns_hub())
write('request-quote', quote_page())
for s in SERVICES:
    write(s[2], service_page(s))
for t in TOWNS:
    write(town_slug(t), town_page(t))
write('thank-you', simple_page('thank-you', 'Thanks | Central CT Junk Removal', 'Got it. Thanks!', f'Your quote request is in. We\'ll reach out shortly with your price. Need it sooner? Call or text {PHONE}.'))
write('404', simple_page('404', 'Page not found | Central CT Junk Removal', 'That page moved.', f'The page you\'re looking for isn\'t here, but we can still haul your junk. Head back to the homepage or call {PHONE}.'))
urls = [''] + ['services-junk-removal-ct', 'junk-removal-service-locations-ct', 'request-quote'] + [s[2] for s in SERVICES] + [town_slug(t) for t in TOWNS]
with open(os.path.join(OUT, 'sitemap.xml'), 'w') as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
            ''.join(f'  <url><loc>{SITE}/{u}</loc><lastmod>{TODAY}</lastmod></url>\n' for u in urls) + '</urlset>\n')
with open(os.path.join(OUT, 'robots.txt'), 'w') as f:
    f.write(f'User-agent: *\nAllow: /\nDisallow: /thank-you\n\nSitemap: {SITE}/sitemap.xml\n')
if not PREVIEW:
    with open(os.path.join(OUT, 'CNAME'), 'w') as f:
        f.write((STAGING or 'centralctjunkremoval.com') + '\n')
print(len(urls), 'indexable pages')

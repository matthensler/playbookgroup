"""The 29 specialist agencies and the events company.
LIVE decides where a link goes: a domain listed there links straight to its site, the others go to the card on /our-network/.
When a new agency site launches, add its domain to LIVE and run build.py."""
LIVE = {'travelandtourism.marketing','franchisemarketing.net','theaiconsulting.agency','thesalesconsulting.agency','thebusinessconsulting.company','thefractionalcmo.company','thepublicrelations.agency','thebrandingagency.net','themarketresearch.company','therecruitment.company','theassociationmanagement.agency','legalmarketingfirm.net','petcaremarketing.net','therestaurantmarketing.agency','thehotelmarketing.agency','financialservicesmarketing.net','seniorlivingmarketing.net','foodandbeveragemarketing.net','theb2bmarketing.agency','thehomeservicesmarketing.agency','thedentalmarketing.agency','themedspamarketing.agency','themedicalmarketing.agency','thewebsitedesign.company','seoagency.company','theadvertisingagency.net','theleadgenerationagency.com','thesocialmediamarketing.agency','aimarketingagency.net'}

INDUSTRY = [
 ('Restaurant Marketing', 'therestaurantmarketing.agency', 'Search, online ordering, reviews and ads for restaurants, bars and small groups.'),
 ('Hotel Marketing', 'thehotelmarketing.agency', 'Direct bookings, metasearch, websites and guest email for independent hotels and small groups.'),
 ('Petcare Marketing', 'petcaremarketing.net', 'Local search, booking and rebooking for groomers, vets, trainers, daycares and pet shops.'),
 ('Financial Services Marketing', 'financialservicesmarketing.net', 'Marketing for advisors, lenders, insurers and accountants, planned with compliance review.'),
 ('Senior Living Marketing', 'seniorlivingmarketing.net', 'Tours, family follow-up and occupancy marketing for senior living communities.'),
 ('F&amp;B Marketing', 'foodandbeveragemarketing.net', 'B2B marketing for ingredient suppliers, food manufacturers and packaged brands.'),
 ('B2B Marketing', 'theb2bmarketing.agency', 'Account-based marketing, LinkedIn, search and sales enablement for long sales cycles.'),
 ('Home Services Marketing', 'thehomeservicesmarketing.agency', 'Search, ads, call handling and follow-up for contractors and the trades.'),
 ('Dental Marketing', 'thedentalmarketing.agency', 'New patients, recall and reviews for dental practices and specialists.'),
 ('Med Spa Marketing', 'themedspamarketing.agency', 'Local search, compliant ads and consultation follow-up for med spas.'),
 ('Medical Marketing', 'themedicalmarketing.agency', 'Accessible websites, healthcare search and referral marketing for practices and clinics.'),
 ('Legal Marketing', 'legalmarketingfirm.net', 'Law firm marketing execution: search, paid media, content and intake-focused campaigns for law firms.'),
 ('Travel &amp; Tourism Marketing', 'travelandtourism.marketing', 'Destination marketing, tourism PR, visitor research and direct bookings for tourism boards, tours and attractions.'),
 ('Franchise Marketing', 'franchisemarketing.net', 'Franchise development leads, grand openings and local marketing for franchise brands.'),
]
SERVICE = [
 ('Website Design Company', 'thewebsitedesign.company', 'Website design, development, redesign, ecommerce and care.'),
 ('SEO Agency', 'seoagency.company', 'Technical, local and content SEO, plus visibility in AI answers.'),
 ('Advertising Agency', 'theadvertisingagency.net', 'Media planning and buying across search, social, streaming TV, outdoor, audio and print.'),
 ('Lead Generation Agency', 'theleadgenerationagency.com', 'Qualified B2B and B2C leads, from first click to CRM.'),
 ('Social Media Marketing Agency', 'thesocialmediamarketing.agency', 'Strategy, content, short video, creators and community.'),
 ('AI Marketing Agency', 'aimarketingagency.net', 'Useful, supervised AI: automation, assistants, governance and training.'),
 ('Public Relations Agency', 'thepublicrelations.agency', 'Media relations, launches, executive visibility and crisis communications.'),
 ('Branding Agency', 'thebrandingagency.net', 'Brand strategy, naming, logos, identity systems and brand guidelines.'),
]
ADVISORY = [
 ('Business Consulting Company', 'thebusinessconsulting.company', 'Growth plans, operations and decision support for owners and leadership teams.'),
 ('Sales Consulting Agency', 'thesalesconsulting.agency', 'Sales process, pipeline, CRM and coaching for teams that need to close more.'),
 ('AI Consulting Agency', 'theaiconsulting.agency', 'AI readiness, use cases, governance and training across the whole business.'),
 ('Fractional CMO Company', 'thefractionalcmo.company', 'Part-time senior marketing leadership that runs the plan, the team and the budget.'),
 ('Market Research Company', 'themarketresearch.company', 'Surveys, interviews, focus groups and competitor research that settle big decisions.'),
 ('Recruitment Company', 'therecruitment.company', 'Permanent placement and executive search for employers, plus help for job seekers.'),
 ('Association Management Agency', 'theassociationmanagement.agency', 'Membership, events, communications and day-to-day management for associations.'),
]
ALL = INDUSTRY + SERVICE + ADVISORY
EVENTS = [('Experiential and brand activations', 'https://hoptoit.events/brand-activations/', 'Sampling, pop-ups and launches people can touch, taste and share.'),
 ('Team building', 'https://hoptoit.events/corporate-team-building/', 'Chef Battle, Bartender Battle and other ways to get a team out of a meeting.'),
 ('Corporate events', 'https://hoptoit.events/corporate-event-planning/', 'Client receptions, company celebrations and employee appreciation.'),
 ('Festivals and community events', 'https://hoptoit.events/festival-event-planning/', 'Public events planned, staffed and produced from start to finish.')]

def slug(domain): return domain.replace('www.', '').split('.')[0]
def href(domain): return f'https://{domain}/' if domain in LIVE else '/our-network/#' + slug(domain)

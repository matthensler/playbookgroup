# Case studies — copy taken verbatim from the approved Concept B case-studies design.
FILTERS = ['Show me everything', 'We’re busy, but it’s scattered.', 'One channel just isn’t working.', 'We have a plan. We need hands.']
CASES = [
 dict(id='global-food-brand', k=[1], client='Global Food Brand', product='Marketing Playbook + Team Handoff', a='Great instincts.', b='No Playbook.',
  body='A global food brand with strong product-market fit but no coherent marketing strategy. We ran a 3-day discovery intensive and built a full 3-year strategic plan plus dedicated PR and Social Playbooks. The internal team took it and ran.',
  bullets=['Full 3-year integrated marketing strategy','4 strategic priority initiatives identified','Dedicated PR Playbook with media strategy','Social Playbook with content pillars &amp; cadence','Full team handoff with onboarding session'],
  stats=[('3-Day','Discovery Intensive'),('3yr','Strategic Plan'),('2','Project Playbooks'),('4','Strategic Initiatives')]),
 dict(id='regional-law-firm', k=[1,3], client='Regional Law Firm', product='Marketing Playbook + Execution Retainer', a='Ready to grow.', b='No roadmap.',
  body='A regional law firm with strong reputation and real growth ambitions — but no marketing strategy. We built the full strategic plan and took over all execution: PR, SEO, paid search, social, and reputation management.',
  bullets=['Full Marketing Playbook + execution retainer','SEO, paid search, and content strategy','PR program &amp; media outreach','Social content &amp; community management','Review generation &amp; reputation program'],
  stats=[('+50%','Client intake'),('+220%','Search visibility'),('+90%','Web traffic'),('+62%','Paid search ROI'),('+133%','Social engagement'),('+20%','Google reviews')]),
 dict(id='global-b2b-tech-brand', k=[2], client='Global B2B Tech Brand', product='Social Playbook', a='No social strategy.', b='Billion-dollar brand.',
  body='A billion-dollar B2B tech company with no coherent social strategy. We built a dedicated Social Playbook and launched an employee advocacy program that transformed both organic and advocacy results.',
  bullets=['Social Playbook: voice, pillars, cadence, platform strategy','Organic &amp; paid social execution','Employee advocacy program design &amp; launch','5.2M impressions, $40K earned media value','18K+ engagements from employee network'],
  stats=[('+152%','Social engagement'),('+236%','Web leads from social'),('+9%','YOY Revenue Increase'),('12x','Employee advocacy ROI')]),
 dict(id='national-media-entertainment-brand', k=[2,3], client='National Media &amp; Entertainment Brand', product='Social Playbook + Execution', a='8 million followers.', b='No strategy to match.',
  body='A national media brand with a massive built audience but inconsistent strategy. We built a Social Playbook and ran full execution — content production, community management, and paid amplification across all platforms.',
  bullets=['Social Playbook for a multi-platform audience','Full content production &amp; publishing','Community management at scale','Paid amplification strategy &amp; management','Monthly performance reporting &amp; optimization'],
  stats=[('1.3B','Impressions (+24% YOY)'),('42M','Engagements (+17% YOY)'),('2.1M','Web visits (+4% YOY)'),('8M','Social audience')]),
 dict(id='national-food-brand-consumer', k=[2,3], client='National Food Brand (Consumer)', product='Influencer Playbook + Execution', a='Influencer strategy', b='built to convert.',
  body='A national consumer food brand ready to invest in influencer marketing — but without a strategy for who, why, or how. We built a dedicated Influencer Playbook and ran the full program.',
  bullets=['Influencer tier strategy (nano through macro)','Vetting criteria &amp; scoring model','Content brief templates &amp; brand guidelines','Outreach, negotiation &amp; contracting framework','Performance benchmarks &amp; attribution tracking'],
  stats=[('81K','Influencer engagements'),('14.5M','Influencer impressions'),('360K','Recipe page views'),('+38%','Driven by influencer program')]),
]
CASE_BY_ID = {c['id']: c for c in CASES}

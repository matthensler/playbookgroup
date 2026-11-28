# Flagship tool pages: interface markup + crawlable methodology, assumptions, worked example and FAQs.

def money_field(id_, label, ph, hint=''):
    return f'<div class="field"><label for="{id_}">{label}</label><div class="input-pre"><span>$</span><input id="{id_}" type="text" inputmode="decimal" placeholder="{ph}" autocomplete="off"></div>{f"<span class=hint>{hint}</span>" if hint else ""}</div>'

def pct_field(id_, label, ph, hint=''):
    return f'<div class="field"><label for="{id_}">{label}</label><input id="{id_}" type="text" inputmode="decimal" placeholder="{ph}" autocomplete="off">{f"<span class=hint>{hint}</span>" if hint else ""}</div>'

BUDGET_FORM = (money_field('bc-revenue','Annual revenue','5,000,000','Your most recent full-year revenue.') +
 '<div class="field"><fieldset><legend>Growth ambition</legend><div class="chips">' +
 ''.join(f'<label><input type="radio" name="ambition" value="{v}"> {l} ({v}%)</label>' for l,v in [('Maintain',5),('Moderate growth',10),('Accelerated growth',15),('Aggressive expansion',25)]) +
 '</div></fieldset></div>')

FCMO_FORM = ('<p class="muted" style="font-size:14px;margin-bottom:18px"><strong>Full-time CMO</strong></p>' +
 money_field('fc-salary','Base salary','250,000') + pct_field('fc-bonus','Bonus (% of salary)','20') +
 pct_field('fc-burden','Benefits &amp; payroll burden (% of salary)','25') + pct_field('fc-recruit','Recruiting fee, one-time (% of salary)','25') +
 money_field('fc-overhead','Annual overhead (equipment, software, travel)','15,000') +
 '<p class="muted" style="font-size:14px;margin:26px 0 18px"><strong>Fractional CMO</strong></p>' +
 money_field('fc-retainer','Monthly retainer','12,000','Use the quote you have, or a figure you want to test.') +
 pct_field('fc-months','Months engaged per year','12') + money_field('fc-setup','One-time setup or onboarding','0') +
 money_field('fc-support','Incremental monthly support (tools, extra specialists)','0'))

GROWTH_FORM = (money_field('gc-current','Current annual revenue','5,000,000') + money_field('gc-target','Target revenue','6,500,000') +
 pct_field('gc-months','Time period (months)','12') + money_field('gc-deal','Average deal value','50,000') +
 pct_field('gc-win','Win rate: opportunities to deals (%)','25') + pct_field('gc-l2o','Lead-to-opportunity rate (%)','10'))

SCALE = ['Absent','Ad hoc','Defined','Managed','Optimized']
QUESTIONS = [
 ('strategy','Strategy',['We have written business and marketing goals with numeric targets.','We have a documented marketing plan that the team actually works from.','One person clearly owns marketing strategy and results.']),
 ('brand','Brand',['We can describe our target audience and buyers precisely.','Our positioning is clearly different from our main competitors.','Our messaging is consistent across website, sales and channels.']),
 ('demand','Demand',['We know which channels produce our best customers.','Our funnel stages are defined, from first touch to closed deal.','Sales and marketing agree on what makes a qualified lead.']),
 ('operations','Operations',['Our CRM is accurate and used consistently.','Campaigns follow a repeatable workflow from brief to launch.','Routine marketing tasks and handoffs are automated.']),
 ('measurement','Measurement',['We track a small set of marketing KPIs tied to revenue.','We can attribute pipeline and revenue to marketing sources.','Leadership reviews marketing results on a regular schedule.']),
 ('team','Team',['Our team has the skills our plan requires.','Our team has the capacity to execute the plan.','Every initiative has a named owner who is accountable for results.']),
]
def score_form():
    h = ['<p class="muted" style="margin-bottom:6px">Rate each statement from 0 (absent) to 4 (optimized). <span data-progress aria-live="polite">0 of 18 answered</span></p>']
    n = 0
    for key, name, qs in QUESTIONS:
        h.append(f'<div class="qcat">{name}</div>')
        for i, q in enumerate(qs, 1):
            n += 1
            h.append(f'<fieldset class="q"><legend><p>{n}. {q}</p></legend><div class="scale">' +
                     ''.join(f'<label><input type="radio" name="{key}{i}" value="{v}">{v} · {SCALE[v]}</label>' for v in range(5)) + '</div></fieldset>')
    return ''.join(h)

def radios(name, opts):
    return '<div class="chips">' + ''.join(f'<label><input type="radio" name="{name}" value="{v}"> {l}</label>' for v,l in opts) + '</div>'
def checks(name, opts):
    return '<div class="chips">' + ''.join(f'<label><input type="checkbox" name="{name}" value="{v}"> {l}</label>' for v,l in opts) + '</div>'

BUILDER_FORM = (
 '<div class="qcat">1 · Goal</div><div class="field"><label for="pb-objective">Primary objective for the next 90 days</label><select id="pb-objective" name="objective"><option value="">Choose one…</option>'
 '<option value="grow">Grow revenue from our current market</option><option value="newmarket">Enter a new market or region</option><option value="launch">Launch a new product or service</option>'
 '<option value="quality">Improve lead quality</option><option value="awareness">Build brand awareness</option><option value="retention">Improve retention and expansion</option></select></div>'
 '<div class="qcat">2 · Business &amp; audience</div><div class="field"><fieldset><legend>Business model</legend>' + radios('model',[('b2b','B2B'),('b2c','B2C'),('both','Both')]) + '</fieldset></div>'
 '<div class="field"><fieldset><legend>How clear is your audience and positioning?</legend>' + radios('positioning',[('clear','Clear and documented'),('partial','Somewhat clear'),('unclear','Not clear')]) + '</fieldset></div>'
 '<div class="qcat">3 · Channels &amp; budget</div><div class="field"><fieldset><legend>Channels you use today</legend>' + checks('channels',[('search','Search / SEO'),('paid','Paid media'),('social','Social'),('email','Email'),('content','Content'),('events','Events'),('pr','PR'),('partners','Partners / referrals')]) + '</fieldset></div>'
 '<div class="field"><fieldset><legend>Monthly marketing budget (excluding salaries)</legend>' + radios('budget',[('under5','Under $5K'),('5to25','$5K–$25K'),('25to100','$25K–$100K'),('over100','$100K+')]) + '</fieldset></div>'
 '<div class="qcat">4 · Team &amp; constraints</div><div class="field"><fieldset><legend>Marketing team</legend>' + radios('team',[('none','No dedicated marketer'),('one','One marketer'),('small','2–5 people'),('large','6+ people')]) + '</fieldset></div>'
 '<div class="field"><fieldset><legend>Biggest constraints (optional)</legend>' + checks('constraints',[('budget','Limited budget'),('time','Limited team time'),('data','Poor data / tracking'),('positioning','Unclear positioning')]) + '</fieldset></div>'
 '<div class="field"><label for="pb-timeline">Anything time-sensitive? (optional)</label><input id="pb-timeline" name="timeline" type="text" placeholder="e.g. Trade show in March, funding round in Q3"></div>')

TOOLS = [
 dict(slug='marketing-budget-calculator', name='Marketing Investment Calculator', short='Marketing Budget Calculator', phase=1,
  title='Marketing Budget Calculator: How Much to Spend on Marketing | Playbook',
  meta='Free marketing budget calculator. Enter annual revenue and growth ambition to see an illustrative annual, quarterly and monthly marketing budget.',
  h1=('How much should you', 'spend on marketing?'),
  intro='Enter your revenue and how fast you want to grow. You will see an annual, quarterly and monthly marketing budget for your scenario — and how it compares with the others.',
  form=BUDGET_FORM, example_btn=True, cta_label='Calculate budget',
  method='''<h2>How the calculation works</h2><p>The calculator multiplies annual revenue by a percentage tied to your growth ambition, then divides by twelve for a monthly figure.</p>
<table><thead><tr><th>Scenario</th><th>% of revenue</th></tr></thead><tbody><tr><td>Maintain</td><td>5%</td></tr><tr><td>Moderate growth</td><td>10%</td></tr><tr><td>Accelerated growth</td><td>15%</td></tr><tr><td>Aggressive expansion</td><td>25%</td></tr></tbody></table>
<p><strong>Annual budget</strong> = revenue × scenario percentage. <strong>Monthly budget</strong> = annual budget ÷ 12.</p>
<h2>Assumptions</h2><ul><li>The percentages are illustrative planning assumptions, not industry benchmarks. Real budgets vary with margins, sales model, category and competition.</li><li>“Marketing budget” here means program spend plus marketing people and tools. Decide up front which costs you include so year-over-year comparisons are fair.</li><li>Budgets should follow priorities. Use this number as a starting point, then allocate it against the initiatives in your plan.</li></ul>
<h2>Worked example</h2><div class="callout"><p>A company with <strong>$5M</strong> in annual revenue targeting moderate growth: $5,000,000 × 10% = <strong>$500,000</strong> per year, or <strong>$41,667</strong> per month.</p></div>''',
  faqs=[('What percentage of revenue should go to marketing?','There is no single right answer. This tool uses 5% to 25% as illustrative planning scenarios; the right figure depends on your margins, growth goals and how much of your growth relies on marketing versus sales or referrals.'),
        ('Should the marketing budget include salaries?','It can, but be consistent. Many companies plan a total marketing budget that includes people, tools and programs, then split it. Others track program spend separately.'),
        ('How should I allocate the budget across channels?','Start with your strategy: fund the initiatives that move your goals, then assign channels to each. Our marketing strategy and planning services help with that allocation.')],
  services=['marketing-strategy','marketing-planning'], tools=['marketing-growth-calculator','marketing-playbook-builder'], insight='marketing-budget-by-revenue'),
 dict(slug='marketing-maturity-assessment', name='Marketing Playbook Score', short='Marketing Playbook Score', phase=1,
  title='Marketing Maturity Assessment: Get Your Marketing Playbook Score | Playbook',
  meta='Free marketing maturity assessment. Answer 18 questions to score your strategy, brand, demand, operations, measurement and team — with priorities for your two weakest areas.',
  h1=('What’s your', 'Marketing Playbook Score?'),
  intro='Eighteen quick questions across six areas of marketing. You will get an overall score, a score for each area, and recommended next steps for your two weakest areas. About five minutes.',
  form=score_form(), example_btn=False, cta_label='Get my score',
  method='''<h2>How the score works</h2><p>The assessment covers six categories with three questions each: <strong>strategy</strong> (goals, plan, ownership), <strong>brand</strong> (audience, positioning, consistency), <strong>demand</strong> (channels, funnel, lead quality), <strong>operations</strong> (CRM, workflow, automation), <strong>measurement</strong> (KPIs, attribution, reporting) and <strong>team</strong> (skills, capacity, accountability).</p>
<p>Each answer scores 0 (absent) to 4 (optimized). <strong>Category score</strong> = category points ÷ 12 × 100. <strong>Overall score</strong> = total points ÷ 72 × 100. Scores are rounded for display.</p>
<table><thead><tr><th>Overall score</th><th>Stage</th></tr></thead><tbody><tr><td>0–20</td><td>Reactive</td></tr><tr><td>21–40</td><td>Foundational</td></tr><tr><td>41–60</td><td>Developing</td></tr><tr><td>61–80</td><td>Growth-ready</td></tr><tr><td>81–100</td><td>Optimized</td></tr></tbody></table>
<p>Recommendations are shown for the two lowest-scoring categories, because improving the weakest areas usually unlocks the most value from the strong ones.</p>
<h2>Assumptions</h2><ul><li>This is a proposed proprietary rubric for self-assessment, not a validated benchmark against other companies.</li><li>Scores reflect your own judgment. Answer for how things actually work today, not how they are meant to work.</li></ul>
<h2>Worked example</h2><div class="callout"><p>A team scores 9 of 12 on strategy, 8 on brand, 6 on demand, 3 on operations, 4 on measurement and 7 on team: 37 of 72 points. Overall = 37 ÷ 72 × 100 = <strong>51 (Developing)</strong>. Operations (25) and measurement (33) are the two weakest areas, so those get the recommendations.</p></div>''',
  faqs=[('What is marketing maturity?','Marketing maturity describes how planned, consistent and measurable a company’s marketing is — from reactive, request-driven activity to an optimized function with a clear strategy, reliable operations and trusted measurement.'),
        ('Is my score compared with other companies?','No. The score measures your answers against our rubric. It is a structured way to find your weakest areas, not a ranking.'),
        ('What should I do with a low score?','Focus on the two areas flagged in your results. If you want an outside view, a marketing audit uses the same six categories with evidence rather than self-assessment.')],
  services=['marketing-audit','marketing-strategy'], tools=['marketing-playbook-builder','marketing-budget-calculator'], insight=None),
 dict(slug='fractional-cmo-calculator', name='Fractional CMO Cost Calculator', short='Fractional CMO Calculator', phase=1,
  title='Fractional CMO Cost Calculator: Fractional vs Full-Time CMO | Playbook',
  meta='Compare the first-year and recurring cost of a full-time CMO with a fractional CMO, using your own salary, bonus, burden, recruiting and retainer figures.',
  h1=('Fractional or full-time CMO?', 'Compare the real cost.'),
  intro='Enter the numbers for a full-time hire and a fractional engagement. You will see first-year and recurring costs side by side, the difference in dollars and percent, and what the comparison leaves out.',
  form=FCMO_FORM, example_btn=True, cta_label='Compare costs',
  method='''<h2>How the comparison works</h2><p><strong>Full-time recurring annual cost</strong> = base salary + bonus + benefits and payroll burden + annual overhead.<br><strong>Full-time first-year cost</strong> = recurring cost + one-time recruiting fee.</p>
<p><strong>Fractional recurring annual cost</strong> = monthly retainer × months engaged + incremental monthly support × months.<br><strong>Fractional first-year cost</strong> = recurring cost + one-time setup.</p>
<p>The difference is shown in dollars and as a percentage of the full-time cost, for both the first year and recurring years.</p>
<h2>Assumptions and limits</h2><ul><li>Example values are for illustration only. Replace them with your own salary data and actual quotes.</li><li>The calculation compares cost, not capacity. A full-time CMO is dedicated to your business; a fractional CMO works part of the week. Compare the scope you need, not just the price.</li><li>It excludes equity, severance, ramp-up time and the cost of a mis-hire, which can be significant for executive roles.</li></ul>
<h2>Worked example</h2><div class="callout"><p>Full-time: $250,000 salary + 20% bonus ($50,000) + 25% burden ($62,500) + $15,000 overhead = <strong>$377,500</strong> recurring; plus a 25% recruiting fee ($62,500) = <strong>$440,000</strong> in year one. Fractional at $12,000 a month for 12 months = <strong>$144,000</strong>. First-year difference: <strong>$296,000</strong> (67% lower).</p></div>''',
  faqs=[('What does a fractional CMO cost?','It depends on scope, time commitment and experience. Get quotes for the scope you need and enter them here to compare against a full-time hire.'),
        ('When does a full-time CMO make more sense?','When marketing needs a dedicated executive every day — typically a larger team, a complex multi-channel program, or a stage where marketing leadership is central to the company’s strategy.'),
        ('Can a fractional CMO become full-time?','Sometimes. More often, the fractional CMO builds the strategy and team, then helps hire and hand over to a full-time leader.')],
  services=['fractional-cmo','outsourced-marketing'], tools=['marketing-budget-calculator','marketing-maturity-assessment'], insight='what-is-a-fractional-cmo'),
 dict(slug='marketing-growth-calculator', name='Marketing Growth Calculator', short='Marketing Growth Calculator', phase=1,
  title='Marketing Growth Calculator: Leads Needed to Hit Revenue Goals | Playbook',
  meta='Work backward from a revenue goal to the deals, opportunities and leads you need, using your own deal value and conversion rates.',
  h1=('How many leads', 'does your goal really need?'),
  intro='Enter your revenue goal, average deal value and conversion rates. The calculator works backward to the deals, opportunities and leads required — in total and per month.',
  form=GROWTH_FORM, example_btn=True, cta_label='Calculate pipeline',
  method='''<h2>How the calculation works</h2><ol><li><strong>Incremental revenue</strong> = target revenue − current revenue (never less than zero).</li><li><strong>Deals required</strong> = incremental revenue ÷ average deal value, rounded up.</li><li><strong>Opportunities</strong> = deals ÷ win rate, rounded up.</li><li><strong>Leads</strong> = opportunities ÷ lead-to-opportunity rate, rounded up.</li></ol>
<p>Monthly figures divide each total by the time period and round up. Rates of zero are rejected, because they would make any target impossible.</p>
<h2>Assumptions</h2><ul><li>Your conversion rates stay constant at the volumes required.</li><li>Deals close within the time period. If your sales cycle is long, pipeline must be created earlier than revenue is recognized.</li><li>Pipeline is not revenue. The output shows what has to enter the funnel, not what you will book.</li></ul>
<h2>Worked example</h2><div class="callout"><p>Current revenue $5M, target $6.5M: <strong>$1.5M</strong> incremental. At a $50,000 average deal, that is <strong>30 deals</strong>. With a 25% win rate you need <strong>120 opportunities</strong>; with a 10% lead-to-opportunity rate, <strong>1,200 leads</strong> — 100 a month over 12 months.</p></div>''',
  faqs=[('What is a good lead-to-opportunity rate?','It varies by industry, lead source and how you define a lead. Use your own historical data; if you do not have it, start tracking it — it is one of the most useful numbers in marketing.'),
        ('How can we reduce the number of leads needed?','Raise win rates (sales enablement, better qualification), increase deal size (packaging, pricing, targeting larger accounts) or improve lead quality so more leads become opportunities.')],
  services=['growth-marketing','demand-generation'], tools=['marketing-budget-calculator','marketing-playbook-builder'], insight=None),
 dict(slug='marketing-playbook-builder', name='Build Your Marketing Playbook', short='Marketing Playbook Builder', phase=1,
  title='Marketing Playbook Builder: Free 90-Day Marketing Roadmap | Playbook',
  meta='Answer a few questions about your goals, audience, channels, budget and team to get a rules-based 90-day marketing roadmap with priorities, owners and KPIs.',
  h1=('Build your', '90-day marketing roadmap.'),
  intro='Tell us your objective, audience, channels, budget, team and constraints. You will get three priorities, a recommended owner, 30/60/90-day milestones and KPIs — generated by transparent rules you can read below.',
  form=BUILDER_FORM, example_btn=False, cta_label='Build my roadmap',
  method='''<h2>How the roadmap is built</h2><p>The builder uses simple, published decision rules — it does not use AI and is not a bespoke consulting recommendation.</p><ul>
<li><strong>Objective</strong> sets the starting three priorities and KPIs (for example, “Improve lead quality” starts with agreeing lead definitions with sales).</li>
<li>If <strong>positioning</strong> is not clear and documented, clarifying it becomes priority one.</li>
<li>If <strong>data or tracking</strong> is a constraint, fixing measurement replaces the third priority and a data-quality KPI is added.</li>
<li>If the <strong>team</strong> is small and more than three channels are active, the plan narrows to two channels.</li>
<li>If <strong>budget</strong> is under $5K a month or flagged as a constraint, owned and earned tactics come before paid scale.</li>
<li>The <strong>recommended owner</strong> follows team size, from an external or fractional lead to a head of marketing with channel owners.</li></ul>
<h2>Worked example</h2><div class="callout"><p>A B2B company wants better lead quality, has one marketer, partially clear positioning, five active channels and poor data. The roadmap puts positioning first, then lead definitions with sales, then fixing tracking; narrows execution to two channels; and assigns ownership to the marketer with senior strategic support.</p></div>''',
  faqs=[('Is this the same as a Marketing Playbook from Playbook?','No. A full Marketing Playbook is written from discovery and research with your team. This tool gives you a useful starting roadmap in a few minutes.'),
        ('Can I share the roadmap with my team?','Yes. Request the emailed version below the results, or copy it directly from the page.')],
  services=['marketing-planning','marketing-strategy'], tools=['marketing-maturity-assessment','marketing-growth-calculator'], insight=None),
]
TOOL_BY_SLUG = {t['slug']: t for t in TOOLS}

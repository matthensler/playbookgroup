/* Playbook interactive tools. Each tool root has data-tool="<slug>". Results render before any contact request. */
(function () {
  'use strict';
  var CFG = window.PB_CONFIG || {};
  var PB = window.PB || {};
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  function num(el) {
    if (!el) return NaN;
    var v = String(el.value || '').replace(/[$,%\s]/g, '');
    if (v === '') return NaN;
    return Number(v);
  }
  function money(n, dec) {
    if (!isFinite(n)) return '—';
    return (n < 0 ? '-$' : '$') + Math.abs(n).toLocaleString('en-US', { minimumFractionDigits: dec || 0, maximumFractionDigits: dec || 0 });
  }
  function int(n) { return isFinite(n) ? Math.round(n).toLocaleString('en-US') : '—'; }
  function pct(n, d) { return isFinite(n) ? n.toFixed(d == null ? 0 : d) + '%' : '—'; }
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function err(root, msg) { var e = $('.err', root); if (e) e.textContent = msg || ''; }
  function started(root, id) { if (!root._started) { root._started = true; PB.track && PB.track('tool_start', { tool_id: id }); } }

  /* Lead capture shown under results */
  function leadBox(root, id, getData) {
    var box = $('.leadbox', root);
    if (!box) return;
    var form = $('form', box);
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var d = PB.readForm(form), msg = $('.formmsg', form);
      if (d.company_website_hp) return;
      if (!d.name || !PB.validEmail(d.email)) { msg.textContent = 'Please add your name and a valid business email.'; msg.style.color = '#FF6FA3'; return; }
      if (!d.consent_contact) { msg.textContent = 'Please confirm we can email you this report.'; msg.style.color = '#FF6FA3'; return; }
      delete d.company_website_hp;
      var data = getData();
      if (!data) { msg.textContent = 'Run the tool first, then request your report.'; return; }
      d.tool_id = id; d.tool_version = CFG.toolVersion; d.form_id = 'tool-report';
      d.inputs = data.inputs; d.results = data.results;
      PB.submitLead(d, msg, $('button[type=submit]', form));
    });
  }
  function showLead(root) { var b = $('.leadbox', root); if (b) b.hidden = false; }
  function complete(root, id) { if (!root._done) { root._done = true; PB.track && PB.track('tool_complete', { tool_id: id }); } showLead(root); }

  var tools = {};

  /* 1 — Marketing Investment (Budget) Calculator */
  tools['marketing-budget-calculator'] = function (root) {
    var id = 'marketing-budget-calculator', out = $('.result-body', root), last = null;
    var S = [['maintain', 'Maintain', 5], ['moderate', 'Moderate growth', 10], ['accelerated', 'Accelerated growth', 15], ['aggressive', 'Aggressive expansion', 25]];
    function run(e) {
      if (e) e.preventDefault();
      started(root, id);
      var rev = num($('#bc-revenue', root));
      var sel = $('input[name=ambition]:checked', root);
      if (!isFinite(rev) || rev <= 0) { err(root, 'Enter your annual revenue as a number greater than zero.'); return; }
      if (!sel) { err(root, 'Choose a growth ambition.'); return; }
      err(root, '');
      var p = Number(sel.value), annual = rev * p / 100, monthly = annual / 12;
      var label = S.filter(function (s) { return s[2] === p; })[0][1];
      var rows = S.map(function (s) { var a = rev * s[2] / 100; return '<div class="row"><span>' + s[1] + ' (' + s[2] + '%)</span><b>' + money(a) + ' / yr · ' + money(a / 12) + ' / mo</b></div>'; }).join('');
      out.innerHTML = '<div class="lbl">' + esc(label) + ' · ' + p + '% of revenue</div><div class="big">' + money(annual) + '</div><p>per year, or <b style="color:#fff">' + money(monthly) + '</b> per month (' + money(annual / 4) + ' per quarter).</p>' +
        '<div class="lbl" style="margin-top:22px">All scenarios</div>' + rows +
        '<p style="margin-top:16px;font-size:13px">Percentages are illustrative planning assumptions, not industry benchmarks.</p>';
      last = { inputs: { annual_revenue: rev, ambition_pct: p }, results: { annual_budget: Math.round(annual), monthly_budget: Math.round(monthly) } };
      complete(root, id);
    }
    $('form.tool-form', root).addEventListener('submit', run);
    var ex = $('[data-example]', root);
    if (ex) ex.addEventListener('click', function () { $('#bc-revenue', root).value = '5,000,000'; $('input[name=ambition][value="10"]', root).checked = true; run(); });
    leadBox(root, id, function () { return last; });
  };

  /* 2 — Marketing Playbook Score (maturity assessment) */
  tools['marketing-maturity-assessment'] = function (root) {
    var id = 'marketing-maturity-assessment', out = $('.result-body', root), last = null;
    var cats = [
      ['strategy', 'Strategy', 'Write or refresh a marketing strategy with explicit goals, a written plan and a named owner. Start with a short diagnosis before adding new activity.'],
      ['brand', 'Brand', 'Clarify your audience and positioning, then document core messaging so every channel and salesperson says the same thing.'],
      ['demand', 'Demand', 'Agree a lead-quality definition with sales, map the funnel stages, and focus spend on the two or three channels that produce qualified pipeline.'],
      ['operations', 'Operations', 'Clean up the CRM, document campaign workflows, and automate the repetitive handoffs that currently happen by hand.'],
      ['measurement', 'Measurement', 'Pick a handful of KPIs tied to revenue, fix the tracking behind them, and set a monthly reporting rhythm with leadership.'],
      ['team', 'Team', 'Match roles and capacity to the plan, close the biggest skill gaps through hiring, training or partners, and make ownership explicit.']
    ];
    function band(s) { return s <= 20 ? 'Reactive' : s <= 40 ? 'Foundational' : s <= 60 ? 'Developing' : s <= 80 ? 'Growth-ready' : 'Optimized'; }
    var form = $('form.tool-form', root);
    var prog = $('[data-progress]', root);
    function answered() { return $$('input[type=radio]:checked', form).length; }
    form.addEventListener('change', function () { started(root, id); if (prog) prog.textContent = answered() + ' of 18 answered'; });
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      started(root, id);
      if (answered() < 18) {
        err(root, 'Please answer all 18 questions (' + (18 - answered()) + ' left).');
        var first = $$('.q', form).filter(function (q) { return !$('input:checked', q); })[0];
        if (first) { first.scrollIntoView({ behavior: 'smooth', block: 'center' }); var r = $('input', first); if (r) r.focus({ preventScroll: true }); }
        return;
      }
      err(root, '');
      var total = 0, scores = cats.map(function (c) {
        var pts = 0; for (var i = 1; i <= 3; i++) pts += Number($('input[name="' + c[0] + i + '"]:checked', form).value);
        total += pts; return { key: c[0], name: c[1], rec: c[2], pts: pts, score: Math.round(pts / 12 * 100) };
      });
      var overall = Math.round(total / 72 * 100);
      var weakest = scores.slice().sort(function (a, b) { return a.pts - b.pts; }).slice(0, 2);
      out.innerHTML = '<div class="lbl">Your Marketing Playbook Score</div><div class="big">' + overall + '<span style="font-size:.45em;color:rgba(255,255,255,.6)"> / 100</span></div>' +
        '<p><b style="color:#fff">' + band(overall) + '.</b> ' + bandText(band(overall)) + '</p><div class="bars">' +
        scores.map(function (s) { return '<div class="bar"><div class="bl"><span>' + s.name + '</span><span>' + s.score + '</span></div><div class="bt"><div class="bf" style="width:' + s.score + '%"></div></div></div>'; }).join('') +
        '</div><div class="lbl" style="margin-top:20px">Start here</div>' +
        weakest.map(function (w) { return '<div class="row" style="display:block"><b>' + w.name + ' (' + w.score + ')</b><p style="margin:6px 0 0">' + w.rec + '</p></div>'; }).join('') +
        '<p style="margin-top:16px;font-size:13px">A proposed proprietary rubric for self-assessment — not a validated industry benchmark.</p>';
      var inputs = {}; $$('input[type=radio]:checked', form).forEach(function (r) { inputs[r.name] = Number(r.value); });
      var res = { overall: overall, band: band(overall) }; scores.forEach(function (s) { res[s.key] = s.score; });
      last = { inputs: inputs, results: res };
      complete(root, id);
      out.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
    function bandText(b) {
      return { 'Reactive': 'Marketing happens in response to requests, without a shared plan. The biggest gains come from basic strategy and ownership.',
        'Foundational': 'Some building blocks exist, but they are not yet connected. A written strategy and simple measurement will multiply what you already do.',
        'Developing': 'You have a working base. Focus on your weakest areas so they stop limiting the strong ones.',
        'Growth-ready': 'Marketing is planned and measured. The next step is sharper prioritization and scaling what works.',
        'Optimized': 'A mature, well-run function. Keep testing, refresh the plan regularly and protect what is working.' }[b];
    }
    leadBox(root, id, function () { return last; });
  };

  /* 3 — Fractional CMO Cost Calculator */
  tools['fractional-cmo-calculator'] = function (root) {
    var id = 'fractional-cmo-calculator', out = $('.result-body', root), last = null;
    var f = function (n) { return num($('#fc-' + n, root)); };
    function run(e) {
      if (e) e.preventDefault();
      started(root, id);
      var salary = f('salary'), bonus = f('bonus') || 0, burden = f('burden') || 0, recruit = f('recruit') || 0, overhead = f('overhead') || 0;
      var retainer = f('retainer'), months = f('months'), setup = f('setup') || 0, support = f('support') || 0;
      if (!(salary > 0)) { err(root, 'Enter a full-time base salary greater than zero.'); return; }
      if (!(retainer > 0)) { err(root, 'Enter a monthly fractional retainer greater than zero.'); return; }
      if (!(months >= 1 && months <= 12)) { err(root, 'Months per year must be between 1 and 12.'); return; }
      if ([bonus, burden, recruit].some(function (x) { return x < 0 || x > 200; })) { err(root, 'Percentages must be between 0 and 200.'); return; }
      err(root, '');
      var bonusAmt = salary * bonus / 100, burdenAmt = salary * burden / 100, recruitAmt = salary * recruit / 100;
      var ftRecurring = salary + bonusAmt + burdenAmt + overhead;
      var ftFirst = ftRecurring + recruitAmt;
      var frRecurring = retainer * months + support * months;
      var frFirst = frRecurring + setup;
      var saveFirst = ftFirst - frFirst, saveRec = ftRecurring - frRecurring;
      out.innerHTML = '<div class="lbl">First-year difference</div><div class="big">' + money(saveFirst) + '</div><p>' +
        (saveFirst >= 0 ? 'lower with a fractional CMO in year one (' + pct(saveFirst / ftFirst * 100) + ' less).' : 'higher with a fractional CMO in year one.') + '</p>' +
        '<div class="row"><span>Full-time — first year</span><b>' + money(ftFirst) + '</b></div>' +
        '<div class="row"><span>Full-time — recurring annual</span><b>' + money(ftRecurring) + '</b></div>' +
        '<div class="row"><span>Fractional — first year</span><b>' + money(frFirst) + '</b></div>' +
        '<div class="row"><span>Fractional — recurring annual</span><b>' + money(frRecurring) + '</b></div>' +
        '<div class="row"><span>Recurring difference</span><b>' + money(saveRec) + ' (' + pct(saveRec / ftRecurring * 100) + ')</b></div>' +
        '<p style="margin-top:16px;font-size:13px">Cost is only part of the decision: a fractional CMO provides part-time capacity, while a full-time executive is fully dedicated. Compare scope as well as price.</p>';
      last = { inputs: { salary: salary, bonus_pct: bonus, burden_pct: burden, recruiting_pct: recruit, overhead: overhead, retainer: retainer, months: months, setup: setup, support_monthly: support },
        results: { ft_first_year: Math.round(ftFirst), ft_recurring: Math.round(ftRecurring), fr_first_year: Math.round(frFirst), fr_recurring: Math.round(frRecurring), first_year_difference: Math.round(saveFirst) } };
      complete(root, id);
    }
    $('form.tool-form', root).addEventListener('submit', run);
    var ex = $('[data-example]', root);
    if (ex) ex.addEventListener('click', function () {
      var v = { salary: '250,000', bonus: '20', burden: '25', recruit: '25', overhead: '15,000', retainer: '12,000', months: '12', setup: '0', support: '0' };
      Object.keys(v).forEach(function (k) { $('#fc-' + k, root).value = v[k]; }); run();
    });
    leadBox(root, id, function () { return last; });
  };

  /* 4 — Marketing Growth Calculator */
  tools['marketing-growth-calculator'] = function (root) {
    var id = 'marketing-growth-calculator', out = $('.result-body', root), last = null;
    var f = function (n) { return num($('#gc-' + n, root)); };
    function run(e) {
      if (e) e.preventDefault();
      started(root, id);
      var cur = f('current'), tgt = f('target'), deal = f('deal'), win = f('win'), l2o = f('l2o'), months = f('months');
      if (!(cur >= 0) || !(tgt > 0)) { err(root, 'Enter current and target revenue as numbers (target greater than zero).'); return; }
      if (!(deal > 0)) { err(root, 'Average deal value must be greater than zero.'); return; }
      if (!(win > 0 && win <= 100)) { err(root, 'Win rate must be greater than 0% and no more than 100%.'); return; }
      if (!(l2o > 0 && l2o <= 100)) { err(root, 'Lead-to-opportunity rate must be greater than 0% and no more than 100%.'); return; }
      if (!(months >= 1 && months <= 60)) { err(root, 'Time period must be between 1 and 60 months.'); return; }
      err(root, '');
      var inc = Math.max(0, tgt - cur);
      var deals = Math.ceil(inc / deal), opps = Math.ceil(deals / (win / 100)), leads = Math.ceil(opps / (l2o / 100));
      if (inc === 0) {
        out.innerHTML = '<div class="lbl">Incremental revenue needed</div><div class="big">$0</div><p>Your target is at or below current revenue, so no additional pipeline is required by this model. Try a higher target.</p>';
      } else {
        out.innerHTML = '<div class="lbl">Over ' + months + ' month' + (months === 1 ? '' : 's') + ' you need</div><div class="big">' + int(leads) + ' leads</div><p>to generate ' + money(inc) + ' in new revenue.</p>' +
          '<div class="row"><span>Incremental revenue</span><b>' + money(inc) + '</b></div>' +
          '<div class="row"><span>Deals to win</span><b>' + int(deals) + ' (' + int(Math.ceil(deals / months)) + '/mo)</b></div>' +
          '<div class="row"><span>Opportunities</span><b>' + int(opps) + ' (' + int(Math.ceil(opps / months)) + '/mo)</b></div>' +
          '<div class="row"><span>Leads</span><b>' + int(leads) + ' (' + int(Math.ceil(leads / months)) + '/mo)</b></div>' +
          '<div class="row"><span>Pipeline value to create</span><b>' + money(opps * deal) + '</b></div>' +
          '<p style="margin-top:16px;font-size:13px">Pipeline is not realized revenue: these are the volumes needed if your conversion rates hold and deals close within the period.</p>';
      }
      last = { inputs: { current_revenue: cur, target_revenue: tgt, avg_deal: deal, win_rate: win, lead_to_opp: l2o, months: months }, results: { incremental: inc, deals: deals, opportunities: opps, leads: leads } };
      complete(root, id);
    }
    $('form.tool-form', root).addEventListener('submit', run);
    var ex = $('[data-example]', root);
    if (ex) ex.addEventListener('click', function () {
      var v = { current: '5,000,000', target: '6,500,000', deal: '50,000', win: '25', l2o: '10', months: '12' };
      Object.keys(v).forEach(function (k) { $('#gc-' + k, root).value = v[k]; }); run();
    });
    leadBox(root, id, function () { return last; });
  };

  /* 5 — Build Your Marketing Playbook (rules-based 90-day roadmap) */
  tools['marketing-playbook-builder'] = function (root) {
    var id = 'marketing-playbook-builder', out = $('.result-body', root), last = null;
    var OBJ = {
      grow: { name: 'Grow revenue from your current market', p: ['Tighten positioning for your best-fit customers', 'Build a demand program around the two strongest channels', 'Install a pipeline KPI scorecard'], k: ['Qualified opportunities per month', 'Win rate', 'Revenue from marketing-sourced pipeline'] },
      newmarket: { name: 'Enter a new market or region', p: ['Define the ideal customer and message for the new market', 'Run a focused launch in one or two channels', 'Set up local proof: reviews, partners, case examples'], k: ['Share of pipeline from new market', 'Cost per qualified lead in new market', 'Brand search volume in new market'] },
      launch: { name: 'Launch a new product or service', p: ['Write launch positioning and sales enablement', 'Sequence the launch: existing customers first, then new audiences', 'Measure adoption and feedback in the first 90 days'], k: ['Launch pipeline created', 'Adoption by existing customers', 'Sales conversations using new messaging'] },
      quality: { name: 'Improve lead quality', p: ['Agree lead definitions and handoff rules with sales', 'Re-weight spend toward channels that produce opportunities', 'Add nurture for leads not ready to buy'], k: ['Lead-to-opportunity rate', 'Cost per opportunity', 'Sales acceptance rate'] },
      awareness: { name: 'Build brand awareness', p: ['Clarify positioning and a consistent brand story', 'Pick two owned or earned channels to dominate (e.g. PR, social, events)', 'Track awareness signals alongside pipeline'], k: ['Branded search volume', 'Share of voice in priority channels', 'Direct and referral traffic'] },
      retention: { name: 'Improve retention and expansion', p: ['Map the customer journey after the sale', 'Build lifecycle communications and advocacy', 'Create an expansion and referral motion with account teams'], k: ['Retention rate', 'Expansion revenue', 'Referrals and reviews'] }
    };
    function run(e) {
      if (e) e.preventDefault();
      started(root, id);
      var form = $('form.tool-form', root), d = PB.readForm(form);
      var channels = $$('input[name=channels]:checked', form).map(function (x) { return x.value; });
      var constraints = $$('input[name=constraints]:checked', form).map(function (x) { return x.value; });
      if (!d.objective || !OBJ[d.objective]) { err(root, 'Choose your primary objective.'); return; }
      if (!d.model || !d.team || !d.budget || !d.positioning) { err(root, 'Please answer every question in steps 1–4.'); return; }
      err(root, '');
      var o = OBJ[d.objective], pri = o.p.slice(), rules = [];
      // Rule A: unclear positioning comes first for any objective.
      if (d.positioning !== 'clear' || constraints.indexOf('positioning') > -1) {
        pri = ['Clarify audience and positioning before scaling activity'].concat(pri.filter(function (x) { return !/positioning/i.test(x); })).slice(0, 3);
        rules.push('Positioning is not yet clear, so it becomes priority one.');
      }
      // Rule B: poor data → measurement priority replaces the third.
      if (constraints.indexOf('data') > -1) { pri[2] = 'Fix tracking and CRM data so results can be measured'; rules.push('Data gaps make measurement a top-three priority.'); }
      // Rule C: too many channels for team size → focus.
      var small = d.team === 'none' || d.team === 'one';
      if (small && channels.length > 3) { rules.push('With a small team and ' + channels.length + ' active channels, the plan narrows focus to two channels.'); }
      var owner = { none: 'External partner or fractional lead', one: 'Your marketing generalist, with senior strategic support', small: 'Marketing lead, with channel owners on the team', large: 'Head of marketing, with named channel owners' }[d.team];
      if (d.team === 'none') rules.push('No dedicated marketer, so ownership sits with an external or fractional lead.');
      var lowBudget = d.budget === 'under5' || constraints.indexOf('budget') > -1;
      if (lowBudget) rules.push('Limited budget favors owned and earned channels before paid scale.');
      var timeTight = constraints.indexOf('time') > -1 || small;
      var m30 = ['Confirm goals, targets and the three priorities with leadership', d.positioning !== 'clear' ? 'Draft positioning and core messaging; test with five customers' : 'Audit current channels against the objective', 'Set up a one-page KPI scorecard and baseline'];
      var m60 = ['Launch the first initiative in ' + (small || channels.length > 3 ? 'no more than two channels' : 'your strongest channels'), lowBudget ? 'Prioritize owned and earned tactics: content, email, PR, partnerships' : 'Allocate budget by priority, not by last year’s split', 'Review weekly; stop one activity that does not support the priorities'];
      var m90 = ['Read out results against the scorecard', 'Scale what worked; document what did not', timeTight ? 'Decide whether to add capacity (hire, partner or fractional support)' : 'Plan the next quarter’s initiatives'];
      var kpis = o.k.slice(); if (constraints.indexOf('data') > -1) kpis.push('Percentage of leads with complete source data');
      var list = function (a) { return '<ul>' + a.map(function (x) { return '<li>' + esc(x) + '</li>'; }).join('') + '</ul>'; };
      out.innerHTML = '<div class="roadmap"><div class="lbl">Your 90-day roadmap</div><div class="big" style="font-size:clamp(28px,3vw,38px);color:#fff">' + esc(o.name) + '</div>' +
        '<h3>Top three priorities</h3><ol style="padding-left:20px;margin:6px 0 0">' + pri.map(function (x) { return '<li style="color:rgba(255,255,255,.85);margin:4px 0">' + esc(x) + '</li>'; }).join('') + '</ol>' +
        '<h3>Recommended owner</h3><ul><li>' + esc(owner) + '</li></ul>' +
        '<h3>Days 1–30</h3>' + list(m30) + '<h3>Days 31–60</h3>' + list(m60) + '<h3>Days 61–90</h3>' + list(m90) +
        '<h3>KPIs to track</h3>' + list(kpis) +
        (rules.length ? '<h3>Why this plan</h3>' + list(rules) : '') +
        '<p style="margin-top:16px;font-size:13px">Generated by transparent rules from your answers — a starting point, not a bespoke consulting recommendation.</p></div>';
      last = { inputs: { objective: d.objective, model: d.model, positioning: d.positioning, channels: channels, budget: d.budget, team: d.team, constraints: constraints, timeline: d.timeline || '' }, results: { priorities: pri, owner: owner, kpis: kpis } };
      complete(root, id);
      out.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
    $('form.tool-form', root).addEventListener('submit', run);
    leadBox(root, id, function () { return last; });
  };

  $$('[data-tool]').forEach(function (root) {
    var t = tools[root.getAttribute('data-tool')];
    if (t) t(root);
  });
})();

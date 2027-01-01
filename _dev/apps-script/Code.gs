/**
 * PLAYBOOK LEAD TRACKER: one Google Sheet for all 19 websites.
 * Every form lands as a row in the "Leads" tab and emails both addresses below.
 *
 * SETUP (about 5 minutes)
 *  1. Make a new Google Sheet, for example "Playbook Leads".
 *  2. Extensions > Apps Script. Delete what is there, paste this whole file, Save.
 *  3. Choose "setup" in the function menu, press Run, and approve the permissions.
 *     You should get a test email, and a test row in the sheet.
 *  4. Deploy > New deployment > gear icon > Web app.
 *     Execute as: Me.   Who has access: Anyone.   Deploy, then copy the /exec address.
 *  5. Paste that address into assets/config.js (leadEndpoint) on each site. To keep it through rebuilds,
 *     also put it in the endpoint='' line of _dev/brands/<site>.py.
 * If you change this script later: Deploy > Manage deployments > Edit > Version: New version.
 */
var NOTIFY = 'hello@playbookgroup.net,matt@playbookgroup.net';
var SHEET = 'Leads';
var STATUSES = ['New', 'Contacted', 'Call booked', 'Proposal sent', 'Won', 'Lost', 'Not a fit'];
var DOMAINS = ['playbookgroup.net', 'therestaurantmarketing.agency', 'thehotelmarketing.agency', 'petcaremarketing.net',
  'financialservicesmarketing.net', 'seniorlivingmarketing.net', 'foodandbeveragemarketing.net', 'theb2bmarketing.agency',
  'thehomeservicesmarketing.agency', 'thedentalmarketing.agency', 'themedspamarketing.agency', 'themedicalmarketing.agency',
  'legalmarketingfirm.net', 'thewebsitedesign.company', 'seoagency.company', 'theadvertisingagency.net',
  'theleadgenerationagency.com', 'thesocialmediamarketing.agency', 'aimarketingagency.net'];
var MAX_PER_HOUR = 5;          // per email address
var REPEAT_WINDOW_MIN = 10;    // same person, same form, same message: counted once

// [column heading, how to read it from the form]
var COLS = [
  ['Received', function (d) { return d._now; }],
  ['Status', function () { return 'New'; }],
  ['Owner', function () { return ''; }],
  ['Follow up on', function () { return ''; }],
  ['Agency', function (d) { return d.agency || d.routing_brand || d._host; }],
  ['Name', function (d) { return d.name; }],
  ['Email', function (d) { return d._email; }],
  ['Phone', function (d) { return d.phone; }],
  ['Business', function (d) { return d.business || d.company; }],
  ['Website', function (d) { return d.website; }],
  ['Type of business', function (d) { return d.segment || d.industry; }],
  ['Service', function (d) { return d.service; }],
  ['Market', function (d) { return d.market; }],
  ['Budget', function (d) { return d.budget || d.revenue_range; }],
  ['Timing', function (d) { return d.timing; }],
  ['Message', function (d) { return d.message || d.objective; }],
  ['Tool', function (d) { return d.tool_id; }],
  ['Tool result', function (d) { return d.tool_result; }],
  ['Form', function (d) { return d.form_id; }],
  ['Page', function (d) { return d.source_url; }],
  ['Source', function (d) { return d.utm.utm_source; }],
  ['Medium', function (d) { return d.utm.utm_medium; }],
  ['Campaign', function (d) { return d.utm.utm_campaign; }],
  ['Term', function (d) { return d.utm.utm_term; }],
  ['Content', function (d) { return d.utm.utm_content; }],
  ['OK to contact', function (d) { return d.consent_contact; }],
  ['OK to send tips', function (d) { return d.consent_marketing === 'yes' ? 'yes' : 'no'; }],
  ['Email sent', function () { return ''; }],
  ['Tool details', function (d) { return d.results ? JSON.stringify(d.results) : ''; }],
  ['Lead ID', function (d) { return d._id; }]
];

function doGet() { return json_({ ok: true, service: 'playbook-leads' }); }

function doPost(e) {
  try {
    var raw = e && e.postData && e.postData.contents;
    if (!raw) return json_({ ok: false, error: 'empty' });
    if (raw.length > 20000) return json_({ ok: false, error: 'too_large' });
    return json_(save_(JSON.parse(raw)));
  } catch (err) { console.error(err); return json_({ ok: false, error: 'server' }); }
}

function save_(d) {
  if (d.hp || d.company_website_hp) return { ok: true };                      // a bot filled the hidden box
  d._email = String(d.email || '').trim().toLowerCase();
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(d._email)) return { ok: false, error: 'invalid_email' };
  if (!String(d.name || '').trim()) return { ok: false, error: 'missing_name' };
  if (d.consent_contact !== 'yes') return { ok: false, error: 'consent_required' };
  var m = String(d.source_url || '').match(/^https:\/\/(?:www\.)?([^\/:?#]+)(?:[\/?#]|$)/);
  d._host = m ? m[1].toLowerCase() : '';
  if (DOMAINS.indexOf(d._host) < 0) return { ok: false, error: 'unknown_site' };
  d.utm = d.utm || {};
  d._now = new Date();
  d._id = /^[\w-]{8,60}$/.test(d.lead_id || '') ? d.lead_id : Utilities.getUuid();

  var cache = CacheService.getScriptCache(), sheet, rowNo;
  var lock = LockService.getScriptLock(); lock.waitLock(15000);
  try {
    var same = 'd' + hash_([d._email, d._host, d.form_id, d.message || d.objective, d.tool_id].join('|'));
    if (cache.get(same) || cache.get('i' + d._id)) return { ok: true, repeat: true };
    var rate = 'r' + hash_(d._email), n = Number(cache.get(rate) || 0);
    if (n >= MAX_PER_HOUR) return { ok: false, error: 'rate_limited' };
    sheet = sheet_();
    sheet.appendRow(COLS.map(function (c) { return safe_(c[1](d)); }));
    rowNo = sheet.getLastRow();
    cache.put(same, '1', REPEAT_WINDOW_MIN * 60); cache.put('i' + d._id, '1', 21600); cache.put(rate, String(n + 1), 3600);
  } finally { lock.releaseLock(); }

  // The lead is already saved. A failed email is noted in the row, never lost.
  var sent;
  try { email_(d, sheet, rowNo); sent = 'yes'; } catch (err) { console.error(err); sent = 'FAILED'; }
  sheet.getRange(rowNo, col_('Email sent')).setValue(sent);
  return { ok: true, lead_id: d._id };
}

function email_(d, sheet, rowNo) {
  var skip = ['Status', 'Owner', 'Follow up on', 'Email sent', 'Tool details', 'Received', 'OK to contact'];
  var lines = COLS.filter(function (c) { return skip.indexOf(c[0]) < 0; })
    .map(function (c) { var v = c[1](d); return v ? c[0] + ': ' + String(v).slice(0, 2000) : ''; })
    .filter(String).join('\n');
  var link = SpreadsheetApp.getActiveSpreadsheet().getUrl() + '#gid=' + sheet.getSheetId() + '&range=A' + rowNo;
  var agency = String(d.agency || d._host), who = String(d.business || d.company || d.name);
  MailApp.sendEmail({
    to: NOTIFY, replyTo: d._email, name: 'Playbook leads',
    subject: ('New lead for ' + agency + ': ' + who + (d.market ? ' (' + d.market + ')' : '')).replace(/[\r\n]+/g, ' ').slice(0, 200),
    body: 'Reply to this email to write straight back to ' + d.name + '.\n\n' + lines + '\n\nOpen in the sheet: ' + link
  });
}

/** Run this once from the editor. Safe to run again. */
function setup() {
  var sh = sheet_();
  sh.getRange(2, col_('Status'), 2000, 1).setDataValidation(
    SpreadsheetApp.newDataValidation().requireValueInList(STATUSES, true).setAllowInvalid(false).build());
  sh.getRange(2, col_('Follow up on'), 2000, 1).setNumberFormat('yyyy-mm-dd');
  sh.getRange(2, col_('Received'), 2000, 1).setNumberFormat('yyyy-mm-dd hh:mm');
  var r = save_({ name: 'Test lead', email: Session.getEffectiveUser().getEmail() || 'test@example.com', business: 'Delete this row',
    agency: 'Petcare Marketing', message: 'If you can read this in your inbox and in the sheet, it works. ' + new Date(), form_id: 'setup-test',
    source_url: 'https://petcaremarketing.net/', consent_contact: 'yes' });
  console.log(r);
}

function sheet_() {
  var ss = SpreadsheetApp.getActiveSpreadsheet(), sh = ss.getSheetByName(SHEET) || ss.insertSheet(SHEET);
  if (sh.getLastRow() === 0) {
    sh.appendRow(COLS.map(function (c) { return c[0]; }));
    sh.setFrozenRows(1); sh.getRange(1, 1, 1, COLS.length).setFontWeight('bold');
  }
  return sh;
}
function col_(name) { for (var i = 0; i < COLS.length; i++) if (COLS[i][0] === name) return i + 1; }
function safe_(v) {   // keeps a visitor from planting a formula in the sheet
  if (v instanceof Date) return v;
  v = String(v == null ? '' : v).slice(0, 4000);
  return /^[\s]*[=+\-@]/.test(v) ? "'" + v : v;
}
function hash_(s) { return Utilities.base64EncodeWebSafe(Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, String(s))); }
function json_(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }

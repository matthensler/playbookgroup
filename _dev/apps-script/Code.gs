/**
 * Playbook lead endpoint — Google Apps Script web app writing to a Google Sheet (initial CRM).
 * Deploy: Extensions > Apps Script in the leads Sheet, paste this file, set NOTIFY_EMAIL,
 * Deploy > New deployment > Web app > Execute as: Me, Who has access: Anyone.
 * Put the /exec URL in site/assets/js/config.js -> leadEndpoint.
 * The Sheet itself stays private (share only with the sales owner).
 */
var SHEET_NAME = 'Leads';
var NOTIFY_EMAIL = 'matt@playbookgroup.net'; // lead alerts
var ALLOWED_ORIGINS = ['https://www.playbookgroup.net', 'https://playbookgroup.net'];
var MAX_PER_EMAIL_PER_HOUR = 5;
var DEDUPE_WINDOW_MIN = 10;

var HEADERS = ['lead_id', 'timestamp', 'name', 'email', 'phone', 'title', 'company', 'website', 'industry', 'revenue_range',
  'budget', 'objective', 'form_id', 'tool_id', 'tool_version', 'inputs_json', 'results_json', 'source_url',
  'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'consent_contact', 'consent_marketing',
  'routing_brand', 'status', 'owner', 'follow_up_date'];

function doPost(e) {
  try {
    if (!e || !e.postData || !e.postData.contents) return json_({ ok: false, error: 'empty' });
    if (e.postData.contents.length > 20000) return json_({ ok: false, error: 'too_large' });
    var d = JSON.parse(e.postData.contents);

    // Basic validation + spam protection
    if (d.company_website_hp) return json_({ ok: true }); // honeypot: pretend success
    var email = String(d.email || '').trim().toLowerCase();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) return json_({ ok: false, error: 'invalid_email' });
    if (!String(d.name || '').trim()) return json_({ ok: false, error: 'missing_name' });
    if (d.consent_contact !== 'yes') return json_({ ok: false, error: 'consent_required' });
    var src = String(d.source_url || '');
    if (ALLOWED_ORIGINS.length && !ALLOWED_ORIGINS.some(function (o) { return src.indexOf(o) === 0; }) && src.indexOf('http://localhost') !== 0) {
      return json_({ ok: false, error: 'origin' });
    }

    // Rate limit per email
    var cache = CacheService.getScriptCache();
    var key = 'rl_' + Utilities.base64EncodeWebSafe(email);
    var count = Number(cache.get(key) || 0);
    if (count >= MAX_PER_EMAIL_PER_HOUR) return json_({ ok: false, error: 'rate_limited' });
    cache.put(key, String(count + 1), 3600);

    var lock = LockService.getScriptLock();
    lock.waitLock(10000);
    try {
      var sh = sheet_();
      // Dedupe: same email + same form/tool within window -> update instead of append
      var now = new Date();
      var last = sh.getLastRow();
      if (last > 1) {
        var start = Math.max(2, last - 200);
        var rows = sh.getRange(start, 1, last - start + 1, HEADERS.length).getValues();
        for (var i = rows.length - 1; i >= 0; i--) {
          var r = rows[i];
          if (String(r[3]).toLowerCase() === email && r[12] === (d.form_id || '') && r[13] === (d.tool_id || '') &&
              (now - new Date(r[1])) / 60000 < DEDUPE_WINDOW_MIN) {
            return json_({ ok: true, lead_id: r[0], deduped: true });
          }
        }
      }
      var u = d.utm || {};
      var id = 'PB-' + Utilities.formatDate(now, 'UTC', 'yyyyMMdd') + '-' + Utilities.getUuid().slice(0, 8);
      var row = [id, now, clip_(d.name), email, clip_(d.phone), clip_(d.title), clip_(d.company), clip_(d.website), clip_(d.industry),
        clip_(d.revenue_range), clip_(d.budget), clip_(d.objective, 2000), clip_(d.form_id), clip_(d.tool_id), clip_(d.tool_version),
        clip_(JSON.stringify(d.inputs || {}), 4000), clip_(JSON.stringify(d.results || {}), 4000), clip_(src),
        clip_(u.utm_source), clip_(u.utm_medium), clip_(u.utm_campaign), clip_(u.utm_term), clip_(u.utm_content),
        d.consent_contact === 'yes' ? 'yes' : 'no', d.consent_marketing === 'yes' ? 'yes' : 'no',
        'Playbook', 'New', '', ''];
      sh.appendRow(row.map(safe_));
    } finally { lock.releaseLock(); }

    if (NOTIFY_EMAIL) {
      MailApp.sendEmail(NOTIFY_EMAIL, 'New Playbook lead: ' + (d.company || d.name) + (d.tool_id ? ' (' + d.tool_id + ')' : ''),
        'Name: ' + d.name + '\nEmail: ' + email + '\nCompany: ' + (d.company || '') + '\nForm: ' + (d.form_id || '') + ' ' + (d.tool_id || '') +
        '\nSource: ' + src + '\n\nSee the Leads sheet for details.');
    }
    return json_({ ok: true, lead_id: id });
  } catch (err) {
    console.error(err);
    return json_({ ok: false, error: 'server' });
  }
}

function doGet() { return json_({ ok: true, service: 'playbook-leads' }); }

function sheet_() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sh = ss.getSheetByName(SHEET_NAME) || ss.insertSheet(SHEET_NAME);
  if (sh.getLastRow() === 0) { sh.appendRow(HEADERS); sh.setFrozenRows(1); }
  return sh;
}
function clip_(v, n) { return String(v == null ? '' : v).slice(0, n || 500); }
// Prevent spreadsheet formula injection
function safe_(v) { return (typeof v === 'string' && /^[=+\-@]/.test(v)) ? "'" + v : v; }
function json_(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }

/** Optional: run on a monthly time trigger to delete unconverted leads older than RETENTION_DAYS. */
var RETENTION_DAYS = 730;
function purgeOldLeads() {
  var sh = sheet_(), data = sh.getDataRange().getValues(), cutoff = new Date(Date.now() - RETENTION_DAYS * 864e5);
  for (var i = data.length - 1; i >= 1; i--) {
    if (new Date(data[i][1]) < cutoff && ['New', 'Closed - Lost', 'Unqualified'].indexOf(data[i][26]) > -1) sh.deleteRow(i + 1);
  }
}

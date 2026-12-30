/* Google Analytics 4 (G-BP6X8P7PWD) with AI-referral tagging and key events */
window.dataLayer = window.dataLayer || [];
function gtag(){dataLayer.push(arguments);}
gtag('js', new Date());
(function () {
  var ref = document.referrer || '';
  var src = '';
  var m = [
    ['chatgpt', /chatgpt\.com|chat\.openai\.com/], ['perplexity', /perplexity\.ai/],
    ['gemini', /gemini\.google\.com|bard\.google\.com/], ['copilot', /copilot\.microsoft\.com|bing\.com\/chat/],
    ['claude', /claude\.ai/], ['deepseek', /deepseek\.com/], ['meta_ai', /meta\.ai/], ['grok', /grok\.com|x\.ai/]
  ];
  for (var i = 0; i < m.length; i++) { if (m[i][1].test(ref)) { src = m[i][0]; break; } }
  if (!src) {
    var u = new URLSearchParams(location.search).get('utm_source') || '';
    for (var j = 0; j < m.length; j++) { if (u.toLowerCase().indexOf(m[j][0]) === 0 || m[j][1].test(u)) { src = m[j][0]; break; } }
  }
  var cfg = {};
  if (src) { cfg.ai_source = src; }
  gtag('config', 'G-BP6X8P7PWD', cfg);
  if (src) { gtag('event', 'ai_referral', { ai_source: src, landing_page: location.pathname }); }
})();
document.addEventListener('click', function (e) {
  var b = e.target.closest && e.target.closest('form[toolname] button');
  if (b) { gtag('event', 'tool_use', { tool_name: b.form.getAttribute('toolname') }); }
});
window.gaLead = function (topic) {
  gtag('event', 'generate_lead', { form_topic: topic || '' });
  if (/speak|workshop|podcast/i.test(topic || '')) { gtag('event', 'speaker_invite', { form_topic: topic }); }
};

const db = new Database('mikel_message_board');
res.setHeader('Cache-Control','no-store');
if (req.method === 'GET') {
  const keys = db.listKeys().filter(k => k.startsWith('note_')).sort().reverse().slice(0,200);
  const messages = [];
  for (const key of keys) { try { const item = JSON.parse(db.get(key)); if (item && typeof item.message === 'string') messages.push(item); } catch (_) {} }
  res.json(messages);
} else if (req.method === 'POST') {
  const input = req.body;
  if (!input || typeof input.name !== 'string' || input.name.length > 30 || typeof input.message !== 'string' || !input.message.trim() || input.message.length > 500) { res.status(400); res.json({error:'invalid'}); }
  const crypto = require('crypto');
  const now = Date.now();
  const key = 'note_' + String(now).padStart(13,'0') + '_' + crypto.randomBytes(8).toString('hex');
  const item = {name: input.name.trim(), message: input.message.trim(), createdAt: new Date(now).toISOString()};
  db.set(key, JSON.stringify(item));
  res.status(201); res.json({ok:true});
} else { res.status(405); res.json({error:'method'}); }

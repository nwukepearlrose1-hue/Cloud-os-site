// Cloudflare Worker: serves the website from ./public (static assets) and the API below.
// Static files are matched first; /api/* has no matching file, so it reaches this code.

import model from './model.json'; // bundled at deploy time; loaded once per isolate, reused

const json = (obj, status = 200) =>
  new Response(JSON.stringify(obj), {
    status,
    headers: {
      'Content-Type': 'application/json',
      'Cache-Control': 'no-store',
      'X-Content-Type-Options': 'nosniff',
    },
  });

const bad = (message) => json({ error: message, modelVersion: model.modelVersion }, 400);

// Returns { x } on success or { error } on failure. Exported so it can be unit-tested.
export function validate(body) {
  if (typeof body !== 'object' || body === null || Array.isArray(body)) {
    return { error: 'Body must be a JSON object' };
  }
  const keys = Object.keys(body).sort();
  const expected = [...model.features].sort();
  if (keys.length !== expected.length || keys.some((k, i) => k !== expected[i])) {
    return { error: `Expected exactly these fields: ${model.features.join(', ')}` };
  }
  const x = [];
  for (const f of model.features) {
    const v = body[f];
    if (typeof v !== 'number') return { error: `${f} must be a number` };
    if (!Number.isFinite(v)) return { error: `${f} must be a finite number` };
    const [lo, hi] = model.ranges[f];
    if (v < lo || v > hi) return { error: `${f} must be between ${lo} and ${hi}` };
    x.push(v);
  }
  return { x };
}

export function predict(x) {
  const y = model.intercept + x.reduce((sum, v, i) => sum + v * model.weights[i], 0);
  return Math.round(y * 100) / 100;
}

export default {
  async fetch(request, env) {
    const { pathname } = new URL(request.url);

    if (pathname === '/api/health') {
      if (request.method !== 'GET') return json({ error: 'Use GET' }, 405);
      return json({ status: 'ok', modelVersion: model.modelVersion });
    }

    if (pathname === '/api/predict') {
      if (request.method !== 'POST') return json({ error: 'Use POST' }, 405);

      let body;
      try {
        body = await request.json();
      } catch {
        return bad('Malformed JSON');
      }

      const { x, error } = validate(body);
      if (error) return bad(error);

      return json({
        prediction: predict(x),
        units: model.units,
        modelVersion: model.modelVersion,
      });
    }

    // Unknown /api/* routes get a JSON 404; everything else goes back to the static
    // assets layer, which serves public/404.html with HTTP status 404.
    if (pathname.startsWith('/api/')) return json({ error: 'Not found' }, 404);
    return env.ASSETS.fetch(request);
  },
};

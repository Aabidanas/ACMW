export class APIError extends Error {
  constructor(code, message, details = []) { super(message); this.code = code; this.details = details || []; }
}

export async function api(path, body, {fetcher = fetch, pause = ms => new Promise(r => setTimeout(r, ms))} = {}) {
  for (let attempt = 0; attempt < 7; attempt++) {
    let response;
    try {
      response = await fetcher(path, body ? {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body)} : {});
    } catch { throw new APIError('connection_failed', 'Cannot reach ShadeShift. Check that the local server is running, then try again.'); }
    const payload = await response.json();
    if (response.status === 503 && payload.error?.code === 'engine_busy' && attempt < 6) {
      await pause(Math.min(5000, Math.max(2000, Number(response.headers.get('Retry-After') || 2) * 1000)));
      continue;
    }
    if (!response.ok) throw new APIError(payload.error?.code || 'request_failed', payload.error?.message || 'This request could not be completed.', payload.error?.details);
    return payload.result;
  }
}

// One heavy request at a time; superseded responses never update the interface.
// Aborting fetch alone would leave the Python CPU calculation running.
export class LatestQueue {
  constructor() { this.versions = new Map(); this.pending = new Map(); this.running = false; }
  invalidate(key) { this.versions.set(key, (this.versions.get(key) || 0) + 1); this.pending.delete(key); }
  submit(key, run, success, failure) {
    this.invalidate(key);
    this.pending.set(key, {key, version: this.versions.get(key), run, success, failure});
    this.drain();
  }
  async drain() {
    if (this.running) return;
    this.running = true;
    while (this.pending.size) {
      const key = this.pending.has('journey') ? 'journey' : this.pending.keys().next().value;
      const job = this.pending.get(key); this.pending.delete(key);
      try {
        const result = await job.run();
        if (job.version === this.versions.get(key)) job.success(result);
      } catch (error) {
        if (job.version === this.versions.get(key)) job.failure(error);
      }
    }
    this.running = false;
  }
}

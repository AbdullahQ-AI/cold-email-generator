import { describe, it, expect, beforeEach } from 'vitest';

describe('Session ID generation', () => {
  beforeEach(() => {
    localStorage.clear();
  });

  it('creates a new session ID if none exists', async () => {
    const { getSessionId } = await importApiModule();
    const id = getSessionId();
    expect(id).toBeTruthy();
    expect(typeof id).toBe('string');
  });

  it('reuses the same session ID on repeated calls', async () => {
    const { getSessionId } = await importApiModule();
    const first = getSessionId();
    const second = getSessionId();
    expect(first).toBe(second);
  });
});

// Dynamically re-import the module fresh each time so localStorage
// mocking behaves predictably across tests.
async function importApiModule() {
  const mod = await import('./api.js?t=' + Date.now());
  return mod;
}
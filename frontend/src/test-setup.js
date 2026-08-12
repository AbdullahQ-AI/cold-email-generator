import '@testing-library/jest-dom';

// Node.js's newer built-in localStorage can conflict with jsdom's
// implementation in some environments. Provide a reliable in-memory
// mock so tests behave consistently regardless of Node version.
class LocalStorageMock {
  constructor() {
    this.store = {};
  }
  clear() {
    this.store = {};
  }
  getItem(key) {
    return this.store[key] || null;
  }
  setItem(key, value) {
    this.store[key] = String(value);
  }
  removeItem(key) {
    delete this.store[key];
  }
}

globalThis.localStorage = new LocalStorageMock();
import Gio from "gi://Gio";
import GLib from "gi://GLib";
import system from "system";

const encoder = new TextEncoder();
const decoder = new TextDecoder();

function readRandomBytes(length) {
  const out = new Uint8Array(length);
  try {
    const file = Gio.File.new_for_path("/dev/urandom");
    const stream = file.read(null);
    let offset = 0;
    while (offset < length) {
      const bytes = stream.read_bytes(length - offset, null);
      const arr = bytes.get_data();
      if (!arr || arr.length === 0) break;
      out.set(arr, offset);
      offset += arr.length;
    }
    stream.close(null);
    if (offset === length) return out;
  } catch {
    // Fallback to GLib PRNG if /dev/urandom is unavailable
  }
  for (let i = 0; i < length; i++) {
    out[i] = GLib.random_int_range(0, 256);
  }
  return out;
}

function toUint8Array(data) {
  if (data instanceof Uint8Array) return data;
  if (data instanceof ArrayBuffer) return new Uint8Array(data);
  if (ArrayBuffer.isView(data)) {
    return new Uint8Array(data.buffer, data.byteOffset, data.byteLength);
  }
  if (typeof data === "string") return encoder.encode(data);
  throw new TypeError("Expected BufferSource");
}

function hexToBytes(hex) {
  const out = new Uint8Array(hex.length / 2);
  for (let i = 0; i < out.length; i++) {
    out[i] = parseInt(hex.slice(i * 2, i * 2 + 2), 16);
  }
  return out;
}

export class ShimHeaders {
  constructor(init = undefined) {
    this._map = new Map();
    if (!init) return;
    if (init instanceof ShimHeaders) {
      for (const [k, v] of init._map.entries()) {
        this._map.set(k, v);
      }
    } else if (Array.isArray(init)) {
      for (const pair of init) {
        if (Array.isArray(pair) && pair.length >= 2) {
          this.append(pair[0], pair[1]);
        }
      }
    } else if (typeof init === "object") {
      for (const [k, v] of Object.entries(init)) {
        if (v !== undefined) this.set(k, v);
      }
    }
  }

  _norm(name) {
    return String(name).toLowerCase();
  }

  get(name) {
    const val = this._map.get(this._norm(name));
    return val === undefined ? null : val;
  }

  has(name) {
    return this._map.has(this._norm(name));
  }

  set(name, value) {
    this._map.set(this._norm(name), String(value));
  }

  append(name, value) {
    const key = this._norm(name);
    const prev = this._map.get(key);
    this._map.set(key, prev === undefined ? String(value) : `${prev}, ${String(value)}`);
  }

  delete(name) {
    this._map.delete(this._norm(name));
  }

  entries() {
    return this._map.entries();
  }

  keys() {
    return this._map.keys();
  }

  values() {
    return this._map.values();
  }

  forEach(cb, thisArg = undefined) {
    for (const [k, v] of this._map.entries()) {
      cb.call(thisArg, v, k, this);
    }
  }

  [Symbol.iterator]() {
    return this._map.entries();
  }
}

function decodeQueryComponent(s) {
  return decodeURIComponent(String(s).replace(/\+/g, " "));
}

export class ShimURLSearchParams {
  constructor(init = "") {
    this._pairs = [];
    if (!init) return;
    if (init instanceof ShimURLSearchParams) {
      for (const [k, v] of init._pairs) this._pairs.push([k, v]);
    } else if (typeof init === "string") {
      const raw = init.startsWith("?") ? init.slice(1) : init;
      if (raw) {
        for (const part of raw.split("&")) {
          if (part === "") continue;
          const eq = part.indexOf("=");
          if (eq === -1) {
            this._pairs.push([decodeQueryComponent(part), ""]);
          } else {
            this._pairs.push([
              decodeQueryComponent(part.slice(0, eq)),
              decodeQueryComponent(part.slice(eq + 1))
            ]);
          }
        }
      }
    } else if (Array.isArray(init)) {
      for (const [k, v] of init) this._pairs.push([String(k), String(v)]);
    } else if (typeof init === "object") {
      for (const [k, v] of Object.entries(init)) this._pairs.push([String(k), String(v)]);
    }
  }

  get(name) {
    const k = String(name);
    const found = this._pairs.find(([pk]) => pk === k);
    return found ? found[1] : null;
  }

  getAll(name) {
    const k = String(name);
    return this._pairs.filter(([pk]) => pk === k).map(([, pv]) => pv);
  }

  has(name) {
    const k = String(name);
    return this._pairs.some(([pk]) => pk === k);
  }

  set(name, value) {
    const k = String(name);
    const v = String(value);
    let replaced = false;
    this._pairs = this._pairs.filter(([pk]) => {
      if (pk !== k) return true;
      if (!replaced) {
        replaced = true;
        return true;
      }
      return false;
    });
    if (replaced) {
      const idx = this._pairs.findIndex(([pk]) => pk === k);
      this._pairs[idx][1] = v;
    } else {
      this._pairs.push([k, v]);
    }
  }

  append(name, value) {
    this._pairs.push([String(name), String(value)]);
  }

  delete(name) {
    const k = String(name);
    this._pairs = this._pairs.filter(([pk]) => pk !== k);
  }

  entries() {
    return this._pairs[Symbol.iterator]();
  }

  keys() {
    return this._pairs.map(([k]) => k)[Symbol.iterator]();
  }

  values() {
    return this._pairs.map(([, v]) => v)[Symbol.iterator]();
  }

  [Symbol.iterator]() {
    return this.entries();
  }

  toString() {
    return this._pairs
      .map(([k, v]) => `${encodeURIComponent(k)}=${encodeURIComponent(v)}`)
      .join("&");
  }
}

export class ShimURL {
  constructor(input, base = undefined) {
    let raw = String(input);
    const fullRe = /^([a-zA-Z][a-zA-Z0-9+.-]*):\/\/([^/?#]*)([^?#]*)(\?[^#]*)?(#.*)?$/;
    let match = raw.match(fullRe);
    if (!match) {
      if (!base) {
        throw new TypeError(`Invalid URL: ${raw}`);
      }
      const b = base instanceof ShimURL ? base : new ShimURL(base);
      if (raw.startsWith("//")) {
        raw = `${b.protocol}${raw}`;
      } else if (raw.startsWith("/")) {
        raw = `${b.origin}${raw}`;
      } else if (raw.startsWith("?")) {
        raw = `${b.origin}${b.pathname}${raw}`;
      } else if (raw.startsWith("#")) {
        raw = `${b.origin}${b.pathname}${b.search}${raw}`;
      } else {
        const dir = b.pathname.slice(0, b.pathname.lastIndexOf("/") + 1);
        raw = `${b.origin}${dir}${raw}`;
      }
      match = raw.match(fullRe);
      if (!match) throw new TypeError(`Invalid URL: ${raw}`);
    }

    this.protocol = `${match[1].toLowerCase()}:`;
    const authority = match[2];
    const colonIdx = authority.lastIndexOf(":");
    if (colonIdx !== -1 && !authority.endsWith("]")) {
      this.hostname = authority.slice(0, colonIdx).toLowerCase();
      this.port = authority.slice(colonIdx + 1);
    } else {
      this.hostname = authority.toLowerCase();
      this.port = "";
    }
    this.host = this.port ? `${this.hostname}:${this.port}` : this.hostname;
    this.origin = `${this.protocol}//${this.host}`;
    this.pathname = match[3] || "/";
    this.search = match[4] || "";
    this.hash = match[5] || "";
    this.searchParams = new ShimURLSearchParams(this.search);
  }

  get href() {
    const qs = this.searchParams.toString();
    const search = qs ? `?${qs}` : "";
    return `${this.origin}${this.pathname}${search}${this.hash}`;
  }

  toString() {
    return this.href;
  }

  toJSON() {
    return this.href;
  }
}

export class ShimRequest {
  constructor(input, init = {}) {
    if (input instanceof ShimRequest) {
      this.url = input.url;
      this.method = (init.method || input.method || "GET").toUpperCase();
      this.headers = new ShimHeaders(init.headers || input.headers);
      this._bodyText = init.body !== undefined ? String(init.body) : input._bodyText;
      this.cf = init.cf !== undefined ? init.cf : input.cf;
    } else {
      this.url = String(input);
      this.method = (init.method || "GET").toUpperCase();
      this.headers = new ShimHeaders(init.headers);
      if (init.body === undefined || init.body === null) {
        this._bodyText = "";
      } else if (typeof init.body === "string") {
        this._bodyText = init.body;
      } else if (init.body instanceof Uint8Array || ArrayBuffer.isView(init.body) || init.body instanceof ArrayBuffer) {
        this._bodyText = decoder.decode(toUint8Array(init.body));
      } else {
        this._bodyText = String(init.body);
      }
      if ("cf" in init) {
        this.cf = init.cf;
      }
    }
  }

  async text() {
    return this._bodyText;
  }

  async json() {
    return JSON.parse(this._bodyText);
  }

  async arrayBuffer() {
    return encoder.encode(this._bodyText).buffer;
  }

  clone() {
    const init = {
      method: this.method,
      headers: new ShimHeaders(this.headers),
      body: this._bodyText
    };
    if ("cf" in this) init.cf = this.cf;
    return new ShimRequest(this.url, init);
  }
}

export class ShimResponse {
  constructor(body = null, init = {}) {
    this.status = init.status !== undefined ? Number(init.status) : 200;
    this.statusText = init.statusText || "";
    this.ok = this.status >= 200 && this.status < 300;
    this.headers = new ShimHeaders(init.headers);
    if (body === null || body === undefined) {
      this._bodyText = "";
    } else if (typeof body === "string") {
      this._bodyText = body;
    } else if (body instanceof Uint8Array || ArrayBuffer.isView(body) || body instanceof ArrayBuffer) {
      this._bodyText = decoder.decode(toUint8Array(body));
    } else {
      this._bodyText = String(body);
    }
  }

  static json(data, init = {}) {
    const headers = new ShimHeaders(init.headers);
    if (!headers.has("content-type")) {
      headers.set("content-type", "application/json; charset=utf-8");
    }
    return new ShimResponse(JSON.stringify(data), { ...init, headers });
  }

  async text() {
    return this._bodyText;
  }

  async json() {
    return JSON.parse(this._bodyText);
  }

  async arrayBuffer() {
    return encoder.encode(this._bodyText).buffer;
  }

  clone() {
    return new ShimResponse(this._bodyText, {
      status: this.status,
      statusText: this.statusText,
      headers: new ShimHeaders(this.headers)
    });
  }
}

export function createMemoryStorage(initialEntries = {}) {
  const store = new Map(Object.entries(initialEntries).map(([k, v]) => [String(k), String(v)]));
  const faultMode = { getError: null, setError: null, removeError: null };

  return {
    get length() {
      return store.size;
    },
    key(index) {
      return Array.from(store.keys())[index] ?? null;
    },
    getItem(key) {
      if (faultMode.getError) throw faultMode.getError;
      const k = String(key);
      return store.has(k) ? store.get(k) : null;
    },
    setItem(key, value) {
      if (faultMode.setError) throw faultMode.setError;
      store.set(String(key), String(value));
    },
    removeItem(key) {
      if (faultMode.removeError) throw faultMode.removeError;
      store.delete(String(key));
    },
    clear() {
      store.clear();
    },
    _dump() {
      return Object.fromEntries(store.entries());
    },
    _setFaultMode(next = {}) {
      faultMode.getError = next.getError || null;
      faultMode.setError = next.setError || null;
      faultMode.removeError = next.removeError || null;
    }
  };
}

function createCryptoShim() {
  const subtleImpl = {
    async digest(algorithm, data) {
      const name = typeof algorithm === "string" ? algorithm : algorithm?.name;
      if (!name || String(name).toUpperCase() !== "SHA-256") {
        throw new Error(`Unsupported digest algorithm: ${name}`);
      }
      const bytes = toUint8Array(data);
      const cs = new GLib.Checksum(GLib.ChecksumType.SHA256);
      cs.update(bytes);
      const hex = cs.get_string();
      return hexToBytes(hex).buffer;
    }
  };

  return {
    subtle: subtleImpl,
    _subtleImpl: subtleImpl,
    getRandomValues(typedArray) {
      if (!ArrayBuffer.isView(typedArray)) {
        throw new TypeError("Expected TypedArray");
      }
      const bytes = readRandomBytes(typedArray.byteLength);
      new Uint8Array(typedArray.buffer, typedArray.byteOffset, typedArray.byteLength).set(bytes);
      return typedArray;
    },
    randomUUID() {
      const b = readRandomBytes(16);
      b[6] = (b[6] & 0x0f) | 0x40;
      b[8] = (b[8] & 0x3f) | 0x80;
      const hex = Array.from(b, (x) => x.toString(16).padStart(2, "0")).join("");
      return `${hex.slice(0, 8)}-${hex.slice(8, 12)}-${hex.slice(12, 16)}-${hex.slice(16, 20)}-${hex.slice(20)}`;
    }
  };
}

const PY_D1_BRIDGE = `
import json, sqlite3, sys

db_path = sys.argv[1]
schema_path = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] else ""
conn = sqlite3.connect(db_path, isolation_level=None)
conn.row_factory = sqlite3.Row
conn.execute("PRAGMA foreign_keys = ON")

if schema_path:
    with open(schema_path, "r", encoding="utf-8") as f:
        conn.executescript(f.read())

def run_stmt(sql, params):
    cur = conn.execute(sql, params)
    cols = [d[0] for d in cur.description] if cur.description else None
    rows = []
    if cols is not None:
        for r in cur.fetchall():
            rows.append({c: r[idx] for idx, c in enumerate(cols)})
    return {
        "results": rows,
        "changes": cur.rowcount if cur.rowcount and cur.rowcount > 0 else 0,
        "last_row_id": cur.lastrowid if cur.lastrowid is not None else 0,
        "rows_read": len(rows),
        "rows_written": cur.rowcount if (cols is None and cur.rowcount and cur.rowcount > 0) else 0,
    }

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    req = json.loads(line)
    op = req.get("op")
    try:
        if op == "close":
            print(json.dumps({"ok": True}), flush=True)
            break
        elif op == "exec":
            conn.executescript(req["sql"])
            print(json.dumps({"ok": True}), flush=True)
        elif op == "query":
            res = run_stmt(req["sql"], req.get("params", []))
            print(json.dumps({"ok": True, "data": res}), flush=True)
        elif op == "batch":
            stmts = req.get("stmts", [])
            out = []
            conn.execute("BEGIN IMMEDIATE")
            try:
                for st in stmts:
                    out.append(run_stmt(st["sql"], st.get("params", [])))
                conn.execute("COMMIT")
            except Exception:
                conn.execute("ROLLBACK")
                raise
            print(json.dumps({"ok": True, "data": out}), flush=True)
        else:
            print(json.dumps({"ok": False, "error": f"Unknown op: {op}"}), flush=True)
    except Exception as exc:
        print(json.dumps({"ok": False, "error": f"D1_ERROR: {exc}"}), flush=True)

conn.close()
`;

function normalizeParam(val) {
  if (val === undefined) {
    throw new Error("D1_TYPE_ERROR: Type 'undefined' not supported for value binding");
  }
  if (typeof val === "boolean") return val ? 1 : 0;
  return val;
}

export function createD1Database(dbPath, schemaPath = "") {
  const proc = Gio.Subprocess.new(
    ["python3", "-u", "-c", PY_D1_BRIDGE, String(dbPath), String(schemaPath || "")],
    Gio.SubprocessFlags.STDIN_PIPE | Gio.SubprocessFlags.STDOUT_PIPE
  );
  const stdin = proc.get_stdin_pipe();
  const stdout = new Gio.DataInputStream({ base_stream: proc.get_stdout_pipe() });
  let closed = false;

  const metrics = {
    batchCalls: 0,
    queryCalls: 0,
    execCalls: 0,
    rowsRead: 0,
    rowsWritten: 0
  };

  function rpc(payload) {
    if (closed) throw new Error("D1 bridge is closed");
    const line = JSON.stringify(payload) + "\n";
    stdin.write_all(encoder.encode(line), null);
    const [respLine] = stdout.read_line_utf8(null);
    if (respLine === null) {
      throw new Error("D1 bridge subprocess terminated unexpectedly");
    }
    const parsed = JSON.parse(respLine);
    if (!parsed.ok) {
      throw new Error(parsed.error || "D1_ERROR: unknown sqlite failure");
    }
    return parsed.data;
  }

  function makeStatement(sql, boundParams = []) {
    return {
      _sql: sql,
      _params: boundParams,
      bind(...params) {
        const next = params.map(normalizeParam);
        return makeStatement(sql, next);
      },
      async first(colName = undefined) {
        metrics.queryCalls += 1;
        const res = rpc({ op: "query", sql, params: boundParams });
        metrics.rowsRead += res.rows_read;
        if (!res.results.length) return null;
        const row = res.results[0];
        if (colName !== undefined) return row[colName] ?? null;
        return row;
      },
      async all() {
        metrics.queryCalls += 1;
        const res = rpc({ op: "query", sql, params: boundParams });
        metrics.rowsRead += res.rows_read;
        metrics.rowsWritten += res.rows_written;
        return {
          results: res.results,
          success: true,
          meta: {
            changes: res.changes,
            last_row_id: res.last_row_id,
            rows_read: res.rows_read,
            rows_written: res.rows_written
          }
        };
      },
      async run() {
        metrics.queryCalls += 1;
        const res = rpc({ op: "query", sql, params: boundParams });
        metrics.rowsRead += res.rows_read;
        metrics.rowsWritten += res.rows_written;
        return {
          results: [],
          success: true,
          meta: {
            changes: res.changes,
            last_row_id: res.last_row_id,
            rows_read: res.rows_read,
            rows_written: res.rows_written
          }
        };
      },
      async raw() {
        metrics.queryCalls += 1;
        const res = rpc({ op: "query", sql, params: boundParams });
        metrics.rowsRead += res.rows_read;
        return res.results.map((r) => Object.values(r));
      }
    };
  }

  return {
    prepare(sql) {
      return makeStatement(String(sql), []);
    },
    async batch(statements) {
      metrics.batchCalls += 1;
      const stmts = statements.map((st) => ({
        sql: st._sql,
        params: st._params || []
      }));
      const results = rpc({ op: "batch", stmts });
      return results.map((res) => {
        metrics.rowsRead += res.rows_read;
        metrics.rowsWritten += res.rows_written;
        return {
          results: res.results,
          success: true,
          meta: {
            changes: res.changes,
            last_row_id: res.last_row_id,
            rows_read: res.rows_read,
            rows_written: res.rows_written
          }
        };
      });
    },
    async exec(sql) {
      metrics.execCalls += 1;
      rpc({ op: "exec", sql: String(sql) });
      return { count: 1, duration: 0 };
    },
    getMetrics() {
      return { ...metrics };
    },
    resetMetrics() {
      metrics.batchCalls = 0;
      metrics.queryCalls = 0;
      metrics.execCalls = 0;
      metrics.rowsRead = 0;
      metrics.rowsWritten = 0;
    },
    close() {
      if (closed) return;
      try {
        rpc({ op: "close" });
      } catch {
        // Ignore on close
      }
      closed = true;
      try {
        stdin.close(null);
      } catch {}
      try {
        proc.wait(null);
      } catch {}
    }
  };
}

export function installWebShims(options = {}) {
  const storage = options.storage || createMemoryStorage(options.initialStorage || {});
  const cryptoObj = createCryptoShim();
  const fetchCalls = [];
  let fetchHandler = options.fetchHandler || (async (url) => {
    throw new Error(`No mock fetchHandler configured for ${url}`);
  });

  const fetchMock = async (input, init = {}) => {
    const url = input instanceof ShimRequest ? input.url : String(input);
    const headers = new ShimHeaders(init.headers || (input instanceof ShimRequest ? input.headers : undefined));
    const method = (init.method || (input instanceof ShimRequest ? input.method : "GET")).toUpperCase();
    const body = init.body !== undefined ? init.body : (input instanceof ShimRequest ? input._bodyText : undefined);
    const callRecord = {
      url,
      method,
      headers: Object.fromEntries(headers.entries()),
      body,
      keepalive: Boolean(init.keepalive),
      init: { ...init }
    };
    fetchCalls.push(callRecord);
    return await fetchHandler(url, init, callRecord);
  };

  globalThis.Headers = ShimHeaders;
  globalThis.URL = ShimURL;
  globalThis.URLSearchParams = ShimURLSearchParams;
  globalThis.Request = ShimRequest;
  globalThis.Response = ShimResponse;
  globalThis.crypto = cryptoObj;
  if (typeof globalThis.performance === "undefined") {
    const startUs = GLib.get_monotonic_time();
    globalThis.performance = {
      now() {
        return (GLib.get_monotonic_time() - startUs) / 1000;
      }
    };
  }
  if (typeof globalThis.AbortController === "undefined") {
    globalThis.AbortController = class ShimAbortController {
      constructor() {
        this.signal = { aborted: false, reason: undefined, addEventListener() {}, removeEventListener() {} };
      }
      abort(reason = new Error("Aborted")) {
        this.signal.aborted = true;
        this.signal.reason = reason;
      }
    };
  }
  globalThis.localStorage = storage;
  globalThis.fetch = fetchMock;
  globalThis.location = new ShimURL(options.origin || "https://corvus.expert/");
  if (typeof globalThis.window === "undefined") {
    globalThis.window = globalThis;
  }

  return {
    storage,
    crypto: cryptoObj,
    fetchCalls,
    getFetchCalls() {
      return fetchCalls.slice();
    },
    clearFetchCalls() {
      fetchCalls.length = 0;
    },
    setFetchHandler(fn) {
      fetchHandler = fn;
    },
    setSubtleEnabled(enabled) {
      if (enabled) {
        cryptoObj.subtle = cryptoObj._subtleImpl;
      } else {
        delete cryptoObj.subtle;
      }
    },
    setStorageFaultMode(mode) {
      storage._setFaultMode(mode);
    },
    resetStorage(entries = {}) {
      storage.clear();
      storage._setFaultMode({});
      for (const [k, v] of Object.entries(entries)) {
        storage.setItem(k, v);
      }
    }
  };
}

export function assert(cond, msg = "Assertion failed") {
  if (!cond) throw new Error(msg);
}

export function assertEqual(actual, expected, msg = "") {
  if (actual !== expected) {
    throw new Error(`${msg ? msg + ": " : ""}expected ${JSON.stringify(expected)}, got ${JSON.stringify(actual)}`);
  }
}

export function assertMatch(str, regex, msg = "") {
  if (!regex.test(String(str))) {
    throw new Error(`${msg ? msg + ": " : ""}expected ${JSON.stringify(str)} to match ${regex}`);
  }
}

function toFileUrl(pathStr) {
  if (pathStr.startsWith("file://")) return pathStr;
  const f = Gio.File.new_for_path(pathStr);
  return f.get_uri();
}

async function runCliEntrypoint() {
  const scriptPath = ARGV[0];
  if (!scriptPath) {
    printerr("Usage: gjs -m tests/run_js_harness.mjs <script.mjs> [args...]");
    system.exit(2);
  }
  const web = installWebShims();
  const dbs = [];
  const api = {
    ...web,
    createD1Database(dbPath, schemaPath = "") {
      const db = createD1Database(dbPath, schemaPath);
      dbs.push(db);
      return db;
    },
    createMemoryStorage,
    installWebShims,
    assert,
    assertEqual,
    assertMatch,
    toFileUrl,
    ARGV: ARGV.slice(1)
  };

  try {
    const mod = await import(toFileUrl(scriptPath));
    if (typeof mod.default === "function") {
      await mod.default(api);
    }
  } finally {
    for (const db of dbs) {
      db.close();
    }
  }
}

if (!globalThis.__CORVUS_HARNESS_RUNNING__ && typeof ARGV !== "undefined" && ARGV.length > 0) {
  globalThis.__CORVUS_HARNESS_RUNNING__ = true;
  const mainLoop = new GLib.MainLoop(null, false);
  let exitCode = 0;
  runCliEntrypoint()
    .then(() => {
      exitCode = 0;
      mainLoop.quit();
    })
    .catch((err) => {
      printerr(err && err.stack ? `${err.message}\n${err.stack}` : String(err));
      exitCode = 1;
      mainLoop.quit();
    });
  mainLoop.run();
  system.exit(exitCode);
}

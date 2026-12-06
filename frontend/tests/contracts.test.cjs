const { test } = require("node:test");
const assert = require("node:assert/strict");
const ts = require("typescript");
const fs = require("node:fs");
const vm = require("node:vm");
function storage() {
  const m = new Map();
  return {
    getItem: (k) => m.get(k) || null,
    setItem: (k, v) => m.set(k, v),
    removeItem: (k) => m.delete(k),
  };
}
function moduleAt(file, extras = {}) {
  const source = fs.readFileSync(
    require("node:path").join(__dirname, "../src", file),
    "utf8",
  );
  const output = ts.transpileModule(source, {
    compilerOptions: {
      module: ts.ModuleKind.CommonJS,
      target: ts.ScriptTarget.ES2022,
    },
  }).outputText;
  const exports = {};
  vm.runInNewContext(output, {
    exports,
    require,
    sessionStorage: storage(),
    window: { dispatchEvent: () => {} },
    Event,
    crypto: require("node:crypto").webcrypto,
    Intl,
    Error,
    Response,
    ...extras,
  });
  return exports;
}
test("drafts stay isolated by account and session", () => {
  const { useCart } = moduleAt("features/menu/cart.ts");
  const item = { id: 1, name: "Bia", price: "15000" };
  useCart.getState().add("1:2", item);
  useCart.getState().add("1:2", item);
  useCart.getState().add("2:2", item);
  assert.equal(useCart.getState().drafts["1:2"][0].qty, 2);
  assert.equal(useCart.getState().drafts["2:2"][0].qty, 1);
  assert.equal(useCart.getState().drafts["1:3"], undefined);
});
test("zero quantity removes only the matching draft line", () => {
  const { useCart } = moduleAt("features/menu/cart.ts");
  useCart.getState().add("1:1", { id: 1 });
  useCart.getState().add("1:1", { id: 2 });
  useCart.getState().update("1:1", 1, { qty: 0 });
  assert.equal(useCart.getState().drafts["1:1"].length, 1);
  assert.equal(useCart.getState().drafts["1:1"][0].id, 2);
});
test("logout clearAll removes previous account drafts", () => {
  const { useCart } = moduleAt("features/menu/cart.ts");
  useCart.getState().add("1:1", { id: 1 });
  useCart.getState().clearAll();
  assert.equal(Object.keys(useCart.getState().drafts).length, 0);
});
test("API POST preserves supplied idempotency key and bearer", async () => {
  const s = storage();
  s.setItem("hien-token", "test-token");
  let sent;
  const { api } = moduleAt("services/api.ts", {
    sessionStorage: s,
    fetch: async (url, opt) => {
      sent = opt;
      return new Response("{}", { status: 200 });
    },
  });
  await api("/orders", { qty: 1 }, "same-key");
  assert.equal(sent.headers["Idempotency-Key"], "same-key");
  assert.equal(sent.headers.Authorization, "Bearer test-token");
  assert.equal(sent.body, '{"qty":1}');
});
test("API network failure does not report successful save", async () => {
  const { api } = moduleAt("services/api.ts", {
    fetch: async () => {
      throw new Error("offline");
    },
  });
  await assert.rejects(
    api("/workspace"),
    (e) => e.status === 0 && e.message.includes("chưa được xác nhận lưu"),
  );
});
test("401 clears token and emits expiration", async () => {
  const s = storage();
  s.setItem("hien-token", "old");
  let emitted = false;
  const { api } = moduleAt("services/api.ts", {
    sessionStorage: s,
    window: {
      dispatchEvent: () => {
        emitted = true;
      },
    },
    fetch: async () => new Response('{"detail":"Hết phiên"}', { status: 401 }),
  });
  await assert.rejects(api("/workspace"));
  assert.equal(s.getItem("hien-token"), null);
  assert.equal(emitted, true);
});
test("409 retains useful Vietnamese conflict reason", async () => {
  const { api } = moduleAt("services/api.ts", {
    fetch: async () =>
      new Response('{"detail":"Bàn vừa có khách"}', { status: 409 }),
  });
  await assert.rejects(
    api("/tables/1/open", {}),
    (e) => e.status === 409 && e.message === "Bàn vừa có khách",
  );
});
test("non JSON proxy failure has a readable message", async () => {
  const { api } = moduleAt("services/api.ts", {
    fetch: async () => new Response("<html>Error</html>", { status: 502 }),
  });
  await assert.rejects(
    api("/workspace"),
    (e) => e.status === 502 && e.message.includes("chưa sẵn sàng"),
  );
});

test("cart quantity respects the API limit when an item is tapped repeatedly", () => {
  const { useCart } = moduleAt("features/menu/cart.ts");
  for (let i = 0; i < 110; i++) useCart.getState().add("1:1", { id: 1 });
  assert.equal(useCart.getState().drafts["1:1"][0].qty, 100);
});

test("Vietnamese search handles uppercase accents, spaces and the letter đ", () => {
  const { normalizeSearch } = moduleAt("services/workspace.ts");
  assert.equal(normalizeSearch("  ĐẬU phụ "), "dau phu");
});

test("table work excludes drafts and completed lines but retains unavailable items", () => {
  const { sessionWork } = moduleAt("services/workspace.ts");
  const result = sessionWork({
    items: ["DRAFT", "SENT", "READY", "SERVED", "CANCELLED", "UNAVAILABLE"].map(
      (status) => ({ status }),
    ),
    tasks: [{ status: "OPEN" }, { status: "RESOLVED" }],
  });
  assert.equal(result.ready, 1);
  assert.equal(result.pending, 3);
  assert.equal(result.tasks, 1);
});

test("CSV escapes separators and neutralizes spreadsheet formulas", () => {
  const { csvCell, elapsedMinutes } = moduleAt("services/workspace.ts");
  assert.equal(csvCell('B01, "hiên"'), '"B01, ""hiên"""');
  assert.equal(csvCell("=1+1"), '"\'=1+1"');
  assert.equal(
    elapsedMinutes("2026-12-05T01:00:00Z", "2026-12-05T01:15:00Z"),
    15,
  );
  assert.equal(elapsedMinutes("invalid", "invalid"), 0);
});

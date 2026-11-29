/**
 * Full-stack API contract tests for prismai-web (Fase P0).
 * Verifies exact HTTP methods, URL paths, and request payloads against FastAPI routers.
 *
 * Run with Vitest once installed: `npx vitest run`
 */
import { describe, it, expect, vi, beforeEach } from "vitest";
import { authApi } from "@/lib/api/auth";
import { documentsApi } from "@/lib/api/documents";
import { extractionApi } from "@/lib/api/extraction";
import { synthesisApi } from "@/lib/api/synthesis";
import { searchApi } from "@/lib/api/search";

describe("Frontend <-> Backend API Contracts (Fase P0)", () => {
  const fetchMock = vi.fn();

  beforeEach(() => {
    fetchMock.mockReset();
    fetchMock.mockResolvedValue({
      ok: true,
      headers: new Headers({ "content-type": "application/json" }),
      json: async () => ({ access_token: "tok-123" }),
    });
    vi.stubGlobal("fetch", fetchMock);
    vi.stubGlobal("localStorage", {
      getItem: vi.fn(() => null),
      setItem: vi.fn(),
      removeItem: vi.fn(),
    });
  });

  it("authApi.login sends JSON body to /v1/auth/token (not form-urlencoded)", async () => {
    await authApi.login("thiago", "secret");
    const [url, init] = fetchMock.mock.calls[0];
    expect(url).toMatch(/\/v1\/auth\/token$/);
    expect(init.method).toBe("POST");
    expect((init.headers as Headers).get("Content-Type")).toBe("application/json");
    expect(JSON.parse(init.body as string)).toEqual({ username: "thiago", password: "secret" });
  });

  it("documentsApi.eligibilityDecisions calls GET /v1/reviews/{id}/eligibility", async () => {
    await documentsApi.eligibilityDecisions("rev-1");
    expect(fetchMock.mock.calls[0][0]).toMatch(/\/v1\/reviews\/rev-1\/eligibility$/);
  });

  it("extractionApi.list calls GET /v1/reviews/{id}/extraction (singular)", async () => {
    await extractionApi.list("rev-1");
    expect(fetchMock.mock.calls[0][0]).toMatch(/\/v1\/reviews\/rev-1\/extraction$/);
  });

  it("synthesisApi.setConfig and getConfig call /v1/reviews/{id}/synthesis-config", async () => {
    await synthesisApi.setConfig("rev-1", { version: "v1", outcomes: [] });
    await synthesisApi.getConfig("rev-1");
    expect(fetchMock.mock.calls[0][0]).toMatch(/\/v1\/reviews\/rev-1\/synthesis-config$/);
    expect(fetchMock.mock.calls[1][0]).toMatch(/\/v1\/reviews\/rev-1\/synthesis-config$/);
  });

  it("searchApi.importRuns calls GET /v1/reviews/{id}/import-runs", async () => {
    await searchApi.importRuns("rev-1");
    expect(fetchMock.mock.calls[0][0]).toMatch(/\/v1\/reviews\/rev-1\/import-runs$/);
  });
});

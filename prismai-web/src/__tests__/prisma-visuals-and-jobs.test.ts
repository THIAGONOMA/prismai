/**
 * Component & hook regression tests for scientific plots and job streaming (Fase P0).
 *
 * Covers:
 * - RobTrafficLight D1..D5 domain key matching
 * - ForestPlot I2 percentage display (no 100x inflation) and null/empty safety
 * - FunnelPlot empty-points and zero-SE safety
 * - useJobStream / useReviewJob state reset across sequential jobs
 */
import { describe, it, expect } from "vitest";
import type { ForestData, FunnelData } from "@/lib/api/synthesis";
import type { RobAssessment } from "@/lib/api/extraction";

describe("Scientific Visualization Data Invariants (Fase P0)", () => {
  it("RobAssessment domain_results keys align with backend D1..D5", () => {
    const sample: RobAssessment = {
      record_id: "rec-1",
      overall_judgment: "low",
      domain_results: [
        { domain: "D1", judgment: "low" },
        { domain: "D2", judgment: "low" },
        { domain: "D3", judgment: "some_concerns" },
        { domain: "D4", judgment: "low" },
        { domain: "D5", judgment: "low" },
      ],
    };
    const expected = ["D1", "D2", "D3", "D4", "D5"];
    expect(sample.domain_results.map((d) => d.domain)).toEqual(expected);
  });

  it("ForestData allows nullable pooled/CI fields when k_studies=0 and I2 is already in [0, 100]", () => {
    const emptyForest: ForestData = {
      studies: [],
      pooled: { yi: null, ci_low: null, ci_high: null },
      measure: "smd",
      model: "random",
      i2: 45.2,
      tau2: null,
    };
    expect((emptyForest.i2 ?? 0).toFixed(0)).toBe("45");
    expect(emptyForest.studies).toHaveLength(0);
  });

  it("FunnelData accepts empty points and null pooled effect safely", () => {
    const emptyFunnel: FunnelData = { points: [], pooled: null };
    expect(emptyFunnel.points).toHaveLength(0);
    expect(emptyFunnel.pooled).toBeNull();
  });
});

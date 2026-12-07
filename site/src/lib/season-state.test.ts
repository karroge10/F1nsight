import { describe, expect, it } from "vitest";
import type { RaceSummary } from "@/lib/data";
import { homeState } from "./season-state";

function race(round: number, status: RaceSummary["status"], hasResults: boolean, cancelled = false): RaceSummary {
  return { season: 2026, round, status, hasResults, cancelled } as RaceSummary;
}

describe("homeState", () => {
  it("keeps the forecast upcoming before the race", () => {
    expect(homeState([race(22, "completed", true), race(23, "next", false)], { season: 2026, round: 23 })).toBe("upcoming");
  });

  it("marks the forecast pending once the race is over but has no result", () => {
    expect(homeState([race(22, "completed", true), race(23, "completed", false)], { season: 2026, round: 23 })).toBe("pending");
  });

  it("ends the season when the final race has its result", () => {
    expect(homeState([race(22, "completed", true), race(23, "completed", true)], { season: 2026, round: 23 })).toBe("season-over");
  });

  it("ignores a cancelled final round", () => {
    expect(homeState([race(22, "completed", true), race(23, "cancelled", false, true)], { season: 2026, round: 22 })).toBe("season-over");
  });

  it("treats a stale forecast mid-season as pending, not season over", () => {
    expect(homeState([race(20, "completed", true), race(21, "next", false)], { season: 2026, round: 20 })).toBe("pending");
  });
});

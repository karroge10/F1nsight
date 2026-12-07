import type { RaceSummary } from "@/lib/data";

/**
 * What the home page should show.
 * - "upcoming": the forecast race has not finished yet (normal weekend or build-up).
 * - "pending": the forecast race is over but its result is not in the data yet.
 * - "season-over": no race left in the season and the final round has its result.
 */
export type HomeState = "upcoming" | "pending" | "season-over";

export function homeState(calendar: RaceSummary[], forecastRace: { season: number; round: number }): HomeState {
  const races = calendar.filter((race) => !race.cancelled);
  const last = races[races.length - 1];
  const seasonDone = races.length > 0 && races.every((race) => race.status === "completed");
  if (seasonDone && last.hasResults) return "season-over";
  const forecast = races.find((race) => race.season === forecastRace.season && race.round === forecastRace.round);
  return forecast?.status === "completed" ? "pending" : "upcoming";
}

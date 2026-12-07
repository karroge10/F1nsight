import Link from "next/link";
import type { Lookups, Race, RaceSummary, SeasonStandings } from "@/lib/data";
import type { BacktestRaceRecord } from "@/lib/model-record";
import { formatPoints } from "@/lib/format";
import { Section } from "@/components/ui/section";
import { DriverPortrait } from "@/components/ui/driver-portrait";
import { TeamLogo } from "@/components/ui/team-logo";
import { LocalTime } from "@/components/ui/local-time";
import { DriverStandingsTable, ConstructorStandingsTable } from "@/components/stats/standings-tables";
import { ResultsTable } from "@/components/stats/results-table";
import { IconCalendar, IconCrown, IconChequered, IconGarage, IconPulse } from "@/components/icons";

interface SeasonOverProps {
  season: number;
  standings: SeasonStandings;
  lookups: Lookups;
  lastRace: Race | null;
  record: BacktestRaceRecord[];
  /** Races this season with a forecast published and verified before the start. */
  publishedRaces: number;
  nextSeasonOpener: RaceSummary | null;
}

/** Home page between seasons: champions, final standings, the last result and the model's season record. */
export function SeasonOver({ season, standings, lookups, lastRace, record, publishedRaces, nextSeasonOpener }: SeasonOverProps) {
  const driver = standings.drivers.list[0] ?? null;
  const team = standings.constructors.list[0] ?? null;
  const driverTeam = driver?.constructorIds?.[driver.constructorIds.length - 1] ?? "";
  const correct = record.filter((row) => row.winnerCorrect).length;
  const meanLogLoss = record.length ? record.reduce((sum, row) => sum + row.logLoss, 0) / record.length : null;

  return (
    <>
      <div id="season-over" className="mx-auto max-w-[1440px] px-4 pt-8 sm:px-6 sm:pt-12">
        <h1 className="display text-[clamp(4rem,2.25rem+6vw,7rem)] leading-[0.95] text-ink">{season} season complete</h1>
        <div className="mt-8 grid gap-8 sm:grid-cols-2">
          {driver ? (
            <div className="grid grid-cols-[7rem_1fr] items-center gap-x-5">
              <DriverPortrait driverId={driver.id} name={lookups.driverName(driver.id)} teamColor={lookups.teamColor(driverTeam)} size={112} />
              <div className="min-w-0">
                <p className="text-ui text-ink-3">Drivers&apos; champion</p>
                <Link href={`/drivers/${driver.id}`} className="tap-hit headline block truncate text-h2 text-ink hover:underline underline-offset-2">
                  {lookups.driverName(driver.id)}
                </Link>
                <p className="mt-1 text-ui text-ink-2"><span className="timing">{formatPoints(driver.points)}</span> pts, <span className="timing">{driver.wins}</span> wins</p>
              </div>
            </div>
          ) : null}
          {team ? (
            <div className="grid grid-cols-[7rem_1fr] items-center gap-x-5">
              <span className="flex justify-center"><TeamLogo constructorId={team.id} name={lookups.teamName(team.id)} color={lookups.teamColor(team.id)} size={72} /></span>
              <div className="min-w-0">
                <p className="text-ui text-ink-3">Constructors&apos; champion</p>
                <Link href={`/teams/${team.id}`} className="tap-hit headline block truncate text-h2 text-ink hover:underline underline-offset-2">
                  {lookups.teamName(team.id)}
                </Link>
                <p className="mt-1 text-ui text-ink-2"><span className="timing">{formatPoints(team.points)}</span> pts, <span className="timing">{team.wins}</span> wins</p>
              </div>
            </div>
          ) : null}
        </div>
        <p className="mt-8 flex items-center gap-2 text-body text-ink-2">
          <IconCalendar size="1rem" className="text-ink-3" />
          {nextSeasonOpener ? (
            <span>
              {nextSeasonOpener.season} starts with the {nextSeasonOpener.raceName},{" "}
              <LocalTime iso={nextSeasonOpener.sessions.race ?? nextSeasonOpener.time ?? `${nextSeasonOpener.date}T12:00:00Z`} options={{ day: "numeric", month: "short", year: "numeric" }} />.
              The forecast appears closer to the weekend.
            </span>
          ) : (
            <span>The {season + 1} forecast appears closer to the first race.</span>
          )}
        </p>
      </div>

      {record.length ? (
        <Section title="Model record" icon={IconPulse} info="Winner forecasts for every round this season against the actual winner. Log loss is the mean penalty on the winner probability; lower is better.">
          <dl className="grid grid-cols-2 gap-x-6 gap-y-4 sm:grid-cols-4">
            <RecordStat label="Winner called" value={`${correct}/${record.length}`} />
            <RecordStat label="Hit rate" value={`${Math.round((correct / record.length) * 100)}%`} />
            <RecordStat label="Log loss" value={meanLogLoss === null ? "" : meanLogLoss.toFixed(2)} />
            <RecordStat label="Published pre-race" value={String(publishedRaces)} />
          </dl>
          <p className="mt-4 text-ui"><Link href="/model-record" className="tap-hit text-ink-2 underline underline-offset-2 hover:text-ink">Full record</Link></p>
        </Section>
      ) : null}

      {lastRace && lastRace.results.length ? (
        <Section
          title={lastRace.raceName}
          icon={IconChequered}
          flush
          aside={<Link href={`/races/${lastRace.season}/${lastRace.round}`} className="tap-hit hover:text-ink underline-offset-2 hover:underline">Full result</Link>}
        >
          <ResultsTable results={lastRace.results.slice(0, 10)} lookups={lookups} compact season={lastRace.season} />
        </Section>
      ) : null}

      <Section title="Drivers" icon={IconCrown} flush aside={<Link href="/standings" className="tap-hit hover:text-ink underline-offset-2 hover:underline">Standings</Link>}>
        <DriverStandingsTable standings={standings} lookups={lookups} limit={10} />
      </Section>

      <Section title="Constructors" icon={IconGarage} flush>
        <ConstructorStandingsTable standings={standings} lookups={lookups} />
      </Section>
    </>
  );
}

function RecordStat({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <dt className="text-ui text-ink-3">{label}</dt>
      <dd className="timing text-h2 text-ink">{value}</dd>
    </div>
  );
}

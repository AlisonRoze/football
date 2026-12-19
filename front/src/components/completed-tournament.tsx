"use client";

import Image from "next/image";
import Link from "next/link";
import { useState } from "react";
import type { FinalMatch, SquadPlayer, TournamentDetail as TournamentRecord } from "@/lib/tournaments";

export function CompletedTournament({
  tournament,
  match,
}: {
  tournament: TournamentRecord;
  match: FinalMatch;
}) {
  const [tab, setTab] = useState<"protocol" | "events">("protocol");

  const events = [
    ...match.homeSquad.map((player) => ({ ...player, team: match.homeTeam })),
    ...match.awaySquad.map((player) => ({ ...player, team: match.awayTeam })),
  ].filter((player) => player.goals > 0);

  return (
    <main className="protocol-sheet mx-auto w-[75rem] max-w-[calc(100%-2rem)] pt-8 pb-24">
      <div className="flex items-start gap-3">
        <Link
          href={`/tournaments/${tournament.id}`}
          aria-label="К турниру"
          className="no-print mt-0.5 inline-flex h-9 w-9 shrink-0 items-center justify-center rounded-full border border-[#20251F]/15 text-[#20251F]"
        >
          <Chevron />
        </Link>
        <div>
          <h1 className="text-[1.65rem] font-semibold tracking-tight text-[#20251F]">{tournament.name}</h1>
          <p className="mt-1 flex flex-wrap gap-x-5 gap-y-1 text-sm text-[#8A9188]">
            <span>
              {tournament.startDate} - {tournament.endDate}
            </span>
            <span>{tournament.formatLabel}</span>
            <span>{tournament.teamsLabel}</span>
            <span>{tournament.status}</span>
          </p>
        </div>
      </div>

      <section className="scoreboard relative mt-10 overflow-hidden rounded-[1.75rem] bg-[#E7F0E4] px-8 py-12 text-center text-[#20251F] sm:px-14 sm:py-14">
        <img
          src="/Union-4.svg"
          alt=""
          className="pointer-events-none absolute top-1/2 -left-16 h-56 w-auto -translate-y-1/2"
        />
        <img
          src="/Union-4.svg"
          alt=""
          className="pointer-events-none absolute top-1/2 -right-16 h-56 w-auto -translate-y-1/2"
        />
        <p className="relative text-base font-medium tracking-[0.04em] uppercase">
          {match.dateLabel}
          <span className="mx-3 font-normal text-[#8A9188]">|</span>
          {match.time}
        </p>
        <p className="relative mt-3 flex items-center justify-center gap-1.5 text-base text-[#8A9188]">
          <PinIcon />
          {match.venue}
        </p>
        <div className="score-row relative mt-12 grid items-center gap-4 sm:grid-cols-[1fr_auto_auto_auto_1fr] sm:gap-8 sm:px-6">
          <p className="font-mono text-[2rem] font-normal tracking-[0.16em] uppercase sm:text-left">{match.homeTeam}</p>
          <Crest src={match.homeLogo} size="lg" />
          <p className="score-value min-w-16 text-5xl font-medium tabular-nums">
            {match.homeScore != null && match.awayScore != null
              ? `${match.homeScore} : ${match.awayScore}`
              : ""}
          </p>
          <Crest src={match.awayLogo} size="lg" />
          <p className="font-mono text-[2rem] font-normal tracking-[0.16em] uppercase sm:text-right">{match.awayTeam}</p>
        </div>
        <p className="relative mt-12 flex items-center justify-center gap-10 text-base">
          <span>{match.league}</span>
          <span>{match.round}</span>
        </p>
      </section>

      <section className="lineup mt-6 overflow-hidden rounded-[1.35rem] bg-white">
        <div className="no-print grid grid-cols-2 text-base tracking-[0.08em] text-[#7C877E] uppercase">
          <button
            type="button"
            onClick={() => setTab("protocol")}
            className={`py-5 ${tab === "protocol" ? "bg-[#E7F0E4] text-[#20251F]" : "bg-white"}`}
          >
            Протокол
          </button>
          <button
            type="button"
            disabled
            aria-disabled="true"
            className="cursor-not-allowed bg-white py-5"
          >
            События
          </button>
        </div>

        {tab === "protocol" ? <Protocol match={match} /> : <Events events={events} />}
      </section>

      <button
        type="button"
        onClick={() => window.print()}
        className="no-print mt-6 flex w-full items-center justify-center gap-3 rounded-full bg-[var(--Green,#00B956)] px-6 py-4 text-base font-medium tracking-[0.06em] text-white uppercase"
      >
        Распечатать протокол
        <PrinterIcon />
      </button>
    </main>
  );
}

function Protocol({ match }: { match: FinalMatch }) {
  const played = match.homeScore != null && match.awayScore != null;
  return (
    <div>
      <div className="grid items-center gap-4 bg-[#E7F0E4] px-8 py-6 sm:grid-cols-[1fr_auto_1fr]">
        <div className="flex items-center gap-4">
          <Crest src={match.homeLogo} />
          <span className="font-mono text-xl font-normal tracking-[0.04em] text-[#20251F] uppercase">{match.homeTeam}</span>
        </div>
        <p className="text-center text-base font-semibold tracking-[0.14em] text-[#20251F] uppercase">
          Стартовые составы
        </p>
        <div className="flex items-center justify-end gap-4">
          <span className="font-mono text-xl font-normal tracking-[0.04em] text-[#20251F] uppercase">{match.awayTeam}</span>
          <Crest src={match.awayLogo} />
        </div>
      </div>
      <div className="grid sm:grid-cols-2">
        <ul className="sm:border-r sm:border-[#E6EEE4]">
          {match.homeSquad.map((player) => (
            <li
              key={player.id}
              className={`grid min-h-[4.5rem] items-center gap-x-4 px-8 text-lg text-[#20251F] ${
                played
                  ? "grid-cols-[1.25rem_2.25rem_minmax(0,1fr)_5.5rem]"
                  : "grid-cols-[1.25rem_2.25rem_minmax(0,1fr)]"
              }`}
            >
              <span className="text-base text-[#8A9188]">{player.number}</span>
              <Image src={player.logo} alt="" width={36} height={36} className="h-9 w-9 object-contain" />
              <span className="truncate font-medium">{player.name}</span>
              {played ? <Goals count={player.goals} /> : null}
            </li>
          ))}
        </ul>
        <ul>
          {match.awaySquad.map((player) => (
            <li
              key={player.id}
              className={`grid min-h-[4.5rem] items-center gap-x-4 px-8 text-lg text-[#20251F] ${
                played
                  ? "grid-cols-[5.5rem_minmax(0,1fr)_2.25rem_1.25rem]"
                  : "grid-cols-[minmax(0,1fr)_2.25rem_1.25rem]"
              }`}
            >
              {played ? <Goals count={player.goals} side="away" /> : null}
              <span className="truncate text-right font-medium">{player.name}</span>
              <Image src={player.logo} alt="" width={36} height={36} className="h-9 w-9 justify-self-end object-contain" />
              <span className="text-right text-base text-[#8A9188]">{player.number}</span>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}

function Events({
  events,
}: {
  events: Array<SquadPlayer & { team: string }>;
}) {
  if (events.length === 0) {
    return <p className="px-6 py-10 text-center text-sm text-[#8A9188]">Событий матча нет</p>;
  }

  return (
    <ul>
      {events.map((event) => (
        <li key={event.id} className="flex items-center gap-3 border-t border-[#F0F2F0] px-5 py-3 text-[#20251F]">
          <Goals count={event.goals} />
          <span className="font-medium">{event.name}</span>
          <span className="text-sm text-[#8A9188]">{event.team}</span>
        </li>
      ))}
    </ul>
  );
}

function Goals({ count, side = "home" }: { count: number; side?: "home" | "away" }) {
  const mark = (
    <>
      {count > 0 ? <BallIcon /> : <span className="h-8 w-8" />}
      {count > 1 ? (
        <span className="font-[family-name:var(--font-source-sans)] text-base font-medium text-[#20251F]">
          x{count}
        </span>
      ) : (
        <span className="w-6" />
      )}
    </>
  );

  if (side === "away") {
    return (
      <span className="flex items-center justify-end gap-1">
        {count > 1 ? (
          <span className="font-[family-name:var(--font-source-sans)] text-base font-medium text-[#20251F]">
          x{count}
        </span>
        ) : (
          <span className="w-6" />
        )}
        {count > 0 ? <BallIcon /> : <span className="h-8 w-8" />}
      </span>
    );
  }

  return <span className="flex items-center gap-1">{mark}</span>;
}

function Crest({ src, size = "md" }: { src: string; size?: "md" | "lg" }) {
  const large = size === "lg";
  return (
    <span
      className={`inline-flex items-center justify-center rounded-full bg-white ${
        large ? "crest-lg h-24 w-24" : "h-16 w-16"
      }`}
    >
      <Image
        src={src}
        alt=""
        width={large ? 72 : 48}
        height={large ? 72 : 48}
        className={large ? "h-[4.5rem] w-[4.5rem] object-contain" : "h-12 w-12 object-contain"}
      />
    </span>
  );
}

function Chevron() {
  return (
    <svg viewBox="0 0 20 20" className="h-4 w-4" fill="none" aria-hidden="true">
      <path
        d="M12.5 4.5 7 10l5.5 5.5"
        stroke="currentColor"
        strokeWidth="1.6"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

function PinIcon() {
  return (
    <svg width="14" height="14" viewBox="0 0 14 14" fill="none" aria-hidden="true">
      <path
        d="M7 12.2S2.6 8.4 2.6 5.5a4.4 4.4 0 0 1 8.8 0c0 2.9-4.4 6.7-4.4 6.7Z"
        stroke="currentColor"
        strokeWidth="1.2"
      />
      <circle cx="7" cy="5.4" r="1.3" fill="currentColor" />
    </svg>
  );
}

function BallIcon() {
  return <img src="/ball_icon.svg" alt="" className="h-8 w-8 shrink-0" />;
}

function PrinterIcon() {
  return (
    <svg viewBox="0 0 20 20" className="h-4 w-4" fill="none" aria-hidden="true">
      <path
        d="M6 7V3.5h8V7M6 14.5H4.5A1.5 1.5 0 0 1 3 13V8.5A1.5 1.5 0 0 1 4.5 7h11A1.5 1.5 0 0 1 17 8.5V13a1.5 1.5 0 0 1-1.5 1.5H14"
        stroke="currentColor"
        strokeWidth="1.4"
        strokeLinejoin="round"
      />
      <path d="M6 12h8v4.5H6V12Z" stroke="currentColor" strokeWidth="1.4" strokeLinejoin="round" />
    </svg>
  );
}

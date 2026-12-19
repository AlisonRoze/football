"use client";

import Image from "next/image";
import { useState, type ReactNode } from "react";
import type { TeamMatch, TeamProfile } from "@/lib/teams";

const previewGroups = 2;

export function TeamPage({ team }: { team: TeamProfile }) {
  const [pastOnly, setPastOnly] = useState(true);
  const [open, setOpen] = useState(false);

  const visibleMatches = team.matches.filter((item) => item.past === pastOnly);
  const groups = groupByTournament(visibleMatches);
  const shown = open ? groups : groups.slice(0, previewGroups);

  return (
    <main className="mx-auto w-[75rem] max-w-[calc(100%-2rem)] pt-10 pb-24">
      <header className="flex flex-wrap items-center justify-between gap-8">
        <div className="flex items-center gap-5">
          <span className="inline-flex h-28 w-28 items-center justify-center rounded-full bg-[#D7F0FA]">
            <Image src={team.logo} alt="" width={84} height={84} className="h-20 w-20 object-contain" />
          </span>
          <div>
            <h1 className="font-mono text-[2rem] leading-[130%] font-normal tracking-[0.04em] text-[#20251F] uppercase">
              {team.name}
            </h1>
            <p className="mt-1 text-sm leading-5 text-[#8A9188]">
              {team.cityCaption}
              <br />
              {team.city}
            </p>
          </div>
        </div>
        <dl className="grid grid-cols-2 gap-x-12 gap-y-5">
          <Stat icon={<GridIcon />} label="Игры" value={team.games} />
          <Stat icon={<img src="/ball_icon.svg" alt="" className="h-7 w-7" />} label="Голы" value={team.goals} />
          <Stat icon={<TrophyIcon />} label="Турниры" value={team.tournaments} />
          <Stat icon={<PodiumIcon />} label="Победы" value={team.wins} />
        </dl>
      </header>

      <section className="mt-12" aria-labelledby="calendar-heading">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <h2 id="calendar-heading" className="text-[1.65rem] font-semibold text-[#20251F]">
            Календарь
          </h2>
          <label className="flex items-center gap-3 text-sm text-[#20251F]">
            Прошедшие матчи
            <button
              type="button"
              role="switch"
              aria-checked={pastOnly}
              onClick={() => setPastOnly((value) => !value)}
              className={`relative h-6 w-11 rounded-full transition-colors ${
                pastOnly ? "bg-[var(--Green,#00B956)]" : "bg-[#D5DDD3]"
              }`}
            >
              <span
                className={`absolute top-0.5 h-5 w-5 rounded-full bg-white transition-[left] ${
                  pastOnly ? "left-5" : "left-0.5"
                }`}
              />
            </button>
          </label>
        </div>

        <div className="mt-5 overflow-hidden rounded-[1.35rem] bg-white">
          {shown.length === 0 ? (
            <p className="px-6 py-10 text-center text-sm text-[#8A9188]">Матчей нет</p>
          ) : (
            shown.map(([title, matches]) => (
              <div key={title}>
                <p className="bg-[#E7F0E4] px-6 py-3 text-sm font-medium text-[#20251F]">{title}</p>
                <ul>
                  {matches.map((item) => (
                    <li
                      key={item.id}
                      className="grid items-center gap-3 border-b border-[#F3F5F3] px-6 py-4 sm:grid-cols-[9rem_minmax(0,1fr)_4.5rem]"
                    >
                      <div>
                        <p className="font-medium text-[#20251F]">{item.time}</p>
                        <p className="mt-1 flex items-center gap-1 text-xs text-[#8A9188]">
                          <PinIcon />
                          {item.venue}
                        </p>
                      </div>
                      <div className="flex flex-wrap items-center justify-center gap-x-3 gap-y-2 text-[#20251F]">
                        <Side logo={item.homeLogo} name={item.homeTeam} />
                        <span className="min-w-14 text-center text-lg font-semibold tabular-nums">
                          {formatScore(item)}
                        </span>
                        <Side logo={item.awayLogo} name={item.awayTeam} />
                      </div>
                      <p className="text-sm tracking-[0.04em] text-[#8A9188] uppercase sm:text-right">
                        {item.round}
                      </p>
                    </li>
                  ))}
                </ul>
              </div>
            ))
          )}
        </div>

        <button
          type="button"
          onClick={() => setOpen((value) => !value)}
          className="mt-5 flex w-full items-center justify-center gap-2 rounded-full bg-[var(--Green,#00B956)] px-6 py-4 text-base font-medium tracking-[0.04em] text-white uppercase"
        >
          {open ? "Свернуть" : "Развернуть полностью"}
          <Chevron className={open ? "rotate-90" : "-rotate-90"} />
        </button>
      </section>

      <section className="mt-12" aria-labelledby="squad-heading">
        <h2 id="squad-heading" className="text-[1.65rem] font-semibold text-[#20251F]">
          Состав
        </h2>
        <ul className="mt-5 overflow-hidden rounded-[1.35rem] bg-white">
          {team.players.map((player) => (
            <li
              key={player.id}
              className="grid min-h-[4.75rem] grid-cols-[1.5rem_3rem_minmax(0,1fr)_auto] items-center gap-4 border-b border-[#F3F5F3] px-6 last:border-b-0"
            >
              <span className="text-[#8A9188]">{player.number}</span>
              <span className="grid h-12 w-12 place-items-center rounded-full bg-[#E4E7E3] text-[#9AA59C]">
                <PersonIcon />
              </span>
              <div className="min-w-0">
                <p className="font-medium text-[#20251F]">{player.name}</p>
                <p className="text-sm text-[#8A9188]">{player.birthDate}</p>
              </div>
              <p className="text-[#20251F]">{player.position}</p>
            </li>
          ))}
        </ul>
      </section>
    </main>
  );
}

function groupByTournament(matches: TeamMatch[]) {
  const groups = new Map<string, TeamMatch[]>();
  for (const item of matches) {
    const list = groups.get(item.tournament) ?? [];
    list.push(item);
    groups.set(item.tournament, list);
  }
  return [...groups.entries()];
}

function formatScore(match: TeamMatch) {
  if (match.homeScore == null || match.awayScore == null) return "–";
  return `${match.homeScore} - ${match.awayScore}`;
}

function Side({ logo, name }: { logo: string; name: string }) {
  return (
    <span className="flex items-center gap-2">
      <Image src={logo} alt="" width={28} height={28} className="h-7 w-7 object-contain" />
      <span className="font-mono text-sm font-normal tracking-[0.04em] uppercase">{name}</span>
    </span>
  );
}

function Stat({ icon, label, value }: { icon: ReactNode; label: string; value: number }) {
  return (
    <div className="flex items-start gap-2 text-[#20251F]">
      <span className="mt-0.5 text-[var(--Green,#00B956)]">{icon}</span>
      <div>
        <dt className="text-xs tracking-[0.08em] text-[#20251F] uppercase">{label}</dt>
        <dd className="mt-1 text-lg font-medium tabular-nums">{value}</dd>
      </div>
    </div>
  );
}

function Chevron({ className }: { className?: string }) {
  return (
    <svg viewBox="0 0 20 20" className={`h-4 w-4 ${className ?? ""}`} fill="none" aria-hidden="true">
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

function GridIcon() {
  return (
    <svg viewBox="0 0 24 24" className="h-7 w-7" fill="none" aria-hidden="true">
      <rect x="4" y="4" width="16" height="16" rx="2" stroke="currentColor" strokeWidth="1.6" />
      <path d="M4 10h16M10 4v16" stroke="currentColor" strokeWidth="1.6" />
    </svg>
  );
}

function TrophyIcon() {
  return (
    <svg viewBox="0 0 24 24" className="h-7 w-7" fill="none" aria-hidden="true">
      <path
        d="M8 4h8v5a4 4 0 0 1-8 0V4Z"
        stroke="currentColor"
        strokeWidth="1.6"
        strokeLinejoin="round"
      />
      <path d="M8 6H5.5A2.5 2.5 0 0 0 8 10M16 6h2.5A2.5 2.5 0 0 1 16 10M12 13v3M9 20h6" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" />
    </svg>
  );
}

function PodiumIcon() {
  return (
    <svg viewBox="0 0 24 24" className="h-7 w-7" fill="none" aria-hidden="true">
      <path d="M9 10h6v9H9V10Z" stroke="currentColor" strokeWidth="1.6" />
      <path d="M4 14h5v5H4v-5ZM15 13h5v6h-5v-6Z" stroke="currentColor" strokeWidth="1.6" />
      <circle cx="12" cy="6" r="1.6" stroke="currentColor" strokeWidth="1.4" />
    </svg>
  );
}

function PersonIcon() {
  return (
    <svg viewBox="0 0 24 24" className="h-7 w-7" fill="currentColor" aria-hidden="true">
      <circle cx="12" cy="8" r="3.2" />
      <path d="M5.2 19.4c1.3-3.1 3.7-4.6 6.8-4.6s5.5 1.5 6.8 4.6" />
    </svg>
  );
}

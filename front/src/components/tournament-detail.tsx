"use client";

import Image from "next/image";
import Link from "next/link";
import { useState } from "react";
import type { StatCategory, TournamentDetail, TournamentMatch } from "@/lib/tournaments";

const statTabs: { id: StatCategory; label: string }[] = [
  { id: "scorers", label: "Бомбардиры" },
  { id: "assists", label: "Ассистенты" },
  { id: "keepers", label: "Вратари" },
  { id: "cards", label: "Предупреждения" },
];

const previewGroups = 3;
const previewPlayers = 5;

export function TournamentDetail({ tournament }: { tournament: TournamentDetail }) {
  const [tableTab, setTableTab] = useState<"table" | "playoff">("table");
  const [groupBy, setGroupBy] = useState<"date" | "round">("date");
  const [showMatches, setShowMatches] = useState(true);
  const [calendarOpen, setCalendarOpen] = useState(false);
  const [statTab, setStatTab] = useState<StatCategory>("scorers");
  const [statsOpen, setStatsOpen] = useState(false);

  const groups = groupMatches(tournament.matches, groupBy);
  const visibleGroups = calendarOpen ? groups : groups.slice(0, previewGroups);
  const players = tournament.players.filter((item) => item.category === statTab);
  const visiblePlayers = statsOpen ? players : players.slice(0, previewPlayers);

  return (
    <main className="mx-auto w-[75rem] max-w-[calc(100%-2rem)] pt-8 pb-24">
      <div className="flex items-start gap-3">
        <Link
          href="/tournaments"
          aria-label="Все турниры"
          className="mt-0.5 inline-flex h-9 w-9 shrink-0 items-center justify-center rounded-full border border-[#20251F]/15 text-[#20251F]"
        >
          <Chevron className="h-4 w-4" />
        </Link>
        <div>
          <h1 className="text-[1.65rem] font-semibold tracking-tight text-[#20251F]">
            {tournament.name}
          </h1>
          <p className="mt-1 flex flex-wrap gap-x-4 gap-y-1 text-sm text-[#8A9188]">
            <span>{tournament.startDate}</span>
            <span>{tournament.endDate}</span>
            <span>{tournament.formatLabel}</span>
            <span>{tournament.teamsLabel}</span>
            <span>{tournament.status}</span>
          </p>
        </div>
      </div>

      <section className="mt-10" aria-labelledby="standings-heading">
        <h2 id="standings-heading" className="text-[1.35rem] font-semibold text-[#20251F]">
          Турнирная таблица
        </h2>
        <div className="mt-4 inline-flex rounded-2xl bg-white p-1">
          <TabButton active={tableTab === "table"} onClick={() => setTableTab("table")}>
            Таблица
          </TabButton>
          <TabButton active={tableTab === "playoff"} onClick={() => setTableTab("playoff")}>
            Плей-офф
          </TabButton>
        </div>
        {tableTab === "table" ? (
          <div className="mt-3 overflow-x-auto rounded-[1.25rem] bg-white">
            <table className="w-full min-w-[44rem] border-separate border-spacing-0 text-sm text-[#20251F]">
              <thead>
                <tr className="text-[0.68rem] tracking-[0.06em] text-[#8A9188] uppercase">
                  <th className="w-12 px-4 py-3 text-left font-medium">#</th>
                  <th className="px-2 py-3 text-left font-medium">Команда</th>
                  {["Очки", "Матчи", "В", "Н", "П", "ЗМ", "ПМ", "РМ"].map((label) => (
                    <th key={label} className="w-14 px-2 py-3 text-center font-medium">
                      {label}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {tournament.standings.map((row) => (
                  <tr key={row.place}>
                    <td className="border-t border-[#F0F2F0] px-4 py-3">{row.place}</td>
                    <td className="border-t border-[#F0F2F0] px-2 py-3">
                      <Link
                        href={`/teams/${row.slug}`}
                        className="flex items-center gap-2 font-mono text-sm font-normal tracking-[0.04em] uppercase"
                      >
                        <Image
                          src={row.logo}
                          alt=""
                          width={28}
                          height={28}
                          className="h-7 w-7 object-contain"
                        />
                        {row.team}
                      </Link>
                    </td>
                    {[
                      row.points,
                      row.played,
                      row.wins,
                      row.draws,
                      row.losses,
                      row.goalsFor,
                      row.goalsAgainst,
                      row.goalDiff,
                    ].map((value, index) => (
                      <td
                        key={index}
                        className="border-t border-[#F0F2F0] px-2 py-3 text-center tabular-nums"
                      >
                        {value}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="mt-3 rounded-[1.25rem] bg-white px-6 py-16 text-center text-sm text-[#8A9188]">
            Плей-офф ещё не сформирован
          </div>
        )}
      </section>

      <section className="mt-12" aria-labelledby="calendar-heading">
        <h2 id="calendar-heading" className="text-[1.35rem] font-semibold text-[#20251F]">
          Календарь
        </h2>
        <div className="mt-4 flex flex-wrap items-center justify-between gap-3">
          <div className="flex gap-3">
            <FilterButton active={groupBy === "date"} onClick={() => setGroupBy("date")}>
              По датам
            </FilterButton>
            <FilterButton active={groupBy === "round"} onClick={() => setGroupBy("round")}>
              По турам
            </FilterButton>
          </div>
          <label className="flex items-center gap-3 text-sm text-[#20251F]">
            Показать матчи
            <button
              type="button"
              role="switch"
              aria-checked={showMatches}
              onClick={() => setShowMatches((value) => !value)}
              className={`relative h-6 w-11 rounded-full transition-colors ${
                showMatches ? "bg-[var(--Green,#00B956)]" : "bg-[#D5DDD3]"
              }`}
            >
              <span
                className={`absolute top-0.5 h-5 w-5 rounded-full bg-white transition-[left] ${
                  showMatches ? "left-5" : "left-0.5"
                }`}
              />
            </button>
          </label>
        </div>

        {showMatches ? (
          <div className="mt-4 space-y-4">
            {visibleGroups.map(([label, matches]) => (
              <div key={label}>
                <p className="rounded-xl bg-[#E7F0E4] px-4 py-2 text-xs font-medium tracking-[0.04em] text-[#20251F] uppercase">
                  {label}
                </p>
                <ul className="mt-2 space-y-2">
                  {matches.map((item) => (
                    <li key={item.id}>
                      <MatchRow item={item} href={`/tournaments/${tournament.id}/matches/${item.id}`} />
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        ) : null}

        <ExpandButton open={calendarOpen} onClick={() => setCalendarOpen((value) => !value)} />
      </section>

      <section className="mt-12" aria-labelledby="stats-heading">
        <h2 id="stats-heading" className="text-[1.35rem] font-semibold text-[#20251F]">
          Статистика
        </h2>
        <div className="mt-4 flex flex-wrap gap-1 rounded-2xl bg-white p-1">
          {statTabs.map((tab) => (
            <TabButton key={tab.id} active={statTab === tab.id} onClick={() => setStatTab(tab.id)}>
              {tab.label}
            </TabButton>
          ))}
        </div>
        <ul className="mt-3 grid gap-3 sm:grid-cols-2">
          {visiblePlayers.map((item, index) => (
            <li key={item.id} className={index === 0 ? "sm:col-span-2" : ""}>
              <article className="flex items-center gap-3 rounded-[1.15rem] bg-[#E7F0E4] px-4 py-3">
                <span className="w-5 font-semibold text-[#20251F]">{item.rank}</span>
                <span className="grid h-12 w-12 shrink-0 place-items-center rounded-full bg-[#E4E7E3] text-[#9AA59C]">
                  <PersonIcon />
                </span>
                <div className="min-w-0 flex-1">
                  <p className="font-semibold text-[#20251F]">{item.name}</p>
                  <p className="mt-0.5 flex items-center gap-1 text-xs text-[#6E7B72]">
                    <Image src={item.logo} alt="" width={16} height={16} className="h-4 w-4 object-contain" />
                    <span className="font-mono tracking-[0.04em] uppercase">{item.team}</span>
                  </p>
                </div>
                <p className="shrink-0 text-sm text-[#6E7B72]">
                  <span className="text-base font-semibold text-[#20251F]">{item.value}</span> {item.note}
                </p>
              </article>
            </li>
          ))}
        </ul>
        <ExpandButton open={statsOpen} onClick={() => setStatsOpen((value) => !value)} />
      </section>

      <section className="mt-12" aria-labelledby="teams-heading">
        <h2 id="teams-heading" className="text-[1.35rem] font-semibold text-[#20251F]">
          Команды
        </h2>
        <ul className="mt-4 grid grid-cols-4 gap-4">
          {tournament.teams.slice(0, 8).map((team) => (
            <li key={team.id}>
              <Link
                href={`/teams/${team.slug}`}
                className="flex flex-col items-center rounded-[1.25rem] bg-[#E7F0E4] px-4 py-5 text-center"
              >
                <Image src={team.logo} alt="" width={88} height={88} className="h-20 w-20 object-contain" />
                <p className="mt-3 font-mono text-sm font-normal tracking-[0.04em] text-[#20251F] uppercase">
                  {team.name}
                </p>
                <p className="text-sm text-[#8A9188]">{team.city}</p>
              </Link>
            </li>
          ))}
        </ul>
        <a
          href="#top"
          aria-label="Наверх"
          className="mt-8 ml-auto flex h-10 w-10 items-center justify-center rounded-full bg-[var(--Green,#00B956)] text-white"
        >
          <Chevron className="h-4 w-4 rotate-90" />
        </a>
      </section>
    </main>
  );
}

function groupMatches(matches: TournamentMatch[], by: "date" | "round") {
  const groups = new Map<string, TournamentMatch[]>();
  for (const item of matches) {
    const key = by === "date" ? item.dateLabel : item.round;
    const list = groups.get(key) ?? [];
    list.push(item);
    groups.set(key, list);
  }
  return [...groups.entries()];
}

function formatScore(match: TournamentMatch) {
  if (match.homeScore == null || match.awayScore == null) return "–";
  return `${match.homeScore} - ${match.awayScore}`;
}

function MatchRow({ item, href }: { item: TournamentMatch; href?: string }) {
  const className =
    "grid items-center gap-3 rounded-[1.1rem] bg-white px-4 py-3 sm:grid-cols-[9rem_minmax(0,1fr)_4.5rem]";
  const content = (
    <>
      <div>
        <p className="font-medium text-[#20251F]">{item.time}</p>
        <p className="text-xs text-[#8A9188]">{item.venue}</p>
      </div>
      <div className="flex flex-wrap items-center justify-center gap-x-3 gap-y-2 text-[#20251F]">
        <TeamSide logo={item.homeLogo} name={item.homeTeam} />
        <span className="min-w-14 text-center text-lg font-semibold tabular-nums">{formatScore(item)}</span>
        <TeamSide logo={item.awayLogo} name={item.awayTeam} />
      </div>
      <p className="text-sm text-[#8A9188] sm:text-right">{item.round}</p>
    </>
  );
  if (!href) return <div className={className}>{content}</div>;
  return (
    <Link href={href} className={className}>
      {content}
    </Link>
  );
}

function TeamSide({ logo, name }: { logo: string; name: string }) {
  return (
    <span className="flex items-center gap-2">
      <Image src={logo} alt="" width={32} height={32} className="h-8 w-8 object-contain" />
      <span className="font-mono text-sm font-normal tracking-[0.04em] uppercase">{name}</span>
    </span>
  );
}

function TabButton({
  active,
  onClick,
  children,
}: {
  active: boolean;
  onClick: () => void;
  children: string;
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={`rounded-xl px-4 py-2 text-xs font-medium tracking-[0.06em] uppercase ${
        active ? "text-[var(--Green,#00B956)]" : "text-[#8A9188]"
      }`}
    >
      {children}
    </button>
  );
}

function FilterButton({
  active,
  onClick,
  children,
}: {
  active: boolean;
  onClick: () => void;
  children: string;
}) {
  return (
    <button
      type="button"
      aria-pressed={active}
      onClick={onClick}
      className={`inline-flex items-center gap-2 rounded-xl bg-white px-4 py-2 text-sm ${
        active ? "text-[var(--Green,#00B956)]" : "text-[#20251F]"
      }`}
    >
      {children}
      <Chevron className="h-3.5 w-3.5 -rotate-90" />
    </button>
  );
}

function ExpandButton({ open, onClick }: { open: boolean; onClick: () => void }) {
  return (
    <button
      type="button"
      onClick={onClick}
      className="mt-4 flex w-full items-center justify-center gap-2 rounded-full bg-[var(--Green,#00B956)] px-6 py-3 text-sm font-medium tracking-[0.04em] text-white uppercase"
    >
      {open ? "Свернуть" : "Развернуть полностью"}
      <Chevron className={`h-4 w-4 ${open ? "rotate-90" : "-rotate-90"}`} />
    </button>
  );
}

function Chevron({ className }: { className?: string }) {
  return (
    <svg viewBox="0 0 20 20" className={className} fill="none" aria-hidden="true">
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

function PersonIcon() {
  return (
    <svg viewBox="0 0 24 24" className="h-7 w-7" fill="currentColor" aria-hidden="true">
      <circle cx="12" cy="8" r="3.2" />
      <path d="M5.2 19.4c1.3-3.1 3.7-4.6 6.8-4.6s5.5 1.5 6.8 4.6" />
    </svg>
  );
}

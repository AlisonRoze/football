import { tournamentTeams } from "@/lib/teams";

export type StandingRow = {
  place: number;
  team: string;
  slug: string;
  logo: string;
  points: number;
  played: number;
  wins: number;
  draws: number;
  losses: number;
  goalsFor: number;
  goalsAgainst: number;
  goalDiff: number;
};

export type TournamentMatch = {
  id: string;
  dateLabel: string;
  time: string;
  venue: string;
  homeTeam: string;
  awayTeam: string;
  homeLogo: string;
  awayLogo: string;
  homeScore: number | null;
  awayScore: number | null;
  round: string;
};

export type StatCategory = "scorers" | "assists" | "keepers" | "cards";

export type StatPlayer = {
  id: string;
  category: StatCategory;
  rank: number;
  name: string;
  team: string;
  logo: string;
  value: string;
  note: string;
};

export type TournamentTeam = {
  id: string;
  name: string;
  city: string;
  logo: string;
  slug: string;
};

export type SquadPlayer = {
  id: string;
  number: string;
  name: string;
  logo: string;
  goals: number;
};

export type FinalMatch = {
  id: string;
  dateLabel: string;
  time: string;
  venue: string;
  homeTeam: string;
  awayTeam: string;
  homeLogo: string;
  awayLogo: string;
  homeScore: number | null;
  awayScore: number | null;
  league: string;
  round: string;
  homeSquad: SquadPlayer[];
  awaySquad: SquadPlayer[];
};

export type TournamentDetail = {
  id: string;
  name: string;
  startDate: string;
  endDate: string;
  formatLabel: string;
  teamsLabel: string;
  status: string;
  standings: StandingRow[];
  matches: TournamentMatch[];
  players: StatPlayer[];
  teams: TournamentTeam[];
  final?: FinalMatch;
};

export type TournamentCard = {
  id: string;
  tournamentId: string;
  sport: string;
  format: string;
  name: string;
  dates: string;
  teams: string;
  status: string;
};

const fire = "/cmd2.jpg";
const crest = "/cmd1.jpg";

const standingStats = [
  [22, 19, 7, 1, 2, 26, 8],
  [19, 19, 6, 1, 3, 21, 12],
  [17, 19, 5, 2, 3, 18, 14],
  [15, 19, 4, 3, 3, 16, 15],
  [13, 19, 4, 1, 5, 14, 17],
  [11, 19, 3, 2, 5, 12, 18],
  [9, 19, 2, 3, 5, 10, 19],
  [7, 19, 2, 1, 7, 8, 22],
];

function standings(): StandingRow[] {
  return tournamentTeams.map((team, index) => {
    const [points, played, wins, draws, losses, goalsFor, goalsAgainst] = standingStats[index];
    return {
      place: index + 1,
      team: team.name,
      slug: team.slug,
      logo: team.logo,
      points,
      played,
      wins,
      draws,
      losses,
      goalsFor,
      goalsAgainst,
      goalDiff: goalsFor - goalsAgainst,
    };
  });
}

function match(
  id: string,
  dateLabel: string,
  time: string,
  round: string,
  homeIndex: number,
  awayIndex: number,
  homeScore: number | null,
  awayScore: number | null,
): TournamentMatch {
  const home = tournamentTeams[homeIndex];
  const away = tournamentTeams[awayIndex];
  return {
    id,
    dateLabel,
    time,
    venue: "Парк Октября, 48",
    homeTeam: home.name,
    awayTeam: away.name,
    homeLogo: home.logo,
    awayLogo: away.logo,
    homeScore,
    awayScore,
    round,
  };
}

function player(
  category: StatCategory,
  rank: number,
  value: string,
  note: string,
): StatPlayer {
  return {
    id: `${category}-${rank}`,
    category,
    rank,
    name: "Иванов Иван",
    team: "Огонь",
    logo: fire,
    value,
    note,
  };
}

function squad(side: "home" | "away", goals: number[]): SquadPlayer[] {
  const logo = side === "home" ? fire : crest;
  return goals.map((count, index) => ({
    id: `${side}-${index + 1}`,
    number: "3",
    name: "Иванов Иван",
    logo,
    goals: count,
  }));
}

const tournament: TournamentDetail = {
  id: "16-17",
  name: "Турнир 16/17",
  startDate: "10.09.2026",
  endDate: "15.11.2026",
  formatLabel: "турнир 5x5",
  teamsLabel: "10 команд",
  status: "завершен",
  final: {
    id: "m1",
    dateLabel: "14 октября 2026",
    time: "20:30",
    venue: "Краснофлотцев, 48",
    homeTeam: "Огонь",
    awayTeam: "Огонь",
    homeLogo: fire,
    awayLogo: crest,
    homeScore: 3,
    awayScore: 6,
    league: "Лига 1",
    round: "Тур 1",
    homeSquad: squad("home", [1, 1, 2]),
    awaySquad: squad("away", [0, 0, 0]),
  },
  standings: standings(),
  matches: [
    match("m1", "14 октября, среда", "19:00", "1 тур", 0, 1, 4, 3),
    match("m2", "14 октября, среда", "19:30", "2 тур", 2, 3, 4, 3),
    match("m3", "15 октября, среда", "19:00", "1 тур", 4, 5, 4, 3),
    match("m4", "15 октября, среда", "19:30", "2 тур", 6, 7, 4, 3),
    match("m5", "16 октября, среда", "19:00", "1 тур", 0, 2, null, null),
    match("m6", "16 октября, среда", "19:30", "1 тур", 1, 3, null, null),
    match("m7", "17 октября, четверг", "19:00", "3 тур", 5, 6, 2, 1),
    match("m8", "17 октября, четверг", "20:00", "3 тур", 7, 0, 1, 1),
  ],
  players: [
    player("scorers", 1, "27", "(11+2) 26 (5)"),
    player("scorers", 2, "27", "(11+2) 26 (5)"),
    player("scorers", 3, "27", "(11+2) 26 (5)"),
    player("scorers", 4, "27", "(11+2) 26 (5)"),
    player("scorers", 5, "27", "(11+2) 26 (5)"),
    player("scorers", 6, "19", "(8+1) 14 (3)"),
    player("scorers", 7, "16", "(7+0) 11 (2)"),
    player("assists", 1, "14", "(9+5)"),
    player("assists", 2, "11", "(7+4)"),
    player("assists", 3, "9", "(6+3)"),
    player("keepers", 1, "9", "(7 сухих)"),
    player("keepers", 2, "6", "(4 сухих)"),
    player("cards", 1, "5", "(3+2)"),
    player("cards", 2, "4", "(2+2)"),
    player("cards", 3, "3", "(1+2)"),
  ],
  teams: tournamentTeams,
};

export const tournamentCards: TournamentCard[] = Array.from({ length: 6 }, (_, index) => ({
  id: `card-${index + 1}`,
  tournamentId: tournament.id,
  sport: "Мини-футбол",
  format: "6x6",
  name: "Турнир 16/17",
  dates: "28.09.2025 - 30.12.2026",
  teams: "10 команд",
  status: "Прием заявок",
}));

export function getTournament(id: string) {
  return id === tournament.id ? tournament : undefined;
}

function withGoals(players: SquadPlayer[], total: number, logo: string): SquadPlayer[] {
  const counts = players.map(() => 0);
  let left = total;
  let index = 0;
  while (left > 0 && players.length > 0) {
    const add = Math.min(left, index % 3 === 2 ? 2 : 1);
    counts[index % players.length] += add;
    left -= add;
    index += 1;
  }
  return players.map((player, playerIndex) => ({
    ...player,
    logo,
    goals: counts[playerIndex],
  }));
}

export function getMatchProtocol(tournamentId: string, matchId: string) {
  const item = getTournament(tournamentId);
  const listed = item?.matches.find((match) => match.id === matchId);
  if (!item || !listed || !item.final) return undefined;
  const played = listed.homeScore != null && listed.awayScore != null;
  return {
    tournament: item,
    match: {
      ...item.final,
      id: listed.id,
      dateLabel: listed.dateLabel,
      time: listed.time,
      venue: listed.venue,
      homeTeam: listed.homeTeam,
      awayTeam: listed.awayTeam,
      homeLogo: listed.homeLogo,
      awayLogo: listed.awayLogo,
      homeScore: played ? listed.homeScore : null,
      awayScore: played ? listed.awayScore : null,
      round: listed.round,
      homeSquad: withGoals(item.final.homeSquad, played ? listed.homeScore ?? 0 : 0, listed.homeLogo),
      awaySquad: withGoals(item.final.awaySquad, played ? listed.awayScore ?? 0 : 0, listed.awayLogo),
    },
  };
}

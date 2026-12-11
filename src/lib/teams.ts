export type TeamMatch = {
  id: string;
  tournament: string;
  time: string;
  venue: string;
  homeTeam: string;
  awayTeam: string;
  homeLogo: string;
  awayLogo: string;
  homeScore: number | null;
  awayScore: number | null;
  round: string;
  past: boolean;
};

export type TeamPlayer = {
  id: string;
  number: string;
  name: string;
  birthDate: string;
  position: string;
};

export type TeamProfile = {
  id: string;
  name: string;
  cityCaption: string;
  city: string;
  logo: string;
  games: number;
  goals: number;
  tournaments: number;
  wins: number;
  matches: TeamMatch[];
  players: TeamPlayer[];
};

const fire = "/cmd2.jpg";
const crest = "/cmd1.jpg";

const roster = [
  { id: "ogon", name: "Огонь", city: "Екатеринбург", logo: fire, games: 10, goals: 10, tournaments: 10, wins: 10 },
  { id: "vektor", name: "Вектор", city: "Екатеринбург", logo: crest, games: 12, goals: 18, tournaments: 4, wins: 8 },
  { id: "ural", name: "Урал", city: "Екатеринбург", logo: fire, games: 9, goals: 14, tournaments: 3, wins: 6 },
  { id: "fakel", name: "Факел", city: "Екатеринбург", logo: crest, games: 11, goals: 16, tournaments: 5, wins: 7 },
  { id: "smena", name: "Смена", city: "Екатеринбург", logo: fire, games: 8, goals: 9, tournaments: 2, wins: 4 },
  { id: "zarya", name: "Заря", city: "Екатеринбург", logo: crest, games: 14, goals: 21, tournaments: 6, wins: 9 },
  { id: "dinamo", name: "Динамо", city: "Екатеринбург", logo: fire, games: 7, goals: 11, tournaments: 3, wins: 5 },
  { id: "sokol", name: "Сокол", city: "Екатеринбург", logo: crest, games: 13, goals: 15, tournaments: 4, wins: 6 },
];

function profile(index: number): TeamProfile {
  const entry = roster[index];
  const rival = (offset: number) => roster[(index + offset) % roster.length];
  return {
    id: entry.id,
    name: entry.name,
    cityCaption: "Город",
    city: entry.city,
    logo: entry.logo,
    games: entry.games,
    goals: entry.goals,
    tournaments: entry.tournaments,
    wins: entry.wins,
    matches: [
      fixture(entry, rival(1), "tm1", "Турнир 16/17", true, 4, 3),
      fixture(entry, rival(2), "tm2", "Турнир 16/17", true, 4, 3),
      fixture(entry, rival(3), "tm3", "Турнир региона", true, 4, 3),
      fixture(entry, rival(4), "tm4", "Турнир региона", true, 4, 3),
      fixture(entry, rival(5), "tm5", "Кубок города", true, 2, 1),
      fixture(entry, rival(6), "tm6", "Кубок города", true, 1, 0),
      fixture(entry, rival(1), "tm7", "Турнир 16/17", false, null, null),
      fixture(entry, rival(3), "tm8", "Турнир региона", false, null, null),
    ],
    players: Array.from({ length: 6 }, (_, playerIndex) => ({
      id: `${entry.id}-player-${playerIndex + 1}`,
      number: "3",
      name: "Иванов Иван",
      birthDate: "12.04.1998",
      position: "Защитник",
    })),
  };
}

function fixture(
  home: (typeof roster)[number],
  away: (typeof roster)[number],
  id: string,
  tournament: string,
  past: boolean,
  homeScore: number | null,
  awayScore: number | null,
): TeamMatch {
  return {
    id: `${home.id}-${id}`,
    tournament,
    time: "20:30",
    venue: "Краснофлотцев, 48",
    homeTeam: home.name,
    awayTeam: away.name,
    homeLogo: home.logo,
    awayLogo: away.logo,
    homeScore,
    awayScore,
    round: "1 тур",
    past,
  };
}

const teams = roster.map((_, index) => profile(index));

export const tournamentTeams = teams.map((item) => ({
  id: item.id,
  name: item.name,
  city: item.city,
  logo: item.logo,
  slug: item.id,
}));

export function getTeam(id: string) {
  return teams.find((item) => item.id === id);
}

export function listTeamIds() {
  return teams.map((item) => item.id);
}

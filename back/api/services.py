from django.db.models import Q

from .models import Application, Event, EventType, Match, Player, Team


def calculate_score_from_events(match):
    """Считает счёт матча по событиям-голам и автоголам."""
    home = 0
    away = 0
    for event in match.events.all():
        kind = event.type.kind
        if kind == EventType.Kind.GOAL:
            if event.team_id == match.team1_id:
                home += 1
            elif event.team_id == match.team2_id:
                away += 1
        elif kind == EventType.Kind.OWN_GOAL:
            if event.team_id == match.team1_id:
                away += 1
            elif event.team_id == match.team2_id:
                home += 1
    return home, away


def effective_score(match):
    """Итоговый счёт матча: ручная правка важнее счёта по событиям."""
    cached = getattr(match, '_effective_score', None)
    if cached is not None:
        return cached
    home, away = calculate_score_from_events(match)
    if match.score_override_home is not None:
        home = match.score_override_home
    if match.score_override_away is not None:
        away = match.score_override_away
    match._effective_score = (home, away)
    return home, away


def is_score_overridden(match):
    return match.score_override_home is not None or match.score_override_away is not None


def _empty_standing_row(team):
    return {
        'team_id': team.id,
        'team': team.name,
        'city': team.city,
        'logo': team.logo.url if team.logo else None,
        'points': 0,
        'played': 0,
        'wins': 0,
        'draws': 0,
        'losses': 0,
        'goals_for': 0,
        'goals_against': 0,
        'goal_diff': 0,
    }


def tournament_standings(tournament):
    """Турнирная таблица: 3 очка за победу, 1 за ничью, 0 за поражение."""
    rows = {}
    approved = Team.objects.filter(
        applications__tournament=tournament,
        applications__status=Application.Status.APPROVED,
    ).distinct()
    for team in approved:
        rows[team.id] = _empty_standing_row(team)

    matches = (
        Match.objects.filter(tournament=tournament, status=Match.Status.FINISHED)
        .select_related('team1', 'team2')
        .prefetch_related('events__type')
    )
    for match in matches:
        home, away = effective_score(match)
        for team, scored, conceded in (
            (match.team1, home, away),
            (match.team2, away, home),
        ):
            row = rows.get(team.id)
            if row is None:
                row = _empty_standing_row(team)
                rows[team.id] = row
            row['played'] += 1
            row['goals_for'] += scored
            row['goals_against'] += conceded
            if scored > conceded:
                row['wins'] += 1
                row['points'] += 3
            elif scored == conceded:
                row['draws'] += 1
                row['points'] += 1
            else:
                row['losses'] += 1

    table = list(rows.values())
    for row in table:
        row['goal_diff'] = row['goals_for'] - row['goals_against']
    table.sort(key=lambda r: (-r['points'], -r['goal_diff'], -r['goals_for'], r['team']))
    for index, row in enumerate(table, start=1):
        row['place'] = index
    return table


def _player_name(player):
    return f'{player.last_name} {player.first_name}'.strip()


def tournament_stats(tournament):
    """Бомбардиры, ассистенты, вратари (сухие матчи) и карточки по протоколам."""
    stats = {}

    def ensure(player):
        data = stats.get(player.id)
        if data is None:
            data = {
                'player_id': player.id,
                'name': _player_name(player),
                'number': player.number,
                'team_id': player.team_id,
                'team': player.team.name,
                'goals': 0,
                'assists': 0,
                'yellow_cards': 0,
                'red_cards': 0,
            }
            stats[player.id] = data
        return data

    events = (
        Event.objects.filter(match__tournament=tournament)
        .select_related('type', 'player__team', 'team')
    )
    for event in events:
        data = ensure(event.player)
        kind = event.type.kind
        if kind == EventType.Kind.GOAL:
            data['goals'] += 1
        elif kind == EventType.Kind.ASSIST:
            data['assists'] += 1
        elif kind == EventType.Kind.YELLOW_CARD:
            data['yellow_cards'] += 1
        elif kind == EventType.Kind.RED_CARD:
            data['red_cards'] += 1

    scorers = sorted(
        (d for d in stats.values() if d['goals'] > 0),
        key=lambda d: (-d['goals'], d['name']),
    )
    scorers = [{'rank': i, **d} for i, d in enumerate(scorers, start=1)]

    assists = sorted(
        (d for d in stats.values() if d['assists'] > 0),
        key=lambda d: (-d['assists'], d['name']),
    )
    assists = [{'rank': i, **d} for i, d in enumerate(assists, start=1)]

    cards = []
    for d in stats.values():
        total = d['yellow_cards'] + d['red_cards']
        if total > 0:
            cards.append({**d, 'total': total})
    cards.sort(key=lambda d: (-d['total'], -d['red_cards'], d['name']))
    cards = [{'rank': i, **d} for i, d in enumerate(cards, start=1)]

    # Вратари: считаем сухие матчи команд, за которые они заявлены.
    finished_matches = (
        Match.objects.filter(tournament=tournament, status=Match.Status.FINISHED)
        .select_related('team1', 'team2')
        .prefetch_related('events__type')
    )
    conceded_by_team = {}
    for match in finished_matches:
        home, away = effective_score(match)
        conceded_by_team.setdefault(match.team1_id, []).append(away)
        conceded_by_team.setdefault(match.team2_id, []).append(home)

    team_ids = set(conceded_by_team) | set(
        Application.objects.filter(
            tournament=tournament,
            status=Application.Status.APPROVED,
        ).values_list('team_id', flat=True)
    )
    keepers = Player.objects.filter(
        team_id__in=team_ids,
        position=Player.Position.GOALKEEPER,
    ).select_related('team')
    keeper_rows = []
    for player in keepers:
        conceded = conceded_by_team.get(player.team_id, [])
        keeper_rows.append({
            'player_id': player.id,
            'name': _player_name(player),
            'number': player.number,
            'team_id': player.team_id,
            'team': player.team.name,
            'matches': len(conceded),
            'clean_sheets': sum(1 for value in conceded if value == 0),
        })
    keeper_rows.sort(key=lambda d: (-d['clean_sheets'], -d['matches'], d['name']))
    keepers_data = [{'rank': i, **d} for i, d in enumerate(keeper_rows, start=1)]

    return {
        'scorers': scorers,
        'assists': assists,
        'keepers': keepers_data,
        'cards': cards,
    }


def team_stats(team):
    """Сводка команды по завершённым матчам и участиям в турнирах."""
    result = {
        'games': 0,
        'wins': 0,
        'draws': 0,
        'losses': 0,
        'goals': 0,
        'tournaments': Application.objects.filter(
            team=team,
            status=Application.Status.APPROVED,
        ).count(),
    }
    matches = (
        Match.objects.filter(Q(team1=team) | Q(team2=team), status=Match.Status.FINISHED)
        .select_related('team1', 'team2')
        .prefetch_related('events__type')
    )
    for match in matches:
        home, away = effective_score(match)
        scored, conceded = (home, away) if match.team1_id == team.id else (away, home)
        result['games'] += 1
        result['goals'] += scored
        if scored > conceded:
            result['wins'] += 1
        elif scored == conceded:
            result['draws'] += 1
        else:
            result['losses'] += 1
    return result

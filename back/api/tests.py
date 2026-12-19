from django.test import TestCase
from rest_framework.test import APIClient

from .models import Application, EventType, Role, TournamentFormat, User


class BaseAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.organizer = self._user('organizer@test.ru', Role.Code.ORGANIZER)
        self.rep1 = self._user('rep1@test.ru', Role.Code.TEAM_REP)
        self.rep2 = self._user('rep2@test.ru', Role.Code.TEAM_REP)
        self.referee = self._user('referee@test.ru', Role.Code.REFEREE)
        self.fan = self._user('fan@test.ru', Role.Code.FAN)
        self.format = TournamentFormat.objects.create(name='5x5')

    def _user(self, email, role_code):
        role = Role.objects.get(code=role_code)
        return User.objects.create_user(email=email, password='pass12345', role=role)

    def auth(self, user):
        self.client.force_authenticate(user=user)

    def logout(self):
        self.client.force_authenticate(user=None)


class AuthTests(BaseAPITest):
    def test_login_and_me(self):
        response = self.client.post('/api/auth/login/', {'email': 'fan@test.ru', 'password': 'pass12345'}, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
        self.assertEqual(response.data['user']['email'], 'fan@test.ru')

        token = response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        me = self.client.get('/api/auth/me/')
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.data['role']['code'], 'fan')

    def test_blocked_user_cannot_login(self):
        self.fan.is_blocked = True
        self.fan.save()
        response = self.client.post('/api/auth/login/', {'email': 'fan@test.ru', 'password': 'pass12345'}, format='json')
        self.assertEqual(response.status_code, 401)


class TeamAndPlayerTests(BaseAPITest):
    def test_team_and_player_lifecycle(self):
        self.auth(self.rep1)
        team = self.client.post('/api/teams/', {'name': 'Огонь', 'city': 'Екатеринбург', 'motto': 'Вперёд'}, format='json')
        self.assertEqual(team.status_code, 201)
        team_id = team.data['id']

        player = self.client.post('/api/players/', {
            'team_id': team_id, 'first_name': 'Иван', 'last_name': 'Иванов',
            'number': 7, 'position': 'forward',
        }, format='json')
        self.assertEqual(player.status_code, 201)

        duplicate = self.client.post('/api/players/', {
            'team_id': team_id, 'first_name': 'Пётр', 'last_name': 'Петров',
            'number': 7, 'position': 'defender',
        }, format='json')
        self.assertEqual(duplicate.status_code, 400)

        self.auth(self.rep2)
        foreign = self.client.post('/api/players/', {
            'team_id': team_id, 'first_name': 'Чужой', 'last_name': 'Игрок',
            'number': 9, 'position': 'forward',
        }, format='json')
        self.assertEqual(foreign.status_code, 403)
        update_team = self.client.patch(f'/api/teams/{team_id}/', {'name': 'Чужая'}, format='json')
        self.assertEqual(update_team.status_code, 403)

        self.auth(self.rep1)
        publish = self.client.patch(f'/api/teams/{team_id}/', {'squad_published': True}, format='json')
        self.assertEqual(publish.status_code, 200)
        self.assertTrue(publish.data['squad_published'])

        self.logout()
        detail = self.client.get(f'/api/teams/{team_id}/')
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(len(detail.data['players']), 1)
        self.assertEqual(detail.data['stats']['games'], 0)

    def test_fan_cannot_create_team(self):
        self.auth(self.fan)
        response = self.client.post('/api/teams/', {'name': 'Нельзя'}, format='json')
        self.assertEqual(response.status_code, 403)


class TournamentAndApplicationTests(BaseAPITest):
    def _create_tournament(self, max_teams=2):
        self.auth(self.organizer)
        response = self.client.post('/api/tournaments/', {
            'format': self.format.id, 'name': 'Кубок города',
            'start_date': '2026-09-01', 'end_date': '2026-10-01',
            'max_teams': max_teams, 'status': 'accepting',
        }, format='json')
        self.assertEqual(response.status_code, 201)
        return response.data['id']

    def _create_team(self, rep, name):
        self.auth(rep)
        response = self.client.post('/api/teams/', {'name': name, 'city': 'Екатеринбург'}, format='json')
        self.assertEqual(response.status_code, 201)
        return response.data['id']

    def test_application_flow_and_limit(self):
        tournament_id = self._create_tournament(max_teams=2)
        team1 = self._create_team(self.rep1, 'Огонь')
        team2 = self._create_team(self.rep2, 'Вектор')
        rep3 = self._user('rep3@test.ru', Role.Code.TEAM_REP)
        team3 = self._create_team(rep3, 'Урал')

        self.auth(self.rep1)
        app1 = self.client.post('/api/applications/', {'tournament': tournament_id, 'team': team1}, format='json')
        self.assertEqual(app1.status_code, 201)
        app1_id = app1.data['id']

        duplicate = self.client.post('/api/applications/', {'tournament': tournament_id, 'team': team1}, format='json')
        self.assertEqual(duplicate.status_code, 400)

        foreign_team = self.client.post('/api/applications/', {'tournament': tournament_id, 'team': team2}, format='json')
        self.assertEqual(foreign_team.status_code, 400)

        self.auth(self.rep2)
        app2 = self.client.post('/api/applications/', {'tournament': tournament_id, 'team': team2}, format='json')
        self.assertEqual(app2.status_code, 201)
        app2_id = app2.data['id']

        self.auth(rep3)
        app3 = self.client.post('/api/applications/', {'tournament': tournament_id, 'team': team3}, format='json')
        self.assertEqual(app3.status_code, 201)
        app3_id = app3.data['id']

        # Представитель не может менять статус и удалять заявку
        self.auth(self.rep1)
        self.assertEqual(self.client.patch(f'/api/applications/{app1_id}/', {'status': 'approved'}, format='json').status_code, 403)
        self.assertEqual(self.client.delete(f'/api/applications/{app1_id}/').status_code, 405)

        # Организатор одобряет две заявки, третья упирается в лимит max_teams=2
        self.auth(self.organizer)
        approve1 = self.client.patch(f'/api/applications/{app1_id}/', {'status': 'approved'}, format='json')
        self.assertEqual(approve1.status_code, 200)
        approve2 = self.client.patch(f'/api/applications/{app2_id}/', {'status': 'approved'}, format='json')
        self.assertEqual(approve2.status_code, 200)
        approve3 = self.client.patch(f'/api/applications/{app3_id}/', {'status': 'approved'}, format='json')
        self.assertEqual(approve3.status_code, 400)
        reject3 = self.client.patch(f'/api/applications/{app3_id}/', {'status': 'rejected'}, format='json')
        self.assertEqual(reject3.status_code, 200)
        self.assertEqual(Application.objects.get(pk=app3_id).status, 'rejected')

        # В списке организатора все заявки турнира, у представителя — только свои
        self.assertEqual(len(self.client.get('/api/applications/').data), 3)
        self.auth(self.rep2)
        self.assertEqual(len(self.client.get('/api/applications/').data), 1)

        # Закрытый турнир не принимает заявки
        self.auth(self.organizer)
        self.client.patch(f'/api/tournaments/{tournament_id}/', {'status': 'ongoing'}, format='json')
        team4 = self._create_team(self._user('rep4@test.ru', Role.Code.TEAM_REP), 'Факел')
        self.auth(User.objects.get(email='rep4@test.ru'))
        closed = self.client.post('/api/applications/', {'tournament': tournament_id, 'team': team4}, format='json')
        self.assertEqual(closed.status_code, 400)

    def test_only_organizer_creates_tournament(self):
        self.auth(self.rep1)
        response = self.client.post('/api/tournaments/', {
            'format': self.format.id, 'name': 'Чужой', 'start_date': '2026-09-01',
            'end_date': '2026-10-01', 'max_teams': 4,
        }, format='json')
        self.assertEqual(response.status_code, 403)


class MatchAndProtocolTests(BaseAPITest):
    def setUp(self):
        super().setUp()
        self.auth(self.organizer)
        self.tournament_id = self.client.post('/api/tournaments/', {
            'format': self.format.id, 'name': 'Лига', 'start_date': '2026-09-01',
            'end_date': '2026-10-01', 'max_teams': 4, 'status': 'accepting',
        }, format='json').data['id']

        self.team1_id, self.players1 = self._team_with_players(self.rep1, 'Огонь')
        self.team2_id, self.players2 = self._team_with_players(self.rep2, 'Вектор')

        for rep, team_id in ((self.rep1, self.team1_id), (self.rep2, self.team2_id)):
            self.auth(rep)
            self.client.post('/api/applications/', {'tournament': self.tournament_id, 'team': team_id}, format='json')
        self.auth(self.organizer)
        for app in Application.objects.filter(tournament_id=self.tournament_id):
            self.client.patch(f'/api/applications/{app.id}/', {'status': 'approved'}, format='json')

        self.auth(self.organizer)
        response = self.client.post('/api/matches/', {
            'tournament': self.tournament_id, 'referee': self.referee.id,
            'team1': self.team1_id, 'team2': self.team2_id,
            'name': 'Огонь — Вектор', 'datetime': '2026-09-10T19:00:00Z',
            'venue': 'Стадион', 'round': '1 тур',
        }, format='json')
        self.assertEqual(response.status_code, 201)
        self.match_id = response.data['id']

    def _team_with_players(self, rep, name):
        self.auth(rep)
        team_id = self.client.post('/api/teams/', {'name': name, 'city': 'Екатеринбург'}, format='json').data['id']
        players = {}
        for number, position in ((1, 'goalkeeper'), (10, 'forward')):
            p = self.client.post('/api/players/', {
                'team_id': team_id, 'first_name': f'{name}{number}', 'last_name': 'Игрок',
                'number': number, 'position': position,
            }, format='json')
            players[position] = p.data['id']
        return team_id, players

    def _event(self, event_type_id, player_id, minute, team_id=None):
        data = {'match': self.match_id, 'type_id': event_type_id, 'player_id': player_id, 'minute': minute}
        if team_id:
            data['team_id'] = team_id
        return self.client.post('/api/events/', data, format='json')

    def test_full_protocol_flow(self):
        goal = EventType.objects.get(kind='goal')
        own_goal = EventType.objects.get(kind='own_goal')
        assist = EventType.objects.get(kind='assist')
        yellow = EventType.objects.get(kind='yellow_card')

        # Организатор не может вносить события
        self.auth(self.organizer)
        self.assertEqual(self._event(goal.id, self.players1['forward'], 10).status_code, 403)

        # Судья вносит события: гол, автогол соперника, гол соперника
        self.auth(self.referee)
        self.assertEqual(self._event(goal.id, self.players1['forward'], 10).status_code, 201)
        self.assertEqual(self._event(own_goal.id, self.players2['forward'], 20).status_code, 201)
        self.assertEqual(self._event(goal.id, self.players2['forward'], 30).status_code, 201)
        self.assertEqual(self._event(assist.id, self.players1['forward'], 10).status_code, 201)
        self.assertEqual(self._event(yellow.id, self.players2['forward'], 40).status_code, 201)

        detail = self.client.get(f'/api/matches/{self.match_id}/')
        self.assertEqual(detail.data['home_score'], 2)
        self.assertEqual(detail.data['away_score'], 1)
        self.assertEqual(len(detail.data['events']), 5)
        self.assertEqual(detail.data['round'], '1 тур')
        self.assertFalse(detail.data['score_overridden'])

        # Судья видит матч в своём кабинете, болельщик — в общем списке
        my_matches = self.client.get('/api/matches/my/')
        self.assertEqual(my_matches.status_code, 200)
        self.assertEqual(len(my_matches.data), 1)

        # Завершение матча судьёй
        finish = self.client.post(f'/api/matches/{self.match_id}/finish/')
        self.assertEqual(finish.status_code, 200)
        self.assertEqual(finish.data['status'], 'finished')
        self.assertEqual(self.client.post(f'/api/matches/{self.match_id}/finish/').status_code, 400)

        # Судья может править события после завершения
        late_goal = self._event(goal.id, self.players1['forward'], 80)
        self.assertEqual(late_goal.status_code, 201)
        detail = self.client.get(f'/api/matches/{self.match_id}/')
        self.assertEqual(detail.data['home_score'], 3)

        # Ручная правка счёта и сброс
        manual = self.client.patch(f'/api/matches/{self.match_id}/score/', {'home_score': 5, 'away_score': 0}, format='json')
        self.assertEqual(manual.status_code, 200)
        self.assertEqual(manual.data['home_score'], 5)
        self.assertTrue(manual.data['score_overridden'])
        reset = self.client.patch(f'/api/matches/{self.match_id}/score/', {'home_score': None, 'away_score': None}, format='json')
        self.assertEqual(reset.data['home_score'], 3)
        self.assertEqual(reset.data['away_score'], 1)
        self.assertFalse(reset.data['score_overridden'])

        # Организатор меняет судью и сетку
        self.auth(self.organizer)
        other_referee = self._user('ref2@test.ru', Role.Code.REFEREE)
        update = self.client.patch(f'/api/matches/{self.match_id}/', {'referee': other_referee.id}, format='json')
        self.assertEqual(update.status_code, 200)
        self.assertEqual(update.data['referee'], other_referee.id)

        # Таблица
        self.logout()
        standings = self.client.get(f'/api/tournaments/{self.tournament_id}/standings/')
        self.assertEqual(standings.status_code, 200)
        self.assertEqual(standings.data[0]['team'], 'Огонь')
        self.assertEqual(standings.data[0]['points'], 3)
        self.assertEqual(standings.data[0]['goals_for'], 3)
        self.assertEqual(standings.data[0]['goals_against'], 1)
        self.assertEqual(standings.data[0]['place'], 1)
        self.assertEqual(standings.data[1]['team'], 'Вектор')
        self.assertEqual(standings.data[1]['points'], 0)

        # Статистика
        stats = self.client.get(f'/api/tournaments/{self.tournament_id}/stats/')
        self.assertEqual(stats.status_code, 200)
        scorers = {row['name']: row['goals'] for row in stats.data['scorers']}
        self.assertEqual(scorers['Игрок Огонь10'], 2)
        self.assertEqual(scorers['Игрок Вектор10'], 1)
        assists = {row['name']: row['assists'] for row in stats.data['assists']}
        self.assertEqual(assists['Игрок Огонь10'], 1)
        cards = {row['name']: row['yellow_cards'] for row in stats.data['cards']}
        self.assertEqual(cards['Игрок Вектор10'], 1)
        self.assertEqual(len(stats.data['keepers']), 2)

        # Детали турнира и команды
        tournament = self.client.get(f'/api/tournaments/{self.tournament_id}/')
        self.assertEqual(tournament.status_code, 200)
        self.assertEqual(len(tournament.data['teams']), 2)
        self.assertEqual(len(tournament.data['standings']), 2)
        self.assertEqual(len(tournament.data['matches']), 1)
        self.assertEqual(tournament.data['teams_count'], 2)

        team = self.client.get(f'/api/teams/{self.team1_id}/')
        self.assertEqual(team.data['stats']['games'], 1)
        self.assertEqual(team.data['stats']['wins'], 1)
        self.assertEqual(team.data['stats']['goals'], 3)
        self.assertEqual(len(team.data['matches']), 1)

        # Общий список матчей видят все, кабинет судьи — только свои
        self.logout()
        self.assertEqual(len(self.client.get('/api/matches/').data), 1)
        self.assertEqual(self.client.get('/api/matches/my/').status_code, 401)

        # После переназначения матч виден новому судье в его кабинете, прежнему — нет
        self.auth(other_referee)
        self.assertEqual(len(self.client.get('/api/matches/my/').data), 1)
        self.assertEqual(len(self.client.get('/api/matches/').data), 1)
        self.auth(self.referee)
        self.assertEqual(len(self.client.get('/api/matches/my/').data), 0)

    def test_only_tournament_organizer_manages_matches(self):
        other_organizer = self._user('org2@test.ru', Role.Code.ORGANIZER)
        self.auth(other_organizer)
        response = self.client.post('/api/matches/', {
            'tournament': self.tournament_id, 'referee': self.referee.id,
            'team1': self.team1_id, 'team2': self.team2_id,
            'name': 'Чужой матч', 'datetime': '2026-09-11T19:00:00Z',
            'venue': 'Стадион',
        }, format='json')
        self.assertEqual(response.status_code, 403)
        self.assertEqual(self.client.patch(f'/api/matches/{self.match_id}/', {'venue': 'X'}, format='json').status_code, 403)
        self.assertEqual(self.client.delete(f'/api/matches/{self.match_id}/').status_code, 403)


class ContentTests(BaseAPITest):
    def test_news_public_list(self):
        from django.utils import timezone
        from .models import News

        News.objects.create(title='Опубликованная', content='Текст', published_at=timezone.now())
        News.objects.create(title='Черновик', content='Текст', is_published=False, published_at=timezone.now())
        response = self.client.get('/api/news/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['title'], 'Опубликованная')

    def test_event_types_seeded_and_admin_can_add(self):
        response = self.client.get('/api/event-types/')
        self.assertEqual(response.status_code, 200)
        kinds = {row['kind'] for row in response.data}
        self.assertTrue({'goal', 'own_goal', 'assist', 'yellow_card', 'red_card', 'substitution'} <= kinds)

        self.auth(self.referee)
        self.assertEqual(self.client.post('/api/event-types/', {'name': 'Своя', 'kind': 'other'}, format='json').status_code, 403)

        admin = User.objects.create_superuser(email='admin@test.ru', password='pass12345')
        self.auth(admin)
        created = self.client.post('/api/event-types/', {'name': 'Своя', 'kind': 'other'}, format='json')
        self.assertEqual(created.status_code, 201)

    def test_admin_pages_open(self):
        admin = User.objects.create_superuser(email='admin@test.ru', password='pass12345')
        self.client.force_login(admin)
        for url in ('/admin/', '/admin/api/user/add/', '/admin/api/news/add/'):
            self.assertEqual(self.client.get(url).status_code, 200, url)


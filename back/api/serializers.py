from django.db.models import Q
from rest_framework import serializers

from .models import (
    Application,
    Event,
    EventType,
    Match,
    News,
    Player,
    Role,
    Team,
    Tournament,
    TournamentFormat,
    User,
)
from .services import effective_score, is_score_overridden, team_stats


class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ('id', 'code', 'name')


class UserMiniSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'email', 'first_name', 'last_name')


class UserSerializer(serializers.ModelSerializer):
    role = RoleSerializer(read_only=True)

    class Meta:
        model = User
        fields = ('id', 'email', 'role', 'first_name', 'last_name', 'birth_date', 'photo', 'created_at')
        read_only_fields = ('id', 'email', 'role', 'created_at')


class TournamentFormatSerializer(serializers.ModelSerializer):
    class Meta:
        model = TournamentFormat
        fields = ('id', 'name')


class TournamentMiniSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tournament
        fields = ('id', 'name', 'status')


class TeamMiniSerializer(serializers.ModelSerializer):
    class Meta:
        model = Team
        fields = ('id', 'name', 'city', 'logo')


class TeamListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Team
        fields = ('id', 'name', 'city', 'motto', 'logo', 'squad_published', 'created_at')


class TeamWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Team
        fields = ('id', 'name', 'city', 'motto', 'logo', 'squad_published')
        read_only_fields = ('id',)


class PlayerMiniSerializer(serializers.ModelSerializer):
    class Meta:
        model = Player
        fields = ('id', 'first_name', 'last_name', 'number', 'position')


class PlayerSerializer(serializers.ModelSerializer):
    team = TeamMiniSerializer(read_only=True)
    team_id = serializers.PrimaryKeyRelatedField(
        queryset=Team.objects.select_related('captain'),
        source='team',
        write_only=True,
        required=False,
    )

    class Meta:
        model = Player
        fields = (
            'id', 'team', 'team_id', 'first_name', 'last_name',
            'birth_date', 'number', 'position', 'photo',
        )

    def validate(self, attrs):
        instance = self.instance
        team = attrs.get('team', getattr(instance, 'team', None))
        number = attrs.get('number', getattr(instance, 'number', None))
        if team is None:
            raise serializers.ValidationError({'team_id': 'Не указана команда'})
        if number is not None:
            qs = Player.objects.filter(team=team, number=number)
            if instance is not None:
                qs = qs.exclude(pk=instance.pk)
            if qs.exists():
                raise serializers.ValidationError({'number': 'Игрок с таким номером уже есть в команде'})
        return attrs


class TeamDetailSerializer(TeamListSerializer):
    captain = UserMiniSerializer(read_only=True)
    stats = serializers.SerializerMethodField()
    players = PlayerSerializer(many=True, read_only=True)
    matches = serializers.SerializerMethodField()

    class Meta(TeamListSerializer.Meta):
        fields = TeamListSerializer.Meta.fields + ('captain', 'stats', 'players', 'matches')

    def get_stats(self, obj) -> dict:
        return team_stats(obj)

    def get_matches(self, obj) -> list:
        qs = (
            Match.objects.filter(Q(team1=obj) | Q(team2=obj))
            .select_related('tournament', 'referee', 'team1', 'team2')
            .prefetch_related('events__type')
            .order_by('datetime')
        )
        return MatchListSerializer(qs, many=True, context=self.context).data


class EventTypeSerializer(serializers.ModelSerializer):
    kind_display = serializers.CharField(source='get_kind_display', read_only=True)

    class Meta:
        model = EventType
        fields = ('id', 'name', 'kind', 'kind_display')


class EventSerializer(serializers.ModelSerializer):
    type = EventTypeSerializer(read_only=True)
    type_id = serializers.PrimaryKeyRelatedField(
        queryset=EventType.objects.all(),
        source='type',
        write_only=True,
    )
    player = PlayerMiniSerializer(read_only=True)
    player_id = serializers.PrimaryKeyRelatedField(
        queryset=Player.objects.select_related('team'),
        source='player',
        write_only=True,
    )
    team = TeamMiniSerializer(read_only=True)
    team_id = serializers.PrimaryKeyRelatedField(
        queryset=Team.objects.all(),
        source='team',
        write_only=True,
        required=False,
    )
    match = serializers.PrimaryKeyRelatedField(queryset=Match.objects.all())

    class Meta:
        model = Event
        fields = ('id', 'match', 'type', 'type_id', 'minute', 'player', 'player_id', 'team', 'team_id')

    def validate_minute(self, value):
        if value > 150:
            raise serializers.ValidationError('Минута события не может быть больше 150')
        return value

    def validate(self, attrs):
        instance = self.instance
        match = attrs.get('match', getattr(instance, 'match', None))
        player = attrs.get('player', getattr(instance, 'player', None))
        team_given = 'team' in attrs and attrs['team'] is not None

        if instance is not None and 'match' in attrs and attrs['match'] != instance.match:
            raise serializers.ValidationError({'match': 'Нельзя перенести событие в другой матч'})

        if player is not None and match is not None:
            if player.team_id not in (match.team1_id, match.team2_id):
                raise serializers.ValidationError({
                    'player_id': 'Игрок не заявлен ни за одну из команд этого матча',
                })
            if team_given and attrs['team'].id != player.team_id:
                raise serializers.ValidationError({
                    'team_id': 'Команда должна совпадать с командой игрока',
                })
            attrs['team'] = player.team
        elif player is not None and not team_given:
            attrs['team'] = player.team
        return attrs


class MatchListSerializer(serializers.ModelSerializer):
    tournament = TournamentMiniSerializer(read_only=True)
    referee = UserMiniSerializer(read_only=True)
    team1 = TeamMiniSerializer(read_only=True)
    team2 = TeamMiniSerializer(read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    home_score = serializers.SerializerMethodField()
    away_score = serializers.SerializerMethodField()
    score_overridden = serializers.SerializerMethodField()

    class Meta:
        model = Match
        fields = (
            'id', 'tournament', 'name', 'round', 'datetime', 'venue',
            'status', 'status_display', 'referee', 'team1', 'team2',
            'home_score', 'away_score', 'score_overridden',
        )

    def get_home_score(self, obj) -> int:
        return effective_score(obj)[0]

    def get_away_score(self, obj) -> int:
        return effective_score(obj)[1]

    def get_score_overridden(self, obj) -> bool:
        return is_score_overridden(obj)


class MatchDetailSerializer(MatchListSerializer):
    events = EventSerializer(many=True, read_only=True)

    class Meta(MatchListSerializer.Meta):
        fields = MatchListSerializer.Meta.fields + ('events',)


class MatchWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Match
        fields = ('id', 'tournament', 'referee', 'team1', 'team2', 'name', 'datetime', 'venue', 'round')
        read_only_fields = ('id',)

    def validate_referee(self, value):
        if not value.is_superuser and value.role.code != Role.Code.REFEREE:
            raise serializers.ValidationError('Пользователь не имеет роли судьи')
        return value

    def validate(self, attrs):
        instance = self.instance
        tournament = attrs.get('tournament', getattr(instance, 'tournament', None))
        team1 = attrs.get('team1', getattr(instance, 'team1', None))
        team2 = attrs.get('team2', getattr(instance, 'team2', None))

        if instance is not None and 'tournament' in attrs and attrs['tournament'] != instance.tournament:
            raise serializers.ValidationError({'tournament': 'Нельзя перенести матч в другой турнир'})
        if team1 is not None and team2 is not None and team1.id == team2.id:
            raise serializers.ValidationError('Команды в матче должны быть разными')
        for team in (team1, team2):
            if team is None or tournament is None:
                continue
            approved = Application.objects.filter(
                tournament=tournament,
                team=team,
                status=Application.Status.APPROVED,
            ).exists()
            if not approved:
                raise serializers.ValidationError({
                    'teams': f'Команда «{team.name}» не одобрена в этом турнире',
                })
        return attrs


class ScoreSerializer(serializers.Serializer):
    """Ручная правка счёта. null сбрасывает правку и возвращает счёт по событиям."""
    home_score = serializers.IntegerField(min_value=0, allow_null=True)
    away_score = serializers.IntegerField(min_value=0, allow_null=True)


class ApplicationSerializer(serializers.ModelSerializer):
    tournament = TournamentMiniSerializer(read_only=True)
    team = TeamMiniSerializer(read_only=True)
    user = UserMiniSerializer(read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Application
        fields = ('id', 'tournament', 'team', 'user', 'status', 'status_display', 'created_at')


class ApplicationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Application
        fields = ('id', 'tournament', 'team')
        read_only_fields = ('id',)
        validators = []

    def validate(self, attrs):
        request = self.context['request']
        team = attrs['team']
        tournament = attrs['tournament']
        if not (request.user.is_superuser or team.captain_id == request.user.id):
            raise serializers.ValidationError({'team': 'Заявку можно подать только от своей команды'})
        if tournament.status != Tournament.Status.ACCEPTING:
            raise serializers.ValidationError({'tournament': 'Приём заявок по этому турниру закрыт'})
        if Application.objects.filter(tournament=tournament, team=team).exists():
            raise serializers.ValidationError('Заявка от этой команды на этот турнир уже существует')
        return attrs


class ApplicationStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Application
        fields = ('status',)

    def validate_status(self, value):
        if (
            value == Application.Status.APPROVED
            and self.instance.status != Application.Status.APPROVED
        ):
            approved = Application.objects.filter(
                tournament=self.instance.tournament,
                status=Application.Status.APPROVED,
            ).count()
            if approved >= self.instance.tournament.max_teams:
                raise serializers.ValidationError('Достигнут лимит команд в турнире')
        return value


class TournamentListSerializer(serializers.ModelSerializer):
    format = TournamentFormatSerializer(read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    teams_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Tournament
        fields = (
            'id', 'name', 'format', 'start_date', 'end_date',
            'max_teams', 'status', 'status_display', 'teams_count',
        )


class TournamentDetailSerializer(TournamentListSerializer):
    organizer = UserMiniSerializer(read_only=True)
    teams = serializers.SerializerMethodField()
    standings = serializers.SerializerMethodField()
    matches = serializers.SerializerMethodField()

    class Meta(TournamentListSerializer.Meta):
        fields = TournamentListSerializer.Meta.fields + ('organizer', 'teams', 'standings', 'matches')

    def get_teams(self, obj) -> list:
        teams = (
            Team.objects.filter(
                applications__tournament=obj,
                applications__status=Application.Status.APPROVED,
            )
            .distinct()
            .order_by('name')
        )
        return TeamMiniSerializer(teams, many=True, context=self.context).data

    def get_standings(self, obj) -> list:
        from .services import tournament_standings

        rows = tournament_standings(obj)
        request = self.context.get('request')
        if request is not None:
            for row in rows:
                if row['logo']:
                    row['logo'] = request.build_absolute_uri(row['logo'])
        return rows

    def get_matches(self, obj) -> list:
        matches = (
            obj.matches.select_related('tournament', 'referee', 'team1', 'team2')
            .prefetch_related('events__type')
            .order_by('datetime')
        )
        return MatchListSerializer(matches, many=True, context=self.context).data


class TournamentWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tournament
        fields = ('id', 'format', 'name', 'start_date', 'end_date', 'max_teams', 'status')
        read_only_fields = ('id',)

    def validate(self, attrs):
        instance = self.instance
        start = attrs.get('start_date', getattr(instance, 'start_date', None))
        end = attrs.get('end_date', getattr(instance, 'end_date', None))
        if start and end and start > end:
            raise serializers.ValidationError({'end_date': 'Дата окончания не может быть раньше даты начала'})
        max_teams = attrs.get('max_teams', getattr(instance, 'max_teams', None))
        if max_teams is not None and max_teams < 2:
            raise serializers.ValidationError({'max_teams': 'В турнире должно быть минимум 2 команды'})
        return attrs


class NewsSerializer(serializers.ModelSerializer):
    tournament = TournamentMiniSerializer(read_only=True)

    class Meta:
        model = News
        fields = ('id', 'title', 'excerpt', 'content', 'image', 'tournament', 'published_at')

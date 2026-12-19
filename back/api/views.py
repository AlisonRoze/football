from django.db.models import Count, Q
from rest_framework import generics, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import AuthenticationFailed, PermissionDenied
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView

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
)
from .permissions import (
    IsMatchReferee,
    IsOrganizerOwner,
    IsOrganizerRole,
    IsRefereeRole,
    IsTeamCaptain,
    IsTeamRepRole,
    IsTournamentOrganizer,
)
from .serializers import (
    ApplicationCreateSerializer,
    ApplicationSerializer,
    ApplicationStatusSerializer,
    EventSerializer,
    EventTypeSerializer,
    MatchDetailSerializer,
    MatchListSerializer,
    MatchWriteSerializer,
    NewsSerializer,
    PlayerSerializer,
    ScoreSerializer,
    TeamDetailSerializer,
    TeamListSerializer,
    TeamMiniSerializer,
    TeamWriteSerializer,
    TournamentDetailSerializer,
    TournamentFormatSerializer,
    TournamentListSerializer,
    TournamentWriteSerializer,
    UserSerializer,
)
from .services import tournament_standings, tournament_stats


class EmailTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        if self.user.is_blocked:
            raise AuthenticationFailed('Аккаунт заблокирован')
        data['user'] = UserSerializer(self.user, context=self.context).data
        return data


class LoginView(TokenObtainPairView):
    serializer_class = EmailTokenObtainPairSerializer


class MeView(generics.RetrieveUpdateAPIView):
    """Профиль текущего пользователя."""
    serializer_class = UserSerializer
    permission_classes = (IsAuthenticated,)

    def get_object(self):
        return self.request.user


class TournamentViewSet(viewsets.ModelViewSet):
    filterset_fields = ('status', 'format')
    search_fields = ('name',)
    ordering_fields = ('start_date', 'end_date', 'name')

    def get_queryset(self):
        return (
            Tournament.objects.select_related('format', 'organizer')
            .annotate(
                teams_count=Count(
                    'applications',
                    filter=Q(applications__status=Application.Status.APPROVED),
                    distinct=True,
                )
            )
            .order_by('-start_date')
        )

    def get_serializer_class(self):
        if self.action == 'list':
            return TournamentListSerializer
        if self.action == 'retrieve':
            return TournamentDetailSerializer
        return TournamentWriteSerializer

    def get_permissions(self):
        if self.action in ('list', 'retrieve', 'standings', 'stats', 'teams'):
            return [AllowAny()]
        if self.action == 'create':
            return [IsAuthenticated(), IsOrganizerRole()]
        if self.action in ('update', 'partial_update', 'destroy'):
            return [IsAuthenticated(), IsOrganizerOwner()]
        return super().get_permissions()

    def perform_create(self, serializer):
        serializer.save(organizer=self.request.user)

    @action(detail=True, methods=['get'])
    def standings(self, request, pk=None):
        tournament = self.get_object()
        rows = tournament_standings(tournament)
        for row in rows:
            if row['logo']:
                row['logo'] = request.build_absolute_uri(row['logo'])
        return Response(rows)

    @action(detail=True, methods=['get'])
    def stats(self, request, pk=None):
        return Response(tournament_stats(self.get_object()))

    @action(detail=True, methods=['get'])
    def teams(self, request, pk=None):
        tournament = self.get_object()
        teams = (
            Team.objects.filter(
                applications__tournament=tournament,
                applications__status=Application.Status.APPROVED,
            )
            .distinct()
            .order_by('name')
        )
        return Response(TeamMiniSerializer(teams, many=True, context={'request': request}).data)


class TeamViewSet(viewsets.ModelViewSet):
    filterset_fields = ('city',)
    search_fields = ('name', 'city')
    ordering_fields = ('name', 'created_at')

    def get_queryset(self):
        return (
            Team.objects.select_related('captain')
            .prefetch_related('players__team')
            .order_by('name')
        )

    def get_serializer_class(self):
        if self.action == 'list':
            return TeamListSerializer
        if self.action == 'retrieve':
            return TeamDetailSerializer
        return TeamWriteSerializer

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [AllowAny()]
        if self.action == 'create':
            return [IsAuthenticated(), IsTeamRepRole()]
        if self.action in ('update', 'partial_update', 'destroy'):
            return [IsAuthenticated(), IsTeamCaptain()]
        return super().get_permissions()

    def perform_create(self, serializer):
        serializer.save(captain=self.request.user)


class PlayerViewSet(viewsets.ModelViewSet):
    serializer_class = PlayerSerializer
    filterset_fields = ('team', 'position')
    search_fields = ('first_name', 'last_name')
    ordering_fields = ('number', 'last_name')

    def get_queryset(self):
        return Player.objects.select_related('team').order_by('team_id', 'number')

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [AllowAny()]
        if self.action == 'create':
            return [IsAuthenticated(), IsTeamRepRole()]
        if self.action in ('update', 'partial_update', 'destroy'):
            return [IsAuthenticated(), IsTeamCaptain()]
        return super().get_permissions()

    def perform_create(self, serializer):
        team = serializer.validated_data['team']
        if not (self.request.user.is_superuser or team.captain_id == self.request.user.id):
            raise PermissionDenied('Добавлять игроков можно только в свою команду')
        serializer.save()


class MatchViewSet(viewsets.ModelViewSet):
    filterset_fields = ('tournament', 'status', 'referee', 'team1', 'team2')
    ordering_fields = ('datetime',)

    def get_queryset(self):
        return (
            Match.objects.select_related('tournament', 'referee', 'team1', 'team2')
            .prefetch_related('events__type', 'events__player', 'events__team')
            .order_by('datetime')
        )

    def get_serializer_class(self):
        if self.action == 'list':
            return MatchListSerializer
        if self.action in ('retrieve', 'finish', 'score'):
            return MatchDetailSerializer
        return MatchWriteSerializer

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [AllowAny()]
        if self.action == 'my':
            return [IsAuthenticated(), IsRefereeRole()]
        if self.action == 'create':
            return [IsAuthenticated(), IsOrganizerRole()]
        if self.action in ('update', 'partial_update', 'destroy'):
            return [IsAuthenticated(), IsTournamentOrganizer()]
        if self.action in ('finish', 'score'):
            return [IsAuthenticated(), IsMatchReferee()]
        return super().get_permissions()

    def perform_create(self, serializer):
        tournament = serializer.validated_data['tournament']
        if not (self.request.user.is_superuser or tournament.organizer_id == self.request.user.id):
            raise PermissionDenied('Матч может создать только организатор этого турнира')
        serializer.save()

    @action(detail=False, methods=['get'])
    def my(self, request):
        """Матчи текущего судьи (для личного кабинета)."""
        qs = self.filter_queryset(self.get_queryset().filter(referee=request.user))
        return Response(MatchListSerializer(qs, many=True, context={'request': request}).data)

    @action(detail=True, methods=['post'])
    def finish(self, request, pk=None):
        """Судья завершает матч."""
        match = self.get_object()
        if match.status == Match.Status.FINISHED:
            return Response({'detail': 'Матч уже завершён'}, status=status.HTTP_400_BAD_REQUEST)
        match.status = Match.Status.FINISHED
        match.save(update_fields=['status'])
        return Response(MatchDetailSerializer(match, context={'request': request}).data)

    @action(detail=True, methods=['patch'])
    def score(self, request, pk=None):
        """Ручная правка счёта судьёй. Передайте null, чтобы вернуть счёт по событиям."""
        match = self.get_object()
        serializer = ScoreSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        match.score_override_home = serializer.validated_data['home_score']
        match.score_override_away = serializer.validated_data['away_score']
        match.save(update_fields=['score_override_home', 'score_override_away'])
        return Response(MatchDetailSerializer(match, context={'request': request}).data)


class EventViewSet(viewsets.ModelViewSet):
    serializer_class = EventSerializer
    filterset_fields = ('match', 'team', 'type')
    ordering_fields = ('minute', 'id')

    def get_queryset(self):
        return (
            Event.objects.select_related('match', 'type', 'player__team', 'team')
            .order_by('minute', 'id')
        )

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [AllowAny()]
        if self.action == 'create':
            return [IsAuthenticated()]
        if self.action in ('update', 'partial_update', 'destroy'):
            return [IsAuthenticated(), IsMatchReferee()]
        return super().get_permissions()

    def perform_create(self, serializer):
        match = serializer.validated_data['match']
        if not (self.request.user.is_superuser or match.referee_id == self.request.user.id):
            raise PermissionDenied('События может вносить только судья этого матча')
        serializer.save()


class EventTypeViewSet(viewsets.ModelViewSet):
    queryset = EventType.objects.all()
    serializer_class = EventTypeSerializer
    filterset_fields = ('kind',)
    search_fields = ('name',)

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [AllowAny()]
        return [IsAdminUser()]


class ApplicationViewSet(viewsets.ModelViewSet):
    http_method_names = ['get', 'post', 'patch', 'put', 'head', 'options']
    filterset_fields = ('tournament', 'status', 'team')

    def get_queryset(self):
        qs = Application.objects.select_related('tournament', 'team', 'user').order_by('-created_at')
        user = self.request.user
        if not user.is_authenticated:
            return qs.none()
        if user.is_superuser:
            return qs
        role = user.role.code if user.role_id else None
        if role == Role.Code.ORGANIZER:
            return qs.filter(tournament__organizer=user)
        if role == Role.Code.TEAM_REP:
            return qs.filter(team__captain=user)
        return qs.none()

    def get_serializer_class(self):
        if self.action == 'create':
            return ApplicationCreateSerializer
        if self.action in ('update', 'partial_update'):
            return ApplicationStatusSerializer
        return ApplicationSerializer

    def get_permissions(self):
        if self.action == 'create':
            return [IsAuthenticated(), IsTeamRepRole()]
        if self.action in ('update', 'partial_update'):
            return [IsAuthenticated(), IsTournamentOrganizer()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user, status=Application.Status.PENDING)


class TournamentFormatViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = TournamentFormat.objects.all().order_by('name')
    serializer_class = TournamentFormatSerializer
    permission_classes = (AllowAny,)


class NewsViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = NewsSerializer
    permission_classes = (AllowAny,)
    filterset_fields = ('tournament',)
    search_fields = ('title', 'content')
    ordering_fields = ('published_at',)

    def get_queryset(self):
        return (
            News.objects.filter(is_published=True)
            .select_related('tournament')
            .order_by('-published_at')
        )

from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    ApplicationViewSet,
    EventTypeViewSet,
    EventViewSet,
    LoginView,
    MatchViewSet,
    MeView,
    NewsViewSet,
    PlayerViewSet,
    TeamViewSet,
    TournamentFormatViewSet,
    TournamentViewSet,
)

router = DefaultRouter()
router.register('tournaments', TournamentViewSet, basename='tournament')
router.register('tournament-formats', TournamentFormatViewSet, basename='tournament-format')
router.register('teams', TeamViewSet, basename='team')
router.register('players', PlayerViewSet, basename='player')
router.register('matches', MatchViewSet, basename='match')
router.register('events', EventViewSet, basename='event')
router.register('event-types', EventTypeViewSet, basename='event-type')
router.register('applications', ApplicationViewSet, basename='application')
router.register('news', NewsViewSet, basename='news')

urlpatterns = [
    path('auth/login/', LoginView.as_view(), name='login'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/me/', MeView.as_view(), name='me'),
    path('schema/', SpectacularAPIView.as_view(), name='schema'),
    path('docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='docs'),
    path('', include(router.urls)),
]

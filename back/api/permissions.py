from rest_framework.permissions import BasePermission

from .models import Match, Role, Team


def get_role_code(user):
    if not getattr(user, 'is_authenticated', False) or not user.role_id:
        return None
    return user.role.code


class IsRole(BasePermission):
    """Базовое право: пользователь авторизован и имеет нужную роль (или суперпользователь)."""
    role = None

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        return user.is_superuser or get_role_code(user) == self.role


class IsOrganizerRole(IsRole):
    role = Role.Code.ORGANIZER


class IsRefereeRole(IsRole):
    role = Role.Code.REFEREE


class IsTeamRepRole(IsRole):
    role = Role.Code.TEAM_REP


class IsOrganizerOwner(BasePermission):
    """Объект принадлежит организатору турнира (или пользователь — суперпользователь)."""

    def has_object_permission(self, request, view, obj):
        return request.user.is_superuser or obj.organizer_id == request.user.id


class IsTournamentOrganizer(BasePermission):
    """Пользователь — организатор турнира, к которому относится объект."""

    def has_object_permission(self, request, view, obj):
        tournament = obj if hasattr(obj, 'organizer_id') else obj.tournament
        return request.user.is_superuser or tournament.organizer_id == request.user.id


class IsTeamCaptain(BasePermission):
    """Пользователь — капитан (представитель) команды объекта."""

    def has_object_permission(self, request, view, obj):
        team = obj if isinstance(obj, Team) else obj.team
        return request.user.is_superuser or team.captain_id == request.user.id


class IsMatchReferee(BasePermission):
    """Пользователь — судья матча, к которому относится объект."""

    def has_object_permission(self, request, view, obj):
        match = obj if isinstance(obj, Match) else obj.match
        return request.user.is_superuser or match.referee_id == request.user.id

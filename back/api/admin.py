from django import forms
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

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


class AdminUserCreationForm(forms.ModelForm):
    """Создание пользователя администратором: email, роль и пароль."""
    password1 = forms.CharField(label='Пароль', widget=forms.PasswordInput)
    password2 = forms.CharField(label='Подтверждение пароля', widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = (
            'email', 'role', 'first_name', 'last_name', 'birth_date', 'photo',
            'is_active', 'is_blocked', 'is_staff', 'is_superuser',
        )

    def clean_password2(self):
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError('Пароли не совпадают')
        return password2

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password1'])
        if commit:
            user.save()
            self.save_m2m()
        return user


class AdminUserChangeForm(forms.ModelForm):
    class Meta:
        model = User
        fields = '__all__'


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    form = AdminUserChangeForm
    add_form = AdminUserCreationForm
    ordering = ('email',)
    list_display = ('id', 'email', 'first_name', 'last_name', 'role', 'is_blocked', 'is_staff', 'is_active')
    list_filter = ('role', 'is_blocked', 'is_staff', 'is_active')
    search_fields = ('email', 'first_name', 'last_name')
    readonly_fields = ('created_at', 'last_login')
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Личные данные', {'fields': ('first_name', 'last_name', 'birth_date', 'photo', 'role')}),
        ('Права', {'fields': ('is_active', 'is_blocked', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Даты', {'fields': ('last_login', 'created_at')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'email', 'role', 'first_name', 'last_name', 'birth_date', 'photo',
                'password1', 'password2', 'is_active', 'is_blocked', 'is_staff', 'is_superuser',
            ),
        }),
    )


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ('id', 'code', 'name')


@admin.register(TournamentFormat)
class TournamentFormatAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'city', 'captain', 'squad_published', 'created_at')
    list_filter = ('squad_published',)
    search_fields = ('name', 'city')


@admin.register(Tournament)
class TournamentAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'format', 'organizer', 'start_date', 'end_date', 'max_teams', 'status')
    list_filter = ('format', 'status')


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'tournament', 'round', 'team1', 'team2', 'referee', 'datetime', 'status')
    list_filter = ('tournament', 'status', 'referee')


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('id', 'team', 'tournament', 'user', 'status', 'created_at')
    list_filter = ('status',)


@admin.register(EventType)
class EventTypeAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'kind')
    list_filter = ('kind',)


@admin.register(Player)
class PlayerAdmin(admin.ModelAdmin):
    list_display = ('id', 'last_name', 'first_name', 'team', 'number', 'position')
    list_filter = ('position',)
    search_fields = ('last_name', 'first_name')


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('id', 'match', 'type', 'minute', 'player', 'team')
    list_filter = ('type',)


@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'tournament', 'is_published', 'published_at')
    list_filter = ('is_published', 'tournament')
    search_fields = ('title', 'content')

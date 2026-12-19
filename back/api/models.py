from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


class Role(models.Model):
    """Роль пользователя (Роль)."""
    class Code(models.TextChoices):
        FAN = 'fan', 'Болельщик/Участник'
        ORGANIZER = 'organizer', 'Организатор'
        TEAM_REP = 'team_rep', 'Представитель команды'
        REFEREE = 'referee', 'Судья'
        ADMIN = 'admin', 'Администратор'

    code = models.CharField('Код', max_length=50, unique=True, choices=Code.choices)
    name = models.CharField('Название', max_length=50)

    class Meta:
        verbose_name = 'Роль'
        verbose_name_plural = 'Роли'

    def __str__(self):
        return self.name


class TournamentFormat(models.Model):
    """Формат турнира (Формат_турнира)."""
    name = models.CharField('Название', max_length=100)

    class Meta:
        verbose_name = 'Формат турнира'
        verbose_name_plural = 'Форматы турниров'

    def __str__(self):
        return self.name


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email обязателен')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Суперпользователь должен иметь is_staff=True')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Суперпользователь должен иметь is_superuser=True')
        if not extra_fields.get('role'):
            role, _ = Role.objects.get_or_create(
                code=Role.Code.ADMIN,
                defaults={'name': 'Администратор'},
            )
            extra_fields['role'] = role
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """Пользователь (Пользователь).

    Хэш пароля хранится в поле password (унаследовано от AbstractBaseUser).
    """
    role = models.ForeignKey(
        Role,
        on_delete=models.PROTECT,
        related_name='users',
        verbose_name='Роль',
    )
    email = models.EmailField('Email', unique=True)
    first_name = models.CharField('Имя', max_length=150, blank=True)
    last_name = models.CharField('Фамилия', max_length=150, blank=True)
    birth_date = models.DateField('Дата рождения', null=True, blank=True)
    photo = models.ImageField('Фото', upload_to='users/', null=True, blank=True)
    is_blocked = models.BooleanField('Заблокирован', default=False)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)

    is_active = models.BooleanField('Активен', default=True)
    is_staff = models.BooleanField('Персонал', default=False)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        return self.email


class Team(models.Model):
    """Команда (Команда)."""
    captain = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='captained_teams',
        verbose_name='Капитан',
    )
    name = models.CharField('Название', max_length=150)
    city = models.CharField('Город', max_length=100, blank=True)
    motto = models.CharField('Девиз', max_length=255, blank=True)
    logo = models.ImageField('Логотип', upload_to='teams/', null=True, blank=True)
    squad_published = models.BooleanField('Состав опубликован', default=False)
    created_at = models.DateField('Дата создания', auto_now_add=True)

    class Meta:
        verbose_name = 'Команда'
        verbose_name_plural = 'Команды'

    def __str__(self):
        return self.name


class Tournament(models.Model):
    """Турнир (Турнир)."""
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Черновик'
        ACCEPTING = 'accepting', 'Приём заявок'
        ONGOING = 'ongoing', 'Идёт'
        FINISHED = 'finished', 'Завершён'
        CANCELLED = 'cancelled', 'Отменён'

    organizer = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='organized_tournaments',
        verbose_name='Организатор',
    )
    format = models.ForeignKey(
        TournamentFormat,
        on_delete=models.PROTECT,
        related_name='tournaments',
        verbose_name='Формат',
    )
    name = models.CharField('Название', max_length=200)
    start_date = models.DateField('Дата начала')
    end_date = models.DateField('Дата конца')
    max_teams = models.PositiveIntegerField('Макс. команд в турнире')
    status = models.CharField('Статус', max_length=50, choices=Status.choices, default=Status.DRAFT)

    class Meta:
        verbose_name = 'Турнир'
        verbose_name_plural = 'Турниры'

    def __str__(self):
        return self.name


class Match(models.Model):
    """Матч (Матч)."""
    class Status(models.TextChoices):
        SCHEDULED = 'scheduled', 'Запланирован'
        FINISHED = 'finished', 'Завершён'

    tournament = models.ForeignKey(
        Tournament,
        on_delete=models.CASCADE,
        related_name='matches',
        verbose_name='Турнир',
    )
    referee = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='refereed_matches',
        verbose_name='Судья',
    )
    team1 = models.ForeignKey(
        Team,
        on_delete=models.PROTECT,
        related_name='matches_as_team1',
        verbose_name='Команда 1',
    )
    team2 = models.ForeignKey(
        Team,
        on_delete=models.PROTECT,
        related_name='matches_as_team2',
        verbose_name='Команда 2',
    )
    name = models.CharField('Название', max_length=200)
    datetime = models.DateTimeField('Дата и время')
    venue = models.CharField('Место проведения', max_length=255)
    round = models.CharField('Тур/раунд', max_length=100, blank=True)
    status = models.CharField('Статус', max_length=50, choices=Status.choices, default=Status.SCHEDULED)
    # Ручная правка счёта: если поле заполнено, оно важнее счёта по событиям.
    score_override_home = models.PositiveSmallIntegerField('Счёт хозяев (вручную)', null=True, blank=True)
    score_override_away = models.PositiveSmallIntegerField('Счёт гостей (вручную)', null=True, blank=True)

    class Meta:
        verbose_name = 'Матч'
        verbose_name_plural = 'Матчи'

    def __str__(self):
        return self.name


class Application(models.Model):
    """Заявка на участие команды в турнире (Заявка)."""
    class Status(models.TextChoices):
        PENDING = 'pending', 'На рассмотрении'
        APPROVED = 'approved', 'Одобрена'
        REJECTED = 'rejected', 'Отклонена'

    tournament = models.ForeignKey(
        Tournament,
        on_delete=models.CASCADE,
        related_name='applications',
        verbose_name='Турнир',
    )
    team = models.ForeignKey(
        Team,
        on_delete=models.CASCADE,
        related_name='applications',
        verbose_name='Команда',
    )
    user = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='applications',
        verbose_name='Пользователь',
    )
    status = models.CharField('Статус', max_length=50, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateField('Дата создания', auto_now_add=True)

    class Meta:
        verbose_name = 'Заявка'
        verbose_name_plural = 'Заявки'
        constraints = [
            models.UniqueConstraint(
                fields=('tournament', 'team'),
                name='unique_tournament_team',
            ),
        ]

    def __str__(self):
        return f'{self.team} — {self.tournament}'


class EventType(models.Model):
    """Тип события матча (Тип_события)."""
    class Kind(models.TextChoices):
        GOAL = 'goal', 'Гол'
        OWN_GOAL = 'own_goal', 'Автогол'
        ASSIST = 'assist', 'Голевая передача'
        YELLOW_CARD = 'yellow_card', 'Жёлтая карточка'
        RED_CARD = 'red_card', 'Красная карточка'
        SUBSTITUTION = 'substitution', 'Замена'
        OTHER = 'other', 'Прочее'

    name = models.CharField('Название', max_length=100)
    kind = models.CharField('Категория', max_length=20, choices=Kind.choices, default=Kind.OTHER)

    class Meta:
        verbose_name = 'Тип события'
        verbose_name_plural = 'Типы событий'
        ordering = ('id',)

    def __str__(self):
        return self.name


class Player(models.Model):
    """Игрок команды (Игрок)."""
    class Position(models.TextChoices):
        GOALKEEPER = 'goalkeeper', 'Вратарь'
        DEFENDER = 'defender', 'Защитник'
        MIDFIELDER = 'midfielder', 'Полузащитник'
        FORWARD = 'forward', 'Нападающий'

    team = models.ForeignKey(
        Team,
        on_delete=models.CASCADE,
        related_name='players',
        verbose_name='Команда',
    )
    first_name = models.CharField('Имя', max_length=150)
    last_name = models.CharField('Фамилия', max_length=150)
    birth_date = models.DateField('Дата рождения', null=True, blank=True)
    number = models.PositiveSmallIntegerField('Номер')
    position = models.CharField('Амплуа', max_length=20, choices=Position.choices)
    photo = models.ImageField('Фото', upload_to='players/', null=True, blank=True)

    class Meta:
        verbose_name = 'Игрок'
        verbose_name_plural = 'Игроки'
        constraints = [
            models.UniqueConstraint(
                fields=('team', 'number'),
                name='unique_team_number',
            ),
        ]

    def __str__(self):
        return f'{self.last_name} {self.first_name}'


class Event(models.Model):
    """Событие матча (Событие)."""
    match = models.ForeignKey(
        Match,
        on_delete=models.CASCADE,
        related_name='events',
        verbose_name='Матч',
    )
    type = models.ForeignKey(
        EventType,
        on_delete=models.PROTECT,
        related_name='events',
        verbose_name='Тип события',
    )
    minute = models.PositiveIntegerField('Минута')
    player = models.ForeignKey(
        Player,
        on_delete=models.PROTECT,
        related_name='events',
        verbose_name='Игрок',
    )
    team = models.ForeignKey(
        Team,
        on_delete=models.PROTECT,
        related_name='events',
        verbose_name='Команда',
    )

    class Meta:
        verbose_name = 'Событие'
        verbose_name_plural = 'События'

    def __str__(self):
        return f"{self.type} — {self.minute}' ({self.match})"


class News(models.Model):
    """Новость сайта / турнира (наполняет администратор)."""
    title = models.CharField('Заголовок', max_length=200)
    excerpt = models.CharField('Краткое описание', max_length=300, blank=True)
    content = models.TextField('Текст')
    image = models.ImageField('Изображение', upload_to='news/', null=True, blank=True)
    tournament = models.ForeignKey(
        Tournament,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='news',
        verbose_name='Турнир',
    )
    is_published = models.BooleanField('Опубликовано', default=True)
    published_at = models.DateTimeField('Дата публикации')

    class Meta:
        verbose_name = 'Новость'
        verbose_name_plural = 'Новости'
        ordering = ('-published_at',)

    def __str__(self):
        return self.title

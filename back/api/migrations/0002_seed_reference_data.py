from django.db import migrations

ROLES = [
    ('fan', 'Болельщик/Участник'),
    ('organizer', 'Организатор'),
    ('team_rep', 'Представитель команды'),
    ('referee', 'Судья'),
    ('admin', 'Администратор'),
]

EVENT_TYPES = [
    ('Гол', 'goal'),
    ('Автогол', 'own_goal'),
    ('Голевая передача', 'assist'),
    ('Жёлтая карточка', 'yellow_card'),
    ('Красная карточка', 'red_card'),
    ('Замена', 'substitution'),
]


def seed(apps, schema_editor):
    Role = apps.get_model('api', 'Role')
    EventType = apps.get_model('api', 'EventType')
    for code, name in ROLES:
        Role.objects.update_or_create(code=code, defaults={'name': name})
    for name, kind in EVENT_TYPES:
        EventType.objects.get_or_create(name=name, defaults={'kind': kind})


def unseed(apps, schema_editor):
    Role = apps.get_model('api', 'Role')
    EventType = apps.get_model('api', 'EventType')
    Role.objects.filter(code__in=[code for code, _ in ROLES]).delete()
    EventType.objects.filter(name__in=[name for name, _ in EVENT_TYPES]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('api', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(seed, unseed),
    ]

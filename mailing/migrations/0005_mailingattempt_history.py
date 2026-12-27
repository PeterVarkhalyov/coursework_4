from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("mailing", "0004_mailingattempt"),
    ]

    operations = [
        migrations.RenameField(model_name="mailingattempt", old_name="attempted_at", new_name="attempt_time"),
        migrations.RenameField(model_name="mailingattempt", old_name="error_message", new_name="server_response"),
        migrations.AlterField(
            model_name="mailingattempt",
            name="server_response",
            field=models.TextField(blank=True, verbose_name="Ответ почтового сервера"),
        ),
        migrations.AlterModelOptions(
            name="mailingattempt",
            options={
                "ordering": ("-attempt_time", "-pk"),
                "verbose_name": "Попытка отправки",
                "verbose_name_plural": "Попытки отправки",
            },
        ),
    ]

from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("users", "0002_prefix_user_tables")]

    operations = [
        migrations.AlterField(
            model_name="user",
            name="user_permissions",
            field=models.ManyToManyField(
                blank=True,
                db_table="mailing_user_permissions",
                help_text="Specific permissions for this user.",
                related_name="user_set",
                related_query_name="user",
                to="auth.permission",
                verbose_name="user permissions",
            ),
        ),
    ]

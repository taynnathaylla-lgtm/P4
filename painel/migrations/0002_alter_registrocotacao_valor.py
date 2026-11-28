from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('painel', '0001_initial'),
    ]

    operations = [
        migrations.AlterField(
            model_name='registrocotacao',
            name='valor',
            field=models.DecimalField(decimal_places=4, max_digits=20),
        ),
    ]

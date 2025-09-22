from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('myapp', '0005_alter_price_to_decimal'),
    ]

    operations = [
        migrations.AlterField(
            model_name='orderdetail',
            name='amount',
            field=models.DecimalField(max_digits=10, decimal_places=2),
        ),
        migrations.AlterField(
            model_name='product',
            name='total_sales_amount',
            field=models.DecimalField(max_digits=12, decimal_places=2, default=0),
        ),
    ]



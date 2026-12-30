# DJANGO MODEL = the structure of our database table.
# One class = one table. One attribute = one column. One object = one row.

from django.db import models


class Student(models.Model):
    # We don't write an "id" field. Django adds it automatically (1, 2, 3, ...).

    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)  # two students can't share an email
    age = models.IntegerField()
    course = models.CharField(max_length=100)

    def __str__(self):
        # The text shown for each student in the Django admin page.
        return self.name


# After changing this file, always run:
#   python manage.py makemigrations   -> writes down what changed
#   python manage.py migrate          -> applies the change to the database

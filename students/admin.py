from django.contrib import admin

from students.models import Student

# Show the Student table in the Django admin page (optional, but handy).
admin.site.register(Student)

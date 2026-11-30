from django.contrib import admin
from .models import Category, CustomUser, DesignRequest

admin.site.register(CustomUser)
admin.site.register(Category)
admin.site.register(DesignRequest)
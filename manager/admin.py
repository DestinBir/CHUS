from django.contrib import admin
from .models import *

admin.site.register(Church)
admin.site.register(Entry)
admin.site.register(RowEntry)
admin.site.register(Exit)
admin.site.register(RowExit)

admin.site.site_header = "Church System Admin"

admin.site.site_title = "CHUS A Admin Portal"

admin.site.index_title = "Welcome to CHUS A Admin Portal"
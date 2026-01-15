from django.contrib import admin
from .models import Mutargy, Munkatars, Velemeny


@admin.register(Mutargy)
class MutargyAdmin(admin.ModelAdmin):
    list_display = ('megnevezes', 'kategoria', 'indulo_ar',
                    'aukcio_aktiv', 'aukcio_lezarva',
                    'jelenlegi_vevo', 'aktualis_ar')
    list_filter = ('kategoria', 'aukcio_aktiv', 'aukcio_lezarva')



@admin.register(Munkatars)
class MunkatarsAdmin(admin.ModelAdmin):
    list_display = ('nev', 'beosztas', 'email')


@admin.register(Velemeny)
class VelemenyAdmin(admin.ModelAdmin):
    list_display = ('nev', 'email', 'kuldes_datuma')
    ordering = ('-kuldes_datuma',)

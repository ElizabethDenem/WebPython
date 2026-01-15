from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator


class Mutargy(models.Model):
    KATEGORIAK = [
        ('festmeny', 'Festmény'),
        ('ekszer', 'Ékszer'),
        ('porcelan', 'Porcelán'),
    ]

    megnevezes = models.CharField(max_length=100)
    kategoria = models.CharField(max_length=20, choices=KATEGORIAK)
    indulo_ar = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        help_text='Legalább 1 Ft'
    )
    arveres_ideje = models.DateTimeField()

    # Aukciós mezők
    aktualis_ar = models.PositiveIntegerField(null=True, blank=True)
    jelenlegi_vevo = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='licitjei'
    )
    aukcio_aktiv = models.BooleanField(default=False)
    aukcio_lezarva = models.BooleanField(default=False)

    # opcionális kép
    kep = models.ImageField(upload_to='mutargyak', blank=True, null=True)

    def __str__(self):
        return self.megnevezes

    class Meta:
        verbose_name = "Műtárgy"
        verbose_name_plural = "Műtárgyak"


class Munkatars(models.Model):
    nev = models.CharField(max_length=100)
    beosztas = models.CharField(max_length=100)
    email = models.EmailField(blank=True)
    foto = models.ImageField(upload_to='munkatarsak', blank=True, null=True)

    def __str__(self):
        return self.nev

    class Meta:
        verbose_name = "Munkatárs"
        verbose_name_plural = "Munkatársak"


class Velemeny(models.Model):
    nev = models.CharField(max_length=100)
    email = models.EmailField(blank=True)
    uzenet = models.TextField()
    kuldes_datuma = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nev

    class Meta:
        verbose_name = "Vélemény"
        verbose_name_plural = "Vélemények"

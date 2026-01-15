from django.urls import path
from .views import (
    bemutatkozas,
    elerhetosegek,
    munkatarsak,
    MutargyListView,
    velemeny_kuldes,
    velemenyek_lista,
    licitalas,
    aukcio_inditasa,
    aukcio_lezarasa,
)

urlpatterns = [
    path('', bemutatkozas, name='bemutatkozas'),
    path('elerhetosegek/', elerhetosegek, name='elerhetosegek'),
    path('munkatarsak/', munkatarsak, name='munkatarsak'),
    path('mutargyak/', MutargyListView.as_view(), name='mutargyak'),
    path('velemeny/', velemeny_kuldes, name='velemeny'),
    path('velemenyek/', velemenyek_lista, name='velemenyek_lista'),

    path('licit/<int:mutargy_id>/', licitalas, name='licitalas'),
    path('aukcio/<int:mutargy_id>/indit/', aukcio_inditasa, name='aukcio_inditasa'),
    path('aukcio/<int:mutargy_id>/lezar/', aukcio_lezarasa, name='aukcio_lezarasa'),
]

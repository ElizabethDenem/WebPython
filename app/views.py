from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView

from .forms import VelemenyForm, LicitForm
from .models import Mutargy, Munkatars, Velemeny


def bemutatkozas(request):
    return render(request, 'index.html')


def elerhetosegek(request):
    return render(request, 'elerhetoseg.html')


def munkatarsak(request):
    munkatarsak = Munkatars.objects.all()
    return render(request, 'munkatarsak.html', {'munkatarsak': munkatarsak})


class MutargyListView(ListView):
    model = Mutargy
    template_name = 'mutargyak.html'
    context_object_name = 'mutargyak'
    paginate_by = 5

    def get_queryset(self):
        return Mutargy.objects.all().order_by('megnevezes')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context['is_arverezo'] = (
            user.is_authenticated
            and user.groups.filter(name='Arverezok').exists()
        )
        return context



def velemeny_kuldes(request):
    if request.method == 'POST':
        form = VelemenyForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Köszönjük a véleményét!')
            return redirect('velemeny')
    else:
        form = VelemenyForm()
    return render(request, 'velemeny.html', {'form': form})



def velemenyek_lista(request):
    velemenyek = Velemeny.objects.all().order_by('-kuldes_datuma')
    return render(request, 'velemenyek.html', {'velemenyek': velemenyek})



@login_required
def licitalas(request, mutargy_id):
    mutargy = get_object_or_404(Mutargy, pk=mutargy_id)

    if not mutargy.aukcio_aktiv or mutargy.aukcio_lezarva:
        messages.error(request, 'Ehhez a tárgyhoz jelenleg nem folyik aukció.')
        return redirect('mutargyak')

    if request.method == 'POST':
        form = LicitForm(request.POST, mutargy=mutargy)
        if form.is_valid():
            osszeg = form.cleaned_data['osszeg']
            mutargy.aktualis_ar = osszeg
            mutargy.jelenlegi_vevo = request.user
            mutargy.save()
            messages.success(request, 'Sikeres licit.')
            return redirect('licitalas', mutargy_id=mutargy.id)
    else:
        form = LicitForm(mutargy=mutargy)

    return render(request, 'licitalas.html', {
        'mutargy': mutargy,
        'form': form,
    })


@login_required
def aukcio_inditasa(request, mutargy_id):
    mutargy = get_object_or_404(Mutargy, pk=mutargy_id)

    if not request.user.groups.filter(name='Arverezok').exists():
        return render(request, 'jog_hianyzik.html', status=403)

    mutargy.aukcio_aktiv = True
    mutargy.aukcio_lezarva = False
    mutargy.aktualis_ar = mutargy.indulo_ar
    mutargy.jelenlegi_vevo = None
    mutargy.save()
    messages.success(request, 'Az aukció elindult.')
    return redirect('licitalas', mutargy_id=mutargy.id)


@login_required
def aukcio_lezarasa(request, mutargy_id):
    mutargy = get_object_or_404(Mutargy, pk=mutargy_id)

    if not request.user.groups.filter(name='Arverezok').exists():
        return render(request, 'jog_hianyzik.html', status=403)

    mutargy.aukcio_aktiv = False
    mutargy.aukcio_lezarva = True
    mutargy.save()
    messages.success(request, 'Az aukció lezárult.')
    return redirect('licitalas', mutargy_id=mutargy.id)


def custom_404(request, exception):
    return render(request, '404.html', status=404)

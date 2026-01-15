from django import forms
from .models import Velemeny, Mutargy


class VelemenyForm(forms.ModelForm):
    class Meta:
        model = Velemeny
        fields = ['nev', 'email', 'uzenet']
        labels = {
            'nev': 'Név',
            'email': 'E-mail cím',
            'uzenet': 'Üzenet',
        }
        widgets = {
            'nev': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'uzenet': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }


class LicitForm(forms.Form):
    osszeg = forms.IntegerField(
        label='Ajánlott összeg (Ft)',
        min_value=1,
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )

    def __init__(self, *args, **kwargs):
        self.mutargy: Mutargy = kwargs.pop('mutargy', None)
        super().__init__(*args, **kwargs)

    def clean_osszeg(self):
        osszeg = self.cleaned_data['osszeg']
        if self.mutargy:
            minimum = self.mutargy.aktualis_ar or self.mutargy.indulo_ar
            if osszeg <= minimum:
                raise forms.ValidationError(
                    f'A licitnek nagyobbnak kell lennie, mint az aktuális ár ({minimum} Ft).'
                )
        return osszeg

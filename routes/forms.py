from django import forms

CITIES = [
    ("Tashkent", "Tashkent"),
    ("Samarkand", "Samarkand"),
    ("Bukhara", "Bukhara"),
    ("Khiva", "Khiva"),
    ("Fergana", "Fergana"),
    ("Namangan", "Namangan"),
    ("Andijan", "Andijan"),
]


class RouteSearchForm(forms.Form):
    from_city = forms.ChoiceField(
        choices=CITIES, 
        label="", 
        widget=forms.Select(attrs={
            "class": "w-full px-3 py-2.5 text-sm border border-gray-300 rounded-lg bg-white focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
        })
    )
    to_city = forms.ChoiceField(
        choices=CITIES, 
        label="", 
        widget=forms.Select(attrs={
            "class": "w-full px-3 py-2.5 text-sm border border-gray-300 rounded-lg bg-white focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
        })
    )

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("from_city") == cleaned.get("to_city"):
            raise forms.ValidationError("Select two different cities.")
        return cleaned


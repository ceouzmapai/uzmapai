import json
from django import forms
from django.utils.translation import gettext_lazy as _

from .models import Region, District


class PlaceFilterForm(forms.Form):
    region = forms.ModelChoiceField(
        queryset=Region.objects.none(),
        required=False,
        label="",
        empty_label=_("All regions"),
        widget=forms.Select(attrs={
            "class": "w-full px-3 py-2 text-sm border border-gray-300 rounded-lg bg-white focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
        }),
    )
    district = forms.ModelChoiceField(
        queryset=District.objects.none(),
        required=False,
        label="",
        empty_label=_("All districts"),
        widget=forms.Select(attrs={
            "class": "w-full px-3 py-2 text-sm border border-gray-300 rounded-lg bg-white focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
        }),
    )

    def __init__(self, *args, **kwargs):
        region_id = kwargs.pop("region_id", None)
        super().__init__(*args, **kwargs)
        self.fields["region"].queryset = Region.objects.order_by("name")
        if region_id:
            self.fields["district"].queryset = District.objects.filter(region_id=region_id)
        else:
            self.fields["district"].queryset = District.objects.order_by("name")[:50]


from django.db import models
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _


class Region(models.Model):
    name = models.CharField(_("Region name"), max_length=140, unique=True)
    slug = models.SlugField(unique=True, blank=True)

    class Meta:
        verbose_name = _("Region")
        verbose_name_plural = _("Regions")
        ordering = ["name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class District(models.Model):
    region = models.ForeignKey(Region, on_delete=models.CASCADE, related_name="districts")
    name = models.CharField(_("District name"), max_length=140)
    slug = models.SlugField(blank=True)

    class Meta:
        verbose_name = _("District")
        verbose_name_plural = _("Districts")
        ordering = ["name"]
        unique_together = ("region", "name")

    def __str__(self):
        return f"{self.region.name} · {self.name}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(f"{self.region.slug}-{self.name}")
        super().save(*args, **kwargs)


class Category(models.Model):
    name_uz = models.CharField(_("Category name (Uzbek)"), max_length=140, blank=True, null=True)
    name_ru = models.CharField(_("Category name (Russian)"), max_length=140, blank=True)
    name_en = models.CharField(_("Category name (English)"), max_length=140, blank=True)
    slug = models.SlugField(unique=True, blank=True)
    icon = models.CharField(_("Bootstrap icon class"), max_length=64, blank=True)
    image = models.ImageField(_("Category image"), upload_to="categories/", blank=True, null=True)
    description_uz = models.TextField(_("Description (Uzbek)"), blank=True)
    description_ru = models.TextField(_("Description (Russian)"), blank=True)
    description_en = models.TextField(_("Description (English)"), blank=True)
    
    # Legacy field for backward compatibility during migration
    name = models.CharField(_("Category name (legacy)"), max_length=140, blank=True, null=True)
    description = models.TextField(_("Description (legacy)"), blank=True, null=True)

    class Meta:
        verbose_name = _("Category")
        verbose_name_plural = _("Categories")
        ordering = ["name_uz"]

    def __str__(self):
        return self.name_uz or (self.name if hasattr(self, 'name') else "") or ""

    def get_name(self, language=None):
        """Get translated name based on current language"""
        if language is None:
            from django.utils.translation import get_language
            language = get_language()
        
        # Migration support: if new fields are empty, use legacy field
        if not self.name_uz and hasattr(self, 'name') and self.name:
            self.name_uz = self.name
            self.save(update_fields=['name_uz'])
        
        if language == 'ru' and self.name_ru:
            return self.name_ru
        elif language == 'en' and self.name_en:
            return self.name_en
        return self.name_uz or (self.name if hasattr(self, 'name') else "") or ""

    def get_description(self, language=None):
        """Get translated description based on current language"""
        if language is None:
            from django.utils.translation import get_language
            language = get_language()
        
        if language == 'ru' and self.description_ru:
            return self.description_ru
        elif language == 'en' and self.description_en:
            return self.description_en
        return self.description_uz

    @property
    def name(self):
        """Backward compatibility property"""
        return self.get_name()

    @property
    def description(self):
        """Backward compatibility property"""
        return self.get_description()

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name_uz or self.name or "")
        # Auto-migrate legacy name to name_uz if needed
        if self.name and not self.name_uz:
            self.name_uz = self.name
        super().save(*args, **kwargs)


class Place(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="places")
    region = models.ForeignKey(Region, on_delete=models.CASCADE, related_name="places")
    district = models.ForeignKey(District, on_delete=models.CASCADE, related_name="places")
    name_uz = models.CharField(_("Place name (Uzbek)"), max_length=200, blank=True, null=True)
    name_ru = models.CharField(_("Place name (Russian)"), max_length=200, blank=True)
    name_en = models.CharField(_("Place name (English)"), max_length=200, blank=True)
    description_uz = models.TextField(_("Description (Uzbek)"), blank=True, null=True)
    description_ru = models.TextField(_("Description (Russian)"), blank=True)
    description_en = models.TextField(_("Description (English)"), blank=True)
    address_uz = models.CharField(_("Address (Uzbek)"), max_length=255, blank=True, null=True)
    address_ru = models.CharField(_("Address (Russian)"), max_length=255, blank=True)
    address_en = models.CharField(_("Address (English)"), max_length=255, blank=True)
    
    # Legacy fields for backward compatibility during migration
    name = models.CharField(_("Place name (legacy)"), max_length=200, blank=True, null=True)
    description = models.TextField(_("Description (legacy)"), blank=True, null=True)
    address = models.CharField(_("Address (legacy)"), max_length=255, blank=True, null=True)
    phone = models.CharField(_("Contact phone"), max_length=64, blank=True)
    work_hours = models.CharField(_("Work hours"), max_length=120, blank=True)
    google_maps_link = models.URLField(_("Google Maps link"), blank=True)
    yandex_maps_link = models.URLField(_("Yandex Maps link"), blank=True)
    main_image = models.ImageField(upload_to="places/", blank=True)
    gallery_images = models.JSONField(_("Gallery images (WebP)"), default=list, blank=True)
    views_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Place")
        verbose_name_plural = _("Places")
        ordering = ["name_uz"]

    def __str__(self):
        return self.name_uz or (self.name if hasattr(self, 'name') else "") or ""

    def get_name(self, language=None):
        """Get translated name based on current language"""
        if language is None:
            from django.utils.translation import get_language
            language = get_language()
        
        # Migration support: if new fields are empty, use legacy field
        if not self.name_uz and hasattr(self, 'name') and self.name:
            self.name_uz = self.name
            self.save(update_fields=['name_uz'])
        
        if language == 'ru' and self.name_ru:
            return self.name_ru
        elif language == 'en' and self.name_en:
            return self.name_en
        return self.name_uz or (self.name if hasattr(self, 'name') else "") or ""

    def get_description(self, language=None):
        """Get translated description based on current language"""
        if language is None:
            from django.utils.translation import get_language
            language = get_language()
        
        # Migration support: if new fields are empty, use legacy field
        if not self.description_uz and hasattr(self, 'description') and self.description:
            self.description_uz = self.description
            self.save(update_fields=['description_uz'])
        
        if language == 'ru' and self.description_ru:
            return self.description_ru
        elif language == 'en' and self.description_en:
            return self.description_en
        return self.description_uz or (self.description if hasattr(self, 'description') else "") or ""

    def get_address(self, language=None):
        """Get translated address based on current language"""
        if language is None:
            from django.utils.translation import get_language
            language = get_language()
        
        # Migration support: if new fields are empty, use legacy field
        if not self.address_uz and hasattr(self, 'address') and self.address:
            self.address_uz = self.address
            self.save(update_fields=['address_uz'])
        
        if language == 'ru' and self.address_ru:
            return self.address_ru
        elif language == 'en' and self.address_en:
            return self.address_en
        return self.address_uz or (self.address if hasattr(self, 'address') else "") or ""

    @property
    def name(self):
        """Backward compatibility property"""
        return self.get_name()

    @property
    def description(self):
        """Backward compatibility property"""
        return self.get_description()

    @property
    def address(self):
        """Backward compatibility property"""
        return self.get_address()

    def increment_views(self):
        self.views_count = models.F("views_count") + 1
        self.save(update_fields=["views_count"])
        self.refresh_from_db(fields=["views_count"])

    def get_absolute_url(self):
        from django.urls import reverse

        return reverse("places:detail", args=[self.pk])

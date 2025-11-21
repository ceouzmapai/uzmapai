# Multi-Image Upload Feature for Places

## Overview
The Place model in the Tourist Uz application now supports bulk image uploads directly in the Django admin interface. Gallery images are stored in a JSONField as a list of file paths.

## Implementation Details

### 1. Custom Widget (`MultiImageInput`)
**Location:** `places/forms.py`

```python
class MultiImageInput(forms.FileInput):
    """Custom file input widget that supports multiple file selection"""
    allow_multiple_selected = True
```

This custom widget extends Django's `FileInput` and enables the `allow_multiple_selected` attribute, allowing users to select multiple files from the file picker dialog.

### 2. Custom Form (`PlaceAdminForm`)
**Location:** `places/forms.py`

Key features:
- **Field:** `gallery_images_upload` - A FileField that accepts multiple images
- **Widget:** Uses the custom `MultiImageInput` widget
- **Hidden Field:** The actual `gallery_images` field is hidden, as it stores JSON data
- **Save Logic:** Handles file uploads and preserves existing images

```python
class PlaceAdminForm(forms.ModelForm):
    gallery_images_upload = forms.FileField(
        required=False,
        widget=MultiImageInput(attrs={
            'accept': 'image/*',
            'class': 'form-control',
        }),
        label=_('Upload Gallery Images'),
        help_text=_('Select one or more images to add to the gallery')
    )
```

### 3. Save Method
The form's `save()` method:
1. Retrieves all uploaded files using `self.files.getlist('gallery_images_upload')`
2. Preserves existing gallery images (if any)
3. Saves each new image file using Django's `default_storage`
4. Stores all file paths in the `gallery_images` JSONField

**File Path Pattern:** `places/gallery/{slugified_filename}`

### 4. Admin Integration
**Location:** `places/admin.py`

```python
@admin.register(Place)
class PlaceAdmin(ModelAdmin):
    form = PlaceAdminForm  # ← Uses the custom form
    # ... rest of admin configuration
    
    fieldsets = (
        # ... other fieldsets ...
        (_("Gallery"), {
            "fields": ("gallery_images_upload", "gallery_images"),
            "description": _("Upload multiple images to add to the gallery. Each image will be added to the collection.")
        }),
        # ...
    )
```

## How to Use

### In Django Admin

1. **Navigate to** Admin → Places → Add/Edit Place
2. **Scroll to** "Gallery" section
3. **Click** "Upload Gallery Images" button
4. **Select** one or more image files (hold Ctrl/Cmd to select multiple)
5. **Click** "Save" to upload and store the images

### Important Notes

- **Preserve Existing Images:** When you upload new images, existing gallery images are automatically preserved
- **File Format:** Images are saved to `media/places/gallery/`
- **Slug Format:** Filenames are automatically slugified (spaces replaced with hyphens, special characters removed)
- **Storage:** Images are stored as JSON file paths in the `Place.gallery_images` field

### Database Structure

The `Place.gallery_images` field stores data in this format:

```json
[
  "places/gallery/taj-mahal-1.jpg",
  "places/gallery/taj-mahal-2.jpg",
  "places/gallery/taj-mahal-3.jpg"
]
```

## Frontend Display

### In Templates

The `Place` model includes a helper method to retrieve gallery images:

```django
<!-- In place_detail.html or similar -->
{% if place.gallery_images %}
  <div class="carousel" data-bs-ride="carousel">
    {% for image in place.gallery_images %}
      <img src="{{ MEDIA_URL }}{{ image }}" alt="Gallery image">
    {% endfor %}
  </div>
{% endif %}
```

### In API

The `api.views.PlaceDetailView` includes gallery images in responses:

```json
{
  "gallery": [
    "/media/places/gallery/image1.jpg",
    "/media/places/gallery/image2.jpg"
  ]
}
```

## Technical Stack

- **Form:** `places/forms.py` - `PlaceAdminForm`
- **Widget:** `MultiImageInput` (custom FileInput)
- **Model:** `places/models.py` - `Place` model with `gallery_images` JSONField
- **Admin:** `places/admin.py` - `PlaceAdmin` with custom form
- **Storage:** Django's default file storage (filesystem by default)

## Troubleshooting

### Files not uploading?
1. Ensure `MEDIA_ROOT` and `MEDIA_URL` are properly configured in `settings.py`
2. Check file permissions on the media directory
3. Verify file size doesn't exceed Django's upload limits

### Images showing incorrectly?
1. Verify the file paths in `gallery_images` JSON field
2. Check `MEDIA_URL` configuration in templates
3. Ensure uploaded files exist in the media directory

### Adding images doesn't preserve existing ones?
This is handled automatically by the `PlaceAdminForm.save()` method. If you encounter issues:
1. Check the JSON format in `gallery_images` field
2. Verify no parsing errors in the form's JSON handling code

## Future Enhancements

Potential improvements:
- Image validation (verify uploaded files are actually images)
- Image resizing/compression before storage
- Drag-and-drop interface for reordering images
- Batch image delete functionality
- Image preview in admin interface
- Integration with image CDNs (e.g., CloudFlare Images, AWS S3)

## Code Changes Summary

### Files Modified:
1. **`places/forms.py`**
   - Added `MultiImageInput` custom widget class
   - Added `PlaceAdminForm` ModelForm class with multi-image upload support

2. **`places/admin.py`**
   - Imported `PlaceAdminForm` from forms module
   - Set `form = PlaceAdminForm` in `PlaceAdmin` class
   - Created new "Gallery" fieldset with both upload and hidden JSON field

### No Breaking Changes:
- Existing `Place` model unchanged
- Existing API endpoints still work
- Backward compatible with existing gallery images data

## Deployment Notes

- No database migrations required
- No changes to model structure
- File storage location: `media/places/gallery/`
- Ensure media directory is writable by Django process

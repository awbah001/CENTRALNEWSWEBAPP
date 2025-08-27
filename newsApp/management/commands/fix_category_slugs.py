from django.core.management.base import BaseCommand
from newsApp.models import Category
from django.utils.text import slugify

class Command(BaseCommand):
    help = 'Fixes duplicate or empty slugs for categories'

    def handle(self, *args, **options):
        seen = set()
        for category in Category.objects.all():
            base_slug = slugify(category.name) or 'category'
            slug = base_slug
            i = 1
            # Ensure uniqueness
            while slug in seen or Category.objects.exclude(pk=category.pk).filter(slug=slug).exists():
                slug = f"{base_slug}-{i}"
                i += 1
            category.slug = slug
            category.save()
            seen.add(slug)
            self.stdout.write(self.style.SUCCESS(f"Category '{category.name}' -> slug '{slug}'"))
        self.stdout.write(self.style.SUCCESS("All category slugs fixed!")) 
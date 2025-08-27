from django.core.management.base import BaseCommand
from newsApp.models import Post
from django.utils.text import slugify

class Command(BaseCommand):
    help = 'Fixes duplicate or empty slugs for posts'

    def handle(self, *args, **options):
        seen = set()
        for post in Post.objects.all():
            base_slug = slugify(post.title) or 'post'
            slug = base_slug
            i = 1
            while slug in seen or Post.objects.exclude(pk=post.pk).filter(slug=slug).exists():
                slug = f"{base_slug}-{i}"
                i += 1
            post.slug = slug
            post.save()
            seen.add(slug)
            self.stdout.write(self.style.SUCCESS(f"Post '{post.title}' -> slug '{slug}'"))
        self.stdout.write(self.style.SUCCESS("All post slugs fixed!")) 
from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class Game(models.Model):
	CATEGORY_CHOICES = [
		('action', 'Action'),
		('arcade', 'Arcade'),
		('adventure', 'Adventure'),
		('card', 'Card'),
		('casual', 'Casual'),
		('logic', 'Logic'),
		('multiplayer', 'Multiplayer'),
		('sports', 'Sports'),
		('strategy', 'Strategy'),
		('other', 'Other'),
	]

	SUITABLE_FOR_CHOICES = [
		('all', 'All Ages'),
		('7+', '7+'),
		('12+', '12+'),
		('16+', '16+'),
		('18+', '18+'),
	]

	title = models.CharField(max_length=120)
	slug = models.SlugField(max_length=140, unique=True, blank=True)
	description = models.TextField(max_length=1500)
	rating = models.DecimalField(max_digits=3, decimal_places=1, default=0.0)
	suitable_for = models.CharField(max_length=10, choices=SUITABLE_FOR_CHOICES, default='all')
	category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default='casual')
	tile_image = models.ImageField(upload_to='games/tiles/', blank=True, null=True)
	banner_image = models.ImageField(upload_to='games/banners/', blank=True, null=True)
	is_published = models.BooleanField(default=True)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		ordering = ['-created_at']

	def save(self, *args, **kwargs):
		if not self.slug:
			self.slug = slugify(self.title)
		super().save(*args, **kwargs)

	def get_absolute_url(self):
		return reverse('games:game_detail', kwargs={'slug': self.slug})

	def __str__(self):
		return self.title


class GameVersion(models.Model):
	game = models.ForeignKey(Game, related_name='versions', on_delete=models.CASCADE)
	version_label = models.CharField(max_length=50, help_text='Example: v1.0, Winter Edition, Build 12')
	version_order = models.PositiveIntegerField(default=1)
	html_file = models.FileField(upload_to='games/html/', blank=True, null=True)
	external_url = models.URLField(blank=True)
	release_notes = models.TextField(blank=True, max_length=1000)
	is_active = models.BooleanField(default=True)
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ['version_order', '-created_at']
		unique_together = [('game', 'version_order')]

	def clean(self):
		has_html = bool(self.html_file)
		has_link = bool(self.external_url)
		if has_html == has_link:
			raise ValidationError('Provide exactly one source: either html_file or external_url.')
		if has_link and not self.external_url.lower().startswith(('http://', 'https://')):
			raise ValidationError('external_url must start with http:// or https://')

	@property
	def is_html_version(self):
		return bool(self.html_file)

	def __str__(self):
		return f'{self.game.title} - {self.version_label}'


class GameLike(models.Model):
	game = models.ForeignKey(Game, related_name='likes', on_delete=models.CASCADE)
	session_key = models.CharField(max_length=80)
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		unique_together = [('game', 'session_key')]


class GameComment(models.Model):
	game = models.ForeignKey(Game, related_name='comments', on_delete=models.CASCADE)
	author_name = models.CharField(max_length=60)
	comment = models.TextField(max_length=500)
	is_visible = models.BooleanField(default=True)
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ['-created_at']

	def __str__(self):
		return f'{self.author_name} on {self.game.title}'

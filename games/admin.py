from django.contrib import admin

from .models import Game, GameComment, GameLike, GameVersion


class GameVersionInline(admin.TabularInline):
	model = GameVersion
	extra = 1


@admin.register(Game)
class GameAdmin(admin.ModelAdmin):
	inlines = [GameVersionInline]
	list_display = ('title', 'category', 'suitable_for', 'rating', 'is_published', 'created_at')
	list_filter = ('category', 'suitable_for', 'is_published')
	search_fields = ('title', 'description')
	prepopulated_fields = {'slug': ('title',)}


@admin.register(GameVersion)
class GameVersionAdmin(admin.ModelAdmin):
	list_display = ('game', 'version_label', 'version_order', 'is_active', 'created_at')
	list_filter = ('is_active',)
	search_fields = ('game__title', 'version_label')


@admin.register(GameLike)
class GameLikeAdmin(admin.ModelAdmin):
	list_display = ('game', 'session_key', 'created_at')
	search_fields = ('game__title', 'session_key')


@admin.register(GameComment)
class GameCommentAdmin(admin.ModelAdmin):
	list_display = ('game', 'author_name', 'is_visible', 'created_at')
	list_filter = ('is_visible',)
	search_fields = ('game__title', 'author_name', 'comment')

from django.contrib import messages
from django.db.models import Count, Prefetch, Q
from django.http import Http404, HttpResponse, HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST
from django.views.generic import DetailView, ListView

from .forms import GameCommentForm
from .models import Game, GameComment, GameLike, GameVersion


class HomePageView(ListView):
	template_name = 'games/home.html'
	context_object_name = 'games'
	paginate_by = 12

	def get_queryset(self):
		return (
			Game.objects.filter(is_published=True)
			.annotate(
				likes_count=Count('likes', distinct=True),
				comments_count=Count('comments', distinct=True),
				version_count=Count('versions', filter=Q(versions__is_active=True), distinct=True),
			)
			.prefetch_related(Prefetch('versions', queryset=GameVersion.objects.filter(is_active=True)))
		)


class GameDetailView(DetailView):
	model = Game
	template_name = 'games/game_detail.html'
	context_object_name = 'game'

	def get_queryset(self):
		return Game.objects.filter(is_published=True).prefetch_related(
			Prefetch('versions', queryset=GameVersion.objects.filter(is_active=True)),
			Prefetch('comments', queryset=GameComment.objects.filter(is_visible=True)),
		)

	def get_context_data(self, **kwargs):
		context = super().get_context_data(**kwargs)
		game = context['game']
		versions = list(game.versions.all())
		selected_version_id = self.request.GET.get('v')
		selected_version = None

		if selected_version_id:
			for version in versions:
				if str(version.id) == selected_version_id:
					selected_version = version
					break

		if not selected_version and versions:
			selected_version = versions[0]

		context['versions'] = versions
		context['selected_version'] = selected_version
		context['comment_form'] = GameCommentForm()
		context['visible_comments'] = game.comments.filter(is_visible=True)[:50]
		context['likes_count'] = game.likes.count()
		return context


def _ensure_session_key(request):
	if not request.session.session_key:
		request.session.create()
	return request.session.session_key


def play_game_version(request, slug, version_id):
	game = get_object_or_404(Game, slug=slug, is_published=True)
	versions = list(game.versions.filter(is_active=True))
	selected_version = next((v for v in versions if v.id == version_id), None)
	if not selected_version:
		raise Http404('Version not found')

	if selected_version.external_url:
		return HttpResponseRedirect(selected_version.external_url)

	return render(
		request,
		'games/play_html_version.html',
		{
			'game': game,
			'versions': versions,
			'selected_version': selected_version,
		},
	)


@require_POST
def like_game(request, slug):
	game = get_object_or_404(Game, slug=slug, is_published=True)
	session_key = _ensure_session_key(request)
	_, created = GameLike.objects.get_or_create(game=game, session_key=session_key)
	if created:
		messages.success(request, 'Game liked!')
	else:
		messages.info(request, 'You already liked this game.')
	return redirect(f"{reverse('games:game_detail', kwargs={'slug': slug})}#engagement")


@require_POST
def comment_game(request, slug):
	game = get_object_or_404(Game, slug=slug, is_published=True)
	form = GameCommentForm(request.POST)
	if form.is_valid():
		comment = form.save(commit=False)
		comment.game = game
		comment.save()
		messages.success(request, 'Comment posted successfully.')
	else:
		messages.error(request, 'Comment could not be posted. Please check the form values.')

	return redirect(f"{reverse('games:game_detail', kwargs={'slug': slug})}#comments")


def robots_txt(_request):
	content = 'User-agent: *\nAllow: /\nSitemap: /sitemap.xml\n'
	return HttpResponse(content, content_type='text/plain')

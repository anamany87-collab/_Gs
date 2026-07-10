from django.views.generic import ListView, DetailView, View, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect,render
from django.urls import reverse_lazy
from django.contrib import messages
from django.template.loader import render_to_string
from django.http import HttpResponse
from django.db.models import Count, Exists, OuterRef, Q, Value
from django.db.models.fields import BooleanField
from urllib.parse import urlencode
from django.contrib.auth.models import User

from user_profile.models import Gs_UserProfile
from usersignup.models import Gs_User_Signup
from .models import Gs_Post, Gs_PostComment, Gs_PostLike
from .forms import CommentForm


class PostListView(ListView):
    model = Gs_Post
    template_name = 'posts/post_list.html'
    context_object_name = 'posts'
    paginate_by = 12

    def get_queryset(self):
        queryset = Gs_Post.objects.filter(is_active=True).annotate(
            like_count=Count('likes', distinct=True),
            comment_count=Count('comments', distinct=True),
        )

        # Annotate if current user has liked the post
        if self.request.user.is_authenticated:
            queryset = queryset.annotate(
                is_liked=Exists(
                    Gs_PostLike.objects.filter(
                        post=OuterRef('pk'),
                        user=self.request.user
                    )
                )
            )
        else:
            queryset = queryset.annotate(
                is_liked=Value(False, output_field=BooleanField())
            )

        # Search
        query = self.request.GET.get('q')
        if query:
            queryset = queryset.filter(
                Q(title__icontains=query) | Q(summary__icontains=query)
            )

        # Category filter
        category = self.request.GET.get('category')
        if category:
            queryset = queryset.filter(category__iexact=category)

        # --- Bidirectional cursor pagination ---
        # NOTE: this assumes pk order tracks published order (typical for a
        # simple "latest news" feed). If posts can be backdated/scheduled,
        # cursor on published_at instead of pk.
        newer_than = self.request.GET.get('newer_than')
        older_than = self.request.GET.get('older_than')

        if newer_than:
            # Scrolling UP: fetch posts newer than the topmost post shown,
            # closest ones first (we flip the order back in get_context_data)
            queryset = queryset.filter(pk__gt=newer_than).order_by('pk')
        elif older_than:
            # Scrolling DOWN: fetch posts older than the bottom-most post shown
            queryset = queryset.filter(pk__lt=older_than).order_by('-pk')
        else:
            queryset = queryset.order_by('-published_at', '-created_at', '-pk')

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        request = self.request

        newer_than = request.GET.get('newer_than')
        older_than = request.GET.get('older_than')
        direction = 'up' if newer_than else ('down' if older_than else 'initial')
        context['direction'] = direction

        page_obj = context.get('page_obj')
        posts = list(page_obj.object_list) if page_obj else list(context.get('posts') or [])
        context['has_more'] = page_obj.has_next() if page_obj else False

        # preserve q/category on every follow-up request the triggers make
        extra_params = {}
        if request.GET.get('q'):
            extra_params['q'] = request.GET['q']
        if request.GET.get('category'):
            extra_params['category'] = request.GET['category']
        context['extra_qs'] = (urlencode(extra_params) + '&') if extra_params else ''

        if direction == 'up':
            # queryset was ascending (closest-to-cursor first) -> the last
            # item is the newest one we just fetched, and that's the pk the
            # NEXT top-trigger should use.
            context['next_newer_cursor'] = posts[-1].pk if posts else newer_than
            # reverse to newest-first so it stacks correctly under the trigger
            context['posts'] = list(reversed(posts))
        else:
            context['next_newer_cursor'] = posts[0].pk if posts else (newer_than or 0)
            context['next_older_cursor'] = posts[-1].pk if posts else (older_than or 0)
            context['posts'] = posts

        return context

    def render_to_response(self, context, **response_kwargs):
        # Return only the card partial for HTMX requests (load more + refresh)
        if self.request.headers.get('HX-Request') == 'true':
            return render(self.request, 'posts/post_cards.html', context)
        return super().render_to_response(context, **response_kwargs)

class PostDetailView(DetailView):
    model = Gs_Post
    template_name = 'posts/post_detail.html'
    context_object_name = 'post'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        post = self.object

        # Comments
        context['comments'] = post.comments.select_related('user').all()
        context['comment_form'] = CommentForm()

        # Like status
        context['is_liked'] = False
        if self.request.user.is_authenticated:
            context['is_liked'] = Gs_PostLike.objects.filter(
                post=post,
                user=self.request.user
            ).exists()

        # Categories
        context["categories"] = (
            Gs_Post.objects
            .values_list("category", flat=True)
            .distinct()
            .order_by("category")
        )

        return context

    def post(self, request, *args, **kwargs):
        """Handle adding a comment"""
        self.object = self.get_object()
        form = CommentForm(request.POST)

        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = self.object
            comment.user = request.user
            comment.save()
            messages.success(request, "Comment posted!")
        else:
            messages.error(request, "Please write something.")

        return redirect('posts:post_detail', pk=self.object.pk)


class ToggleLikeView(LoginRequiredMixin, View):
    def post(self, request, pk):
        post = get_object_or_404(Gs_Post, pk=pk)
        like, created = Gs_PostLike.objects.get_or_create(post=post, user=request.user)

        if not created:
            like.delete()
            is_liked = False
        else:
            is_liked = True

        context = {
            'post': post,
            'is_liked': is_liked,
            'like_count': post.likes.count(),
        }

        html = render_to_string('posts/partials/like_post.html', context, request=request)
        return HttpResponse(html)

class DeleteCommentView(LoginRequiredMixin, DeleteView):
    model = Gs_PostComment
    template_name = 'posts/confirm_delete_comment.html'
    success_url = reverse_lazy('posts:post_list')

    def get_queryset(self):
        return Gs_PostComment.objects.filter(user=self.request.user)

    def delete(self, request, *args, **kwargs):
        messages.success(request, "Comment deleted.")
        return super().delete(request, *args, **kwargs)
    
    
def post_comments(request, post_id):
    post = get_object_or_404(Gs_Post, id=post_id)

    # ==================== POST (Add new comment) ====================
    if request.method == "POST":
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.user = request.user
            comment.save()

            # Return ONLY the new comment row (for hx-swap="beforeend")
            html = render_to_string(
                "posts/partials/comment.html",
                {"comment": comment},
                request=request
            )
            return HttpResponse(html)
        return HttpResponse("Invalid comment", status=400)

    # ==================== GET (Load comments list) ====================
    comments = post.comments.select_related('user').order_by('created_at')

    return render(request, 'posts/post_comments.html', {
        'comments': comments,
        'post': post,
    })
    
from .models import Gs_PostLike
    
    
def toggle_like_1(request, pk):
    post = get_object_or_404(Gs_Post, pk=pk)

    if request.user.is_authenticated:
        like, created = Gs_PostLike.objects.get_or_create(user=request.user, post=post)
        if not created:
            like.delete()

    return render(request, 'posts/partials/like_button.html', {
        'post': post,
        'liked': request.user.is_authenticated and post.likes.filter(user=request.user).exists(),
        'like_count': post.likes.count(),
    })
    

def public_profile(request):
    return render(request, "posts/partials/search_form.html")
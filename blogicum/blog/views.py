from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.utils import timezone
from django.views.generic import (
    CreateView, DeleteView, DetailView, ListView, UpdateView,
)

from core.constants import POSTS_BY_PAGE

from .forms import CommentForm, PostForm, ProfileForm
from .models import Category, Comment, Post


def public_conditions():
    return Q(
        is_published=True,
        category__is_published=True,
        pub_date__lte=timezone.now(),
    )


def posts_with_related_data():
    return Post.objects.select_related('author', 'category', 'location')


def post_for_visitor(request, post_id):
    visibility = public_conditions()
    if request.user.is_authenticated:
        visibility |= Q(author=request.user)
    return get_object_or_404(
        posts_with_related_data().filter(visibility), pk=post_id
    )


class PostListView(ListView):
    context_object_name = 'post_list'
    paginate_by = POSTS_BY_PAGE

    def get_queryset(self):
        return (
            posts_with_related_data()
            .annotate(comment_count=Count('comments'))
            .order_by('-pub_date', '-pk')
        )


class IndexView(PostListView):
    template_name = 'blog/index.html'

    def get_queryset(self):
        return super().get_queryset().filter(public_conditions())


class CategoryPostsView(PostListView):
    template_name = 'blog/category.html'

    def get_queryset(self):
        self.category = get_object_or_404(
            Category, slug=self.kwargs['category_slug'], is_published=True
        )
        return super().get_queryset().filter(
            public_conditions(), category=self.category
        )

    def get_context_data(self, **kwargs):
        return super().get_context_data(category=self.category, **kwargs)


class PostDetailView(DetailView):
    template_name = 'blog/detail.html'
    context_object_name = 'post'

    def get_object(self, queryset=None):
        return post_for_visitor(self.request, self.kwargs['post_id'])

    def get_context_data(self, **kwargs):
        return super().get_context_data(
            form=CommentForm(),
            comments=self.object.comments.select_related('author'),
            **kwargs,
        )


class PostCreateView(LoginRequiredMixin, CreateView):
    form_class = PostForm
    template_name = 'blog/create.html'

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('blog:profile', args=(self.request.user.username,))


class PostAuthorRequiredMixin(LoginRequiredMixin):
    model = Post
    pk_url_kwarg = 'post_id'

    def get_queryset(self):
        return posts_with_related_data().filter(author=self.request.user)


class PostUpdateView(PostAuthorRequiredMixin, UpdateView):
    form_class = PostForm
    template_name = 'blog/create.html'

    def get(self, request, *args, **kwargs):
        post = post_for_visitor(request, kwargs['post_id'])
        if post.author_id != request.user.pk:
            return redirect('blog:post_detail', post_id=post.pk)
        return super().get(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        post = post_for_visitor(request, kwargs['post_id'])
        if post.author_id != request.user.pk:
            return redirect('blog:post_detail', post_id=post.pk)
        return super().post(request, *args, **kwargs)

    def get_success_url(self):
        return reverse('blog:post_detail', args=(self.object.pk,))


class PostDeleteView(PostAuthorRequiredMixin, DeleteView):
    def get_context_data(self, **kwargs):
        return super().get_context_data(
            form=PostForm(instance=self.object), **kwargs
        )

    template_name = 'blog/create.html'

    def get_success_url(self):
        return reverse('blog:profile', args=(self.request.user.username,))


class ProfileView(PostListView):
    template_name = 'blog/profile.html'

    def get_queryset(self):
        self.profile = get_object_or_404(
            get_user_model(), username=self.kwargs['username']
        )
        posts = super().get_queryset().filter(author=self.profile)
        if self.request.user != self.profile:
            posts = posts.filter(public_conditions())
        return posts

    def get_context_data(self, **kwargs):
        return super().get_context_data(profile=self.profile, **kwargs)


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    form_class = ProfileForm
    template_name = 'blog/user.html'

    def get_object(self, queryset=None):
        return self.request.user

    def get_success_url(self):
        return reverse('blog:profile', args=(self.object.username,))


class CommentCreateView(LoginRequiredMixin, CreateView):
    form_class = CommentForm
    template_name = 'blog/detail.html'
    http_method_names = ('post',)

    def post(self, request, *args, **kwargs):
        self.post_object = post_for_visitor(request, kwargs['post_id'])
        return super().post(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.post = self.post_object
        form.instance.author = self.request.user
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        return super().get_context_data(
            post=self.post_object,
            comments=self.post_object.comments.select_related('author'),
            **kwargs,
        )

    def get_success_url(self):
        return reverse('blog:post_detail', args=(self.post_object.pk,))


class CommentAuthorRequiredMixin(LoginRequiredMixin):
    model = Comment
    pk_url_kwarg = 'comment_id'
    template_name = 'blog/comment.html'

    def get_queryset(self):
        return Comment.objects.filter(
            post=post_for_visitor(self.request, self.kwargs['post_id']),
            author=self.request.user,
        )

    def get_success_url(self):
        return reverse('blog:post_detail', args=(self.kwargs['post_id'],))


class CommentUpdateView(CommentAuthorRequiredMixin, UpdateView):
    form_class = CommentForm


class CommentDeleteView(CommentAuthorRequiredMixin, DeleteView):
    pass

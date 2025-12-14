from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from pages.models import Post

class PostListView(ListView):
    model = Post
    template_name = 'post_list.html'
    context_object_name = 'posts'
    paginate_by = 5

    def get_queryset(self):
        qs = super().get_queryset().order_by('-created_at')
        q = self.request.GET.get('q')
        if q:
            qs = qs.filter(title__icontains=q)
        return qs

class PostDetailView(DetailView):
    model = Post
    template_name = 'post_view.html'
    context_object_name = 'post'
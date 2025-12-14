# from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required, permission_required
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
import os
from django.conf import settings
from django.templatetags.static import static
from datetime import datetime
from django.contrib import messages
from pages.forms import PostForm, GalleryImageForm, ForumForm
from pages.models import Post, Forum, GalleryImage

# Create your views here.
@login_required
def home(request):
    ctx = {"title": "Home", "features": ["Django", "Templates", "Static files"]}
    return render(request, "home.html", ctx)

def about(request):
    return render(request, "about.html", {"title": "About"})

def hello(request, name):
    return render(request, "hello.html", {"name": name})

def gallery(request):
    # Provided image entries (filenames expected under pages/static/img/)
    requested = [
        {'filename': 'event1.jpg', 'caption': 'Orientation Day', 'date_posted': '2025-12-01'},
        {'filename': 'intramurals.jpg', 'caption': 'Intramurals Opening', 'date_posted': '2026-01-10'},
    ]

    # Build final list with `url` keys that point to static paths.
    # If a requested file is missing, pick a distinct available image from the img folder
    img_dir = os.path.join(settings.BASE_DIR, 'pages', 'static', 'img')
    try:
        available = [f for f in os.listdir(img_dir) if os.path.isfile(os.path.join(img_dir, f)) and f.lower().endswith(('.png', '.jpg', '.jpeg', '.gif'))]
    except Exception:
        available = []
    available.sort()

    images = []
    used = set()
    for item in requested:
        filename = item.get('filename')
        file_path = os.path.join(img_dir, filename)
        if os.path.exists(file_path):
            pick = filename
        else:
            # choose first available not already used
            pick = None
            for a in available:
                if a not in used:
                    pick = a
                    break
            # final fallback to img1.jpg if nothing available
            if not pick:
                pick = 'img1.jpg'
        used.add(pick)
        url = static('img/' + pick)
        raw_date = item.get('date_posted') or ''
        # Parse ISO date (YYYY-MM-DD) into a friendly display like 'December 1, 2025'
        date_display = raw_date
        try:
            dt = datetime.strptime(raw_date, '%Y-%m-%d')
            date_display = f"{dt.strftime('%B')} {dt.day}, {dt.year}"
        except Exception:
            # leave as provided if parsing fails
            date_display = raw_date

        images.append({'url': url, 'caption': item.get('caption'), 'date_posted': raw_date, 'date_display': date_display})

    return render(request, "gallery.html", {"images": images})

def page_not_found_view(request, exception):
    return render(request, '404.html', status=404)

def server_error_view(request):
    return render(request, '500.html', status=500)

def post_list(request):
    # posts = Post.objects.all()
    posts = Post.objects.select_related('author').all()
    context = {
        'posts': posts,
        'title': 'Posts',
    }
    return render(request, 'post_list.html', context)

def post_view(request, pk):
    post = get_object_or_404(Post.objects.select_related('author'), pk=pk)
    return render(request, 'post_view.html', {'post': post})

@login_required
def post_create(request):
    if request.method == 'POST':
        form = PostForm(request.POST)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.author = request.user
            obj.save()
            messages.success(request, 'New post created')
            return redirect('post_view', pk=obj.pk)
        messages.error(request, 'Please correct the errors below.')
    else:
        form = PostForm()
    return render(request, 'post_form.html', {'form': form})

def _owns_or_staff(request, post):
    return (post.author_id == request.user.id)

@login_required
def post_update(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if post.author_id != request.user.id:
        return render(request, 'forbidden.html', {'message': 'You do not own this post.'}, status=403)
    
    if request.method == 'POST':
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            # form.save()
            obj = form.save(commit=False)
            obj.author = request.user
            obj.save()
            messages.success(request, 'Post updated')
            return redirect('post_view', pk=post.pk)
        messages.error(request, 'Please correct the errors below.')
    else:
        form = PostForm(instance=post)
    return render(request, 'post_form.html', {'form': form, 'post':post})


@login_required
def post_like(request, pk):
    post = get_object_or_404(Post, pk=pk)
    user = request.user
    if user.is_authenticated:
        if user in post.likes.all():
            post.likes.remove(user)
            messages.info(request, 'You unliked the post')
        else:
            post.likes.add(user)
            messages.success(request, 'You liked the post')
    return redirect('post_view', pk=pk)

@login_required
def post_delete(request, pk):
    post = get_object_or_404(Post, pk=pk)
    # Allow deletion only by owner
    if not _owns_or_staff(request, post):
        return render(request, 'forbidden.html', {'message': 'You do not own this post.'}, status=403)
    
    if request.method == 'POST':
        post.delete()
        messages.success(request, f"Post `{post.title}` was deleted")
        return redirect('post_list')
    return render(request, 'post_confirm_delete.html', {'post': post})

def moderate(request):
    posts = Post.objects.select_related('author').all()
    return render(request, 'moderate.html', {'posts':posts})

def forum_list(request):
    forums = Forum.objects.prefetch_related('images').all()
    context = {
        'forums': forums,
        'title': 'Gallery Forums',
    }
    return render(request, 'forum_list.html', context)

def forum_detail(request, pk):
    forum = get_object_or_404(Forum.objects.prefetch_related('images'), pk=pk)
    images = forum.images.all()
    context = {
        'forum': forum,
        'images': images,
        'title': forum.title,
    }
    return render(request, 'forum_detail.html', context)

@login_required
def upload_image(request, forum_pk):
    forum = get_object_or_404(Forum, pk=forum_pk)
    
    if request.method == 'POST':
        form = GalleryImageForm(request.POST, request.FILES)
        if form.is_valid():
            import os
            from django.conf import settings
            
            # Save uploaded file to static/img/
            uploaded_file = request.FILES.get('image_file')
            img_dir = os.path.join(settings.BASE_DIR, 'pages', 'static', 'img')
            os.makedirs(img_dir, exist_ok=True)
            
            file_path = os.path.join(img_dir, uploaded_file.name)
            with open(file_path, 'wb+') as destination:
                for chunk in uploaded_file.chunks():
                    destination.write(chunk)
            
            # Create GalleryImage object
            gallery_image = form.save(commit=False)
            gallery_image.forum = forum
            gallery_image.filename = uploaded_file.name
            gallery_image.save()
            
            messages.success(request, 'Image uploaded successfully!')
            return redirect('forum_detail', pk=forum_pk)
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = GalleryImageForm()
    
    context = {
        'form': form,
        'forum': forum,
        'title': f'Upload Image - {forum.title}',
    }
    return render(request, 'upload_image.html', context)

@login_required
def create_forum(request):
    image_files_error = None
    
    if request.method == 'POST':
        form = ForumForm(request.POST, request.FILES)
        
        # Validate that at least one image is provided
        image_files = request.FILES.getlist('image_files')
        if not image_files:
            image_files_error = 'At least one image is required.'
            return render(request, 'create_forum.html', {
                'form': form,
                'title': 'Create New Forum',
                'image_files_error': image_files_error
            })
        
        # Validate that all uploaded files are images
        for file in image_files:
            if not file.content_type or not file.content_type.startswith('image/'):
                image_files_error = f'{file.name} is not a valid image file.'
                return render(request, 'create_forum.html', {
                    'form': form,
                    'title': 'Create New Forum',
                    'image_files_error': image_files_error
                })
        
        if form.is_valid():
            forum = form.save(commit=False)
            forum.author = request.user
            forum.save()

            # Handle multiple image uploads
            import os
            from django.conf import settings

            img_dir = os.path.join(settings.BASE_DIR, 'pages', 'static', 'img')
            os.makedirs(img_dir, exist_ok=True)

            for uploaded_file in image_files:
                file_path = os.path.join(img_dir, uploaded_file.name)
                with open(file_path, 'wb+') as destination:
                    for chunk in uploaded_file.chunks():
                        destination.write(chunk)

                # Create GalleryImage instance for each uploaded image
                GalleryImage.objects.create(
                    forum=forum,
                    filename=uploaded_file.name,
                    caption=''  # Default empty caption
                )

            messages.success(request, 'Forum created successfully with images!')
            return redirect('forum_detail', pk=forum.pk)
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ForumForm()

    context = {
        'form': form,
        'title': 'Create New Forum',
        'image_files_error': image_files_error,
    }
    return render(request, 'create_forum.html', context)

@login_required
def delete_forum(request, pk):
    forum = get_object_or_404(Forum, pk=pk)
    
    # Check if user is the owner of the forum
    if forum.author_id != request.user.id:
        return render(request, 'forbidden.html', {'message': 'You do not own this forum.'}, status=403)
    
    if request.method == 'POST':
        forum.delete()
        messages.success(request, f"Forum '{forum.title}' was deleted")
        return redirect('forum_list')
    
    return render(request, 'forum_confirm_delete.html', {'forum': forum})

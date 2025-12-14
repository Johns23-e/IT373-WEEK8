import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from pages.models import Forum, GalleryImage

# Clear existing data
Forum.objects.all().delete()

# Create sample forums
forum1 = Forum.objects.create(
    title='Forum 1 - Events',
    description='Great to see active participation at the Open Forum today in the EVSU DC Function Hall! Thank you to everyone who shared their insights and feedback. Let work together for progress.'
)

forum2 = Forum.objects.create(
    title='Forum 2 - Sports',
    description='Sports events, intramurals, and athletic competitions at EVSU.'
)

forum3 = Forum.objects.create(
    title='Forum 3 - Academic',
    description='Academic ceremonies, seminars, and educational activities.'
)

# Create sample gallery images for each forum
images_data = {
    forum1: [
        {'filename': 'Forum1 (1).JPG', 'caption': 'Event Photo 1'},
        {'filename': 'Forum1 (2).JPG', 'caption': 'Event Photo 2'},
        {'filename': 'Forum1 (3).JPG', 'caption': 'Event Photo 3'},
        {'filename': 'Forum1 (4).JPG', 'caption': 'Event Photo 4'},
        {'filename': 'Forum1 (5).JPG', 'caption': 'Event Photo 5'},
    ],
    forum2: [
        {'filename': 'img1.jpg', 'caption': 'Sports Event 1'},
        {'filename': 'img2.jpg', 'caption': 'Sports Event 2'},
    ],
    forum3: [
        {'filename': 'img3.jpg', 'caption': 'Academic Event'},
    ],
}

for forum, images in images_data.items():
    for img in images:
        GalleryImage.objects.create(
            forum=forum,
            filename=img['filename'],
            caption=img['caption']
        )

print('Sample forums and gallery images created successfully!')

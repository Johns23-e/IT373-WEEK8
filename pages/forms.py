from django import forms
from .models import Post, GalleryImage, Forum

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['title', 'body']
    
    def clean_title(self):
        t = self.cleaned_data['title']
        if "test" in t.lower():
            raise forms.ValidationError("Title cannot contain the word 'test'.")
        if len(t) < 3:
            raise forms.ValidationError('Title too short.')
        return t

class GalleryImageForm(forms.ModelForm):
    image_file = forms.ImageField(label='Image File', required=True)
    
    class Meta:
        model = GalleryImage
        fields = ['caption']
        labels = {
            'caption': 'Image Caption (Optional)',
        }

class ForumForm(forms.ModelForm):
    class Meta:
        model = Forum
        fields = ['title', 'description']
        labels = {
            'title': 'Forum Title',
            'description': 'Forum Description (Optional)',
        }
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }

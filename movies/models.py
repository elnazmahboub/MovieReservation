from django.db import models

class Movie(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    duration = models.PositiveIntegerField()
    release_date = models.DateField()
    poster = models.ImageField(
        upload_to='movie_posters/',
        blank=True,
        null=True
    )
    is_active = models.BooleanField(default=True)
    genres = models.ManyToManyField(
    'Genre',
    related_name='movies'
)

    def __str__(self):
        return self.title
    


class Genre(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name
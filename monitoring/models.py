from django.db import models


class Keyword(models.Model):
    name = models.CharField(max_length=255, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class ContentItem(models.Model):
    title = models.CharField(max_length=500)
    source = models.CharField(max_length=100)
    body = models.TextField()
    last_updated = models.DateTimeField()

    def __str__(self):
        return self.title


class Flag(models.Model):
    STATUS_PENDING = 'pending'
    STATUS_RELEVANT = 'relevant'
    STATUS_IRRELEVANT = 'irrelevant'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_RELEVANT, 'Relevant'),
        (STATUS_IRRELEVANT, 'Irrelevant'),
    ]

    keyword = models.ForeignKey(Keyword, on_delete=models.CASCADE, related_name='flags')
    content_item = models.ForeignKey(ContentItem, on_delete=models.CASCADE, related_name='flags')
    score = models.IntegerField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    suppressed_at_last_updated = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('keyword', 'content_item')

    def __str__(self):
        return f"{self.keyword} | {self.content_item} | {self.status}"

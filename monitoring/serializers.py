from django.utils.timezone import now
from rest_framework import serializers

from .models import ContentItem, Flag, Keyword


class KeywordSerializer(serializers.ModelSerializer):
    class Meta:
        model = Keyword
        fields = ['id', 'name', 'created_at']


class ContentItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContentItem
        fields = ['id', 'title', 'source', 'body', 'last_updated']


class FlagSerializer(serializers.ModelSerializer):
    keyword = KeywordSerializer(read_only=True)
    content_item = ContentItemSerializer(read_only=True)

    class Meta:
        model = Flag
        fields = ['id', 'keyword', 'content_item', 'score', 'status', 'reviewed_at']


class FlagStatusUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Flag
        fields = ['status']

    def validate_status(self, value):
        valid = [Flag.STATUS_PENDING, Flag.STATUS_RELEVANT, Flag.STATUS_IRRELEVANT]
        if value not in valid:
            raise serializers.ValidationError(f"Status must be one of: {valid}")
        return value

    def update(self, instance, validated_data):
        new_status = validated_data.get('status', instance.status)
        if new_status == Flag.STATUS_IRRELEVANT:
            instance.suppressed_at_last_updated = instance.content_item.last_updated
            instance.reviewed_at = now()
        elif new_status in [Flag.STATUS_PENDING, Flag.STATUS_RELEVANT]:
            instance.reviewed_at = now()
        instance.status = new_status
        instance.save()
        return instance

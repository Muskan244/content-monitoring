from django.utils.dateparse import parse_datetime

from .models import ContentItem, Flag, Keyword
from .mock_data import MOCK_CONTENT


def compute_score(keyword_name: str, content_item: ContentItem):
    kw = keyword_name.lower()
    title = content_item.title.lower()
    body = content_item.body.lower()

    title_words = title.split()

    if kw == title.strip():
        return 100
    if kw in title_words:
        return 100
    if kw in title:
        return 70
    if kw in body:
        return 40
    return None


def is_suppressed(flag: Flag) -> bool:
    if flag.status != Flag.STATUS_IRRELEVANT:
        return False
    if flag.suppressed_at_last_updated is None:
        return True
    return flag.content_item.last_updated <= flag.suppressed_at_last_updated


def run_scan() -> dict:
    keywords = Keyword.objects.all()
    flags_created_or_reset = 0
    suppressed_skipped = 0

    for item_data in MOCK_CONTENT:
        content_item, _ = ContentItem.objects.update_or_create(
            title=item_data['title'],
            source=item_data['source'],
            defaults={
                'body': item_data['body'],
                'last_updated': parse_datetime(item_data['last_updated']),
            },
        )

        for keyword in keywords:
            score = compute_score(keyword.name, content_item)
            if score is None:
                continue

            existing_flag = Flag.objects.filter(
                keyword=keyword, content_item=content_item
            ).first()

            if existing_flag:
                if existing_flag.status == Flag.STATUS_IRRELEVANT:
                    if not is_suppressed(existing_flag):
                        existing_flag.status = Flag.STATUS_PENDING
                        existing_flag.score = score
                        existing_flag.suppressed_at_last_updated = None
                        existing_flag.reviewed_at = None
                        existing_flag.save()
                        flags_created_or_reset += 1
                    else:
                        suppressed_skipped += 1
            else:
                Flag.objects.create(
                    keyword=keyword,
                    content_item=content_item,
                    score=score,
                )
                flags_created_or_reset += 1

    return {
        'flags_created_or_reset': flags_created_or_reset,
        'suppressed_skipped': suppressed_skipped,
    }

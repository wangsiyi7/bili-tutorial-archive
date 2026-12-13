"""Unit tests for UP主 homepage URL normalization, API payload parsing, and filtering."""

import pytest

from bili_archiver.space_scraper import (
    ScrapeOptions,
    filter_videos,
    normalize_space_url,
    parse_arc_search_payload,
)


def test_normalize_space_url_variants() -> None:
    assert normalize_space_url("123456") == ("123456", "https://space.bilibili.com/123456/upload/video")
    assert normalize_space_url("https://space.bilibili.com/123456") == (
        "123456",
        "https://space.bilibili.com/123456/upload/video",
    )
    assert normalize_space_url("https://space.bilibili.com/987654/video?tid=0") == (
        "987654",
        "https://space.bilibili.com/987654/upload/video",
    )


def test_normalize_space_url_invalid() -> None:
    with pytest.raises(ValueError):
        normalize_space_url("https://example.com/user")


def test_parse_arc_search_payload_and_filter() -> None:
    payload = {
        "code": 0,
        "data": {
            "page": {"count": 3},
            "list": {
                "vlist": [
                    {
                        "bvid": "BV1aa411c7m1",
                        "aid": 1,
                        "title": "Docker 入门教程",
                        "description": "容器基础",
                        "length": "12:30",
                        "created": 1700000100,
                        "play": 5200,
                        "pic": "//i0.hdslb.com/1.jpg",
                        "author": "DevOps学院",
                        "mid": 555,
                    },
                    {
                        "bvid": "BV1aa411c7m2",
                        "aid": 2,
                        "title": "日常随拍",
                        "description": "短片",
                        "length": "00:45",
                        "created": 1700000200,
                        "play": 300,
                        "pic": "//i0.hdslb.com/2.jpg",
                        "author": "DevOps学院",
                        "mid": 555,
                    },
                    {
                        "bvid": "BV1aa411c7m1",  # duplicate bvid
                        "aid": 1,
                        "title": "Docker 入门教程",
                        "length": "12:30",
                        "created": 1700000100,
                    },
                ]
            },
        },
    }

    items, total = parse_arc_search_payload(payload, owner_mid="555")
    assert total == 3
    assert len(items) == 3
    assert items[0].duration_sec == 750

    filtered = filter_videos(
        items,
        ScrapeOptions(keyword="docker", min_duration_sec=120),
    )
    assert len(filtered) == 1
    assert filtered[0].bvid == "BV1aa411c7m1"

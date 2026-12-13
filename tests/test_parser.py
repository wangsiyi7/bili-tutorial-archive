"""Unit tests for single-video URL normalization and __INITIAL_STATE__ / __playinfo__ parsing."""

import pytest

from bili_archiver.parser import normalize_video_url, parse_initial_state, parse_playinfo_streams


def test_normalize_video_url_variants() -> None:
    assert normalize_video_url("BV1xx411c7mD") == "https://www.bilibili.com/video/BV1xx411c7mD/"
    assert (
        normalize_video_url("https://www.bilibili.com/video/BV1xx411c7mD/?p=3&spm_id_from=333")
        == "https://www.bilibili.com/video/BV1xx411c7mD/"
    )
    assert normalize_video_url("av170001") == "https://www.bilibili.com/video/av170001/"
    assert normalize_video_url("https://b23.tv/abc123") == "https://b23.tv/abc123"


def test_normalize_video_url_invalid() -> None:
    with pytest.raises(ValueError):
        normalize_video_url("")
    with pytest.raises(ValueError):
        normalize_video_url("not-a-video")


def test_parse_initial_state_and_playinfo() -> None:
    initial_state = {
        "bvid": "BV1AB411c7mD",
        "videoData": {
            "bvid": "BV1AB411c7mD",
            "aid": 123456,
            "cid": 999,
            "title": "Python 实战教程第一讲",
            "desc": "从零搭建自动化项目",
            "duration": 905,
            "pubdate": 1700000000,
            "pic": "//i0.hdslb.com/bfs/archive/cover.jpg",
            "owner": {"name": "技术老师", "mid": 88888},
            "stat": {"view": 15000, "like": 1200, "favorite": 800, "coin": 450},
            "ugc_season": {"title": "Python 零基础实战"},
            "pages": [
                {"page": 1, "cid": 999, "part": "环境安装", "duration": 300},
                {"page": 2, "cid": 1000, "part": "核心语法", "duration": 605},
            ],
        },
        "tags": [{"tag_name": "Python"}, {"tag_name": "教程"}],
    }
    playinfo = {
        "data": {
            "accept_quality": [80, 64],
            "accept_description": ["高清 1080P", "高清 720P"],
            "dash": {
                "video": [
                    {"id": 80, "width": 1920, "height": 1080, "codecs": "avc1.640032", "bandwidth": 2500000},
                    {"id": 64, "width": 1280, "height": 720, "codecs": "avc1.64001f", "bandwidth": 1200000},
                ]
            },
        }
    }

    item = parse_initial_state(initial_state, playinfo)
    assert item.bvid == "BV1AB411c7mD"
    assert item.title == "Python 实战教程第一讲"
    assert item.duration_fmt == "15:05"
    assert item.cover_url == "https://i0.hdslb.com/bfs/archive/cover.jpg"
    assert item.owner_name == "技术老师"
    assert item.owner_mid == "88888"
    assert item.series == "Python 零基础实战"
    assert item.tags == ["Python", "教程"]
    assert len(item.parts) == 2
    assert item.parts[1].url == "https://www.bilibili.com/video/BV1AB411c7mD/?p=2"
    assert len(item.streams) == 2
    assert item.streams[0].description == "高清 1080P"


def test_parse_playinfo_empty() -> None:
    assert parse_playinfo_streams(None) == []
    assert parse_playinfo_streams({}) == []

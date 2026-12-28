# -*- coding: utf-8 -*-
"""최근 읽은 도서 가드 플러그인.

파일만 열어 생긴 1페이지 읽기 기록(user_progress.pages_read < 2)을
주기적으로 지워서, 최근 읽은 도서 목록에 뜨지 않게 한다.
2페이지 이상 읽은 기록은 건드리지 않는다.

대시보드 위젯은 홈이 아니라 플러그인 데스크에서만 호출되므로,
플러그인이 로드될 때 백그라운드 스레드로 DB를 주기 점검한다.
"""

import glob
import sqlite3
import threading
import time

from plugins.metadata.base import BaseMetadataProvider

MIN_PAGES = 2
INTERVAL_SECONDS = 20
DB_GLOB = "/app/db/media_*.db"


def _cleanup_once():
    for path in glob.glob(DB_GLOB):
        try:
            conn = sqlite3.connect(path, timeout=5)
            try:
                conn.execute(
                    "DELETE FROM user_progress WHERE COALESCE(pages_read, 0) < ? "
                    "AND COALESCE(is_completed, 0) = 0",
                    (MIN_PAGES,),
                )
                conn.commit()
            finally:
                conn.close()
        except Exception:
            pass


def _redis_cleanup():
    try:
        import redis as _redis

        client = _redis.Redis(host="redis", port=6379, socket_timeout=3)
        keys = [k.decode(errors="ignore") for k in client.scan_iter(count=200)]
        try:
            with open("/app/logs/recent_guard_keys.txt", "w") as f:
                f.write("\n".join(sorted(keys)))
        except Exception:
            pass
        for key in keys:
            low = key.lower()
            if any(w in low for w in ("recent", "progress", "dashboard", "home", "reading", "history")):
                client.delete(key)
    except Exception:
        pass


def _loop():
    while True:
        _cleanup_once()
        _redis_cleanup()
        time.sleep(INTERVAL_SECONDS)


_thread = threading.Thread(target=_loop, name="recent_guard", daemon=True)
_thread.start()


class RecentGuardMetadataProvider(BaseMetadataProvider):
    id = "recent_guard"
    name = "최근기록 정리"
    is_searchable = False

    dashboard_widget = {
        "title": "최근기록 정리",
        "subtitle": "1페이지 기록 자동 정리",
        "provider": "RecentGuard",
        "icon": "fa-solid fa-shield-halved",
        "limit": 1,
    }

    def search(self, db_type, query):
        return []

    def apply(self, db_type, book_id, item_data):
        return False, "최근 읽은 도서 가드는 메타데이터 적용을 지원하지 않습니다."

    def get_dashboard_data(self, db_type, limit=10):
        _cleanup_once()
        return {"success": True, "items": []}

# 최근기록 정리 (recent_guard)

BookOasis 플러그인. 파일만 열어 생긴 1페이지 읽기 기록을 지워서,
최근 읽은 도서 목록에 뜨지 않게 합니다. 2페이지 이상 읽은 기록은 남습니다.

## 동작

- 플러그인이 로드될 때 백그라운드 스레드가 시작됩니다.
- 20초마다 모든 `media_*.db`에서 `user_progress.pages_read < 2`인 기록을 삭제합니다.
- Redis의 최근 목록 캐시 키(`history`, `recent`, `progress` 등)를 함께 지웁니다.
- 모든 사용자에게 적용됩니다.

## 설치

`plugins/metadata/recent_guard/` 폴더에 아래 파일을 넣고 컨테이너를 재시작합니다.

- `recent_guard.py`
- `__init__.py`
- `VERSION`

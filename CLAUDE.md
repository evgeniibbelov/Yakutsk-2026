# Yakutia 2026 — фотоистория поездки (слайд-шоу)

Статический сайт без сборки фронтенда. Рабочая версия: папка `site/`.

## Структура
- `site/index.html`, `site/js/app.js`, `site/css/style.css` — приложение (вёрстка и логика слайдов).
- `content.json` — ВСЕ тексты, группы фото, раскладки слайдов. Правки текста вносить здесь.
- `site/data/data.js` — ГЕНЕРИРУЕТСЯ из `content.json` + `photos_index.json`. Руками не править.
- `site/photos/` — готовые webp (полные `NNN.webp`, превью `tNNN.webp`).
- `originals_copy/`, `.venv/` — не в git (оригиналы фото, Python-окружение).

## Пересборка после правки content.json
`git commit -am "snapshot"` (сначала!), затем `.venv/bin/python scripts/build.py`.
Скрипт перезаписывает `site/data/data.js` и `content.json`.

## Запуск для просмотра
Проще всего: двойной клик по `start.command` в корне проекта (сам открывает браузер).
Вручную:
`cd site && python3 -m http.server 8765 --bind 127.0.0.1`, затем http://127.0.0.1:8765/#N (N — номер слайда).
Другие порты (5173 и т.п.) — чужие проекты.

## Правила
- Перед любой пересборкой или массовой правкой — git commit.
- В конце сессии — git commit с описанием; пользователь говорит «сохрани версию».
- Раскладки группы в `content.json`: `grid2`, `solo`, `row2` (два вертикальных фото в ряд на всю высоту), `mosaic`.
- Слайд = коллаж дня, группа или одиночное фото; нумерация считается в `app.js`.

## Видео (ФИНАЛ, 2026-12-10)
- Ролик без текста (кроме титульного), 14:41, Full HD, музыка из `music/` (в git не входит, как и `*.mp4`).
- `scripts/make_video.py` — кадры из слайдов презентации и беззвучное `Yakutia_2026.mp4` (время: 1 фото 3 с, 2–3 фото 4 с, 4–5 фото 5 с, карты 5 с, титул 3 с, слайд 2 — 5 с). Порядок слайдов берёт `scripts/video_slides.js` из `app.js`.
- `scripts/add_music.py` — список отрезков музыки (с/до секунды в песне), переходы 2,5 с. Нужен `ffmpeg`. Результат: `Yakutia_2026_FINAL.mp4` (переименовать из `Yakutia_2026_music.mp4`).
- Веб-копия (~248 МБ, crf 25): `Yakutia_2026_web.mp4`, лежит в Cloudflare R2, bucket `yakutia-2026-video`; страница плеера `site/video.html`, адрес https://yakutia-2026.pages.dev/video. Перезалив: `cd site && npx wrangler r2 object put yakutia-2026-video/Yakutia_2026.mp4 --file ../Yakutia_2026_web.mp4 --content-type video/mp4 --remote`.

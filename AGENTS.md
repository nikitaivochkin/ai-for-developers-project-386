# Работа с календарём звонков

Запускайте команды из корня репозитория. Версии инструментов задаёт `mise.toml`. При первом запуске выполните `mise trust`, `mise install` и `mise run setup`. Последняя команда устанавливает зависимости из lock-файлов и подключает Git-хуки hk.

| Задача | Команда |
| --- | --- |
| Запустить фронтенд и бэкенд в фоне | `mise run dev` |
| Проверить состояние серверов | `mise daemons status` |
| Остановить серверы | `mise daemons stop` |
| Проверить код линтерами | `mise run lint` |
| Проверить форматирование | `mise run format-check` |
| Проверить типы | `mise run typecheck` |
| Собрать фронтенд | `mise run build` |
| Запустить pytest | `mise run test` |
| Выполнить все проверки для push | `mise run check` |

Коммиты оформляйте по Conventional Commits. Используйте формат `тип(область): описание` или `тип: описание`. Примеры — `feat(calendar): add meeting types`, `fix: reject overlapping slots`, `chore: scaffold frontend and backend`.

Требования к бронированию и генерации API описаны в [README.md](README.md). Проверки проекта находятся в `.github/workflows/check.yml`. Файл `hexlet-check.yml` поддерживает Хекслет.

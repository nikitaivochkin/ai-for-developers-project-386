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
| Запустить pytest и Vitest | `mise run test` |
| Выполнить все проверки для push | `mise run check` |

Коммиты оформляйте по Conventional Commits. Используйте формат `тип(область): описание` или `тип: описание`. Примеры — `feat(calendar): add meeting types`, `fix: reject overlapping slots`, `chore: scaffold frontend and backend`.

Требования к бронированию и генерации API описаны в [README.md](README.md). Проверки проекта находятся в `.github/workflows/check.yml`. Файл `hexlet-check.yml` поддерживает Хекслет.

## Agent skills

### Engineering principles

Перед написанием, изменением или ревью кода фронтенда и бэкенда обязательно прочитайте [инженерные принципы](agents/rules/engineering-principles.md). Руководствуйтесь ими при выборе реализации и проверке результата.

### Issue tracker

Задачи и спецификации ведём в GitHub Issues. См. [правила работы с задачами](docs/agents/issue-tracker.md).

### Triage labels

Для разбора задач используем пять стандартных меток. См. [значения меток](docs/agents/triage-labels.md).

### Domain docs

У фронтенда и бэкенда календаря общий глоссарий и общий каталог архитектурных решений. См. [правила работы с документацией](docs/agents/domain.md).

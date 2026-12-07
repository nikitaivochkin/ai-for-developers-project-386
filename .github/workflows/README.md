# Automatic tests

After completing all the steps in the project, automatic tests will become available to you. Tests are run on each commit - once all tasks in the Hexlet interface are completed, make a commit, and the tests will run automatically.

The hexlet-check.yml file is responsible for running these tests - do not delete this file, edit it, or rename the repository.

## Релизы календаря

Release Please обрабатывает изменения в `master`. Перед первым запуском в
Settings → Actions → General → Workflow permissions включите **Allow GitHub
Actions to create and approve pull requests**. Права по умолчанию можно оставить
для чтения. Для повторного запуска выберите **Actions → Release Please → Run
workflow → master**.

Исходная версия календаря — `0.1.0` в `.release-please-manifest.json`.
Первый changelog учитывает коммиты после `bootstrap-sha` из
`release-please-config.json` (состояние проекта до реализации календаря).
Для следующих версий Release Please использует историю с предыдущего выпуска.
Коммит `fix` увеличивает patch, `feat` — minor. Например, после исходной версии
один `fix` даст `0.1.1`, а следующий `feat` обновит тот же PR до `0.2.0`.

В релизном PR проверьте версию, `CHANGELOG.md` и результат **Project checks**
для последнего коммита. Push с репозиторным `GITHUB_TOKEN` не запускает
проверки автоматически. Когда Release Please создаёт или обновляет PR,
workflow явно вызывает `check.yml` с `workflow_dispatch` для его ветки.
В результате `mise run check` выполняется на SHA головы PR. Если проверку
нужно повторить отдельно, выберите релизную ветку при ручном запуске
**Project checks**.

После слияния PR следующий запуск Release Please публикует GitHub Release
с тегом `v<версия>`. Для проверки сопоставьте SHA тега с коммитом слияния,
а заметки выпуска — с разделом этой версии в принятом changelog.
Повторный запуск на том же коммите сохраняет единственный выпуск этой версии.

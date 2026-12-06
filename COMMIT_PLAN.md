# План коммитов по этапам

В проекте этапы разделены по файлам, чтобы историю можно было сохранить
отдельными Conventional/Scoped Commits. Команды выполнять из корня проекта.

1. **Этап 1 — промежуточное представление:**
   `git add src/vm36/spec.py src/vm36/models.py src/vm36/assembler.py tests/test_assembler.py examples/specification_vectors.json`
   `git commit -m "feat(assembler): add JSON parser and intermediate representation"`
2. **Этап 2 — машинный код:**
   `git add src/vm36/codec.py tests/test_codec.py`
   `git commit -m "feat(codec): encode and decode variant 36 machine instructions"`
3. **Этап 3 — память и базовый интерпретатор:**
   `git add src/vm36/memory.py src/vm36/interpreter.py src/vm36/cli.py src/vm36/__init__.py src/vm36/__main__.py tests/test_interpreter.py tests/test_memory.py examples/copy_array.json`
   `git commit -m "feat(interpreter): add unified memory and load-store operations"`
4. **Этап 4 — АЛУ:**
   `git add src/vm36/alu.py tests/test_alu.py`
   `git commit -m "feat(alu): implement unary negation instruction"`
5. **Этап 5 — тестовая задача и примеры:**
   `git add examples/negate_vector.json examples/negate_example_2.json examples/negate_example_3.json tests/test_examples.py`
   `git commit -m "feat(examples): solve six-element vector task and add sample programs"`
6. **Документация и запуск:**
   `git add README.md .gitignore .flake8 Makefile run.bat run.sh pyproject.toml requirements.txt COMMIT_PLAN.md`
   `git commit -m "docs(readme): document variant 36 implementation and test results"`

Перед первым коммитом настройте имя и email, которые используются в GitHub:

```powershell
git config user.name "ВАШЕ ИМЯ"
git config user.email "ВАШ EMAIL ИЗ GITHUB"
```

После всех коммитов создайте новый публичный репозиторий GitHub и выполните:

```powershell
git remote add origin https://github.com/<ваш-пользователь>/mirea-vm36.git
git push -u origin main
```

На странице опубликованного README нажмите `Ctrl+P`, сохраните страницу в PDF
и загрузите в СДО PDF-файл и ссылку на репозиторий.

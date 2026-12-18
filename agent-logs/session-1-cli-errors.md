 ▐▛███▛█   Claude Code v2.1.352
▝▜██████▀  Opus 5.5 · Claude Pro
 ▝▝   ▝▝   ~\Downloads\recipe-assistant-repo

▎ [✻] [✻] [✻] · Share Claude Code and earn $10 in usage credits · /passes

>  Прочитай CLAUDE.md и src/cli.py. Сейчас при ошибке LLM (src.llm.LLMError)    
  CLI выводит traceback. Сделай так, чтобы печаталось короткое понятное         
  сообщение и программа завершалась с кодом 1. Добавь тест в tests/. Не трогай  
  другие файлы. Запусти python -m pytest.Прочитай CLAUDE.md и src/cli.py.       
  Сейчас при ошибке LLM (src.llm.LLMError) CLI выводит traceback. Сделай так,   
  чтобы печаталось короткое понятное сообщение и программа завершалась с кодом  
  1. Добавь тест в tests/. Не трогай другие файлы. Запусти python -m pytest.    

  Ran 2 shell commands · 1 failed (ctrl+o to expand)

● В src/cli.py я оборачу вызов pipeline.run в try/except LLMError, выведу
  короткое сообщение в stderr и вернусь с кодом 1; тест добавлю в
  tests/test_cli.py. · summary

● Update(src\cli.py)
  ⎿  Added 5 lines, removed 1 line
      16      p.add_argument("--lang", default="en", help="language of ti
          tle and steps")
      17      args = p.parse_args(argv)
      18 
      19 -    res = pipeline.run(args.ingredients, args.time, args.diet, 
         -args.lang)                                                     
      19 +    try:                                                       
      20 +        res = pipeline.run(args.ingredients, args.time, args.di
         +et, args.lang)                                                 
      21 +    except LLMError as e:                                      
      22 +        print(f"Error: LLM request failed: {e}", file=sys.stder
         +r)                                                             
      23 +        return 1                                               
      24      if res.recipe is None:
      25          print("No recipe: " + "; ".join(res.violations))
      26          return 1

● Update(src\cli.py)
  ⎿  Added 1 line
       5  import sys
       6 
       7  from src import pipeline
       8 +from src.llm import LLMError                                   
       9  from src.validate import DIET_FORBIDDEN
      10 
      11 

● Write(tests\test_cli.py)
  ⎿  Wrote 14 lines to tests\test_cli.py
       1 from src import cli, pipeline
       2 from src.llm import LLMError
       3 
       4 
       5 def test_cli_llm_error_prints_message_and_returns_1(monkeypatch,
          capsys):
       6     def boom(*args, **kwargs):
       7         raise LLMError("GEMINI_API_KEY is not set")
       8 
       9     monkeypatch.setattr(pipeline, "run", boom)
     … +5 lines (ctrl+o to expand)

  Ran 1 shell command (ctrl+o to expand)

● Готово: теперь при ошибке LLM CLI печатает одну строку вместо traceback и
  завершается с кодом 1. python -m pytest: 25 passed.

  Что изменено:
  - src/cli.py: вызов pipeline.run(...) обёрнут в try/except LLMError. При
    ошибке в stderr печатается, например, Error: LLM request failed: 
    GEMINI_API_KEY is not set, и main возвращает 1. Код выхода задаёт уже
    существующий sys.exit(main()).
  - tests/test_cli.py (новый файл): тест подменяет pipeline.run функцией,
    которая выбрасывает LLMError. Он проверяет, что код возврата равен 1,
    сообщение есть в stderr, а слова Traceback там нет.

  Другие файлы я не трогал. По правилам CLAUDE.md после значимой сессии нужно
  сохранять лог в agent-logs/, но вы просили не менять ничего, кроме этих
  файлов, поэтому лог я не создавал. Коммит тоже не делал.

✻ Cooked for 20s · done 17:48
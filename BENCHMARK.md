# Kontrolowany benchmark wnioskowania

Ten eksperyment porównuje trzy strategie przy ograniczonym budżecie pytań.
Świat ukrywa jedną z 26 reguł będących koniunkcją literałów dla trzech cech
binarnych (np. `x0 and not x2`). Strategia może zapytać o etykietę dowolnego
wektora cech, ale po każdym pytaniu widzi wyłącznie odpowiedź oracle'a.

## Uruchomienie

Wymagany jest wyłącznie Python 3.10+; nie są używane pakiety zewnętrzne,
modele ani płatne API.

```bash
python benchmarks/hidden_rules.py
python -m unittest discover -s tests -v
```

## Co mierzymy

Wynikiem jest odsetek prób, w których strategia jednoznacznie odzyskała
ukrytą regułę po danym budżecie zapytań. Każda próba jest weryfikowana przez
deterministyczny enumerator: zachowuje tylko hipotezy zgodne ze wszystkimi
odpowiedziami oracle'a. Stałe ziarna sprawiają, że strategia losowa daje
powtarzalny wynik.

Strategie:

* `lexicographic` — pyta w stałej kolejności;
* `random` — wybiera niewidziane wejścia z 20 stałymi ziarnami;
* `max_disagreement` — wybiera pytanie możliwie najlepiej dzielące bieżący
  zbiór zgodnych hipotez.

## Interpretacja i ograniczenia

Strategia maksymalnego rozbieżności zwykle szybciej zawęża małą, dokładnie
określoną przestrzeń hipotez. Nie oznacza to ogólnej przewagi „rozumowania”:
zna ona klasę reguł, a świat jest bezszumny i ma tylko trzy cechy. Benchmark
nie mierzy prawdziwości wiedzy, kreatywności, bezpieczeństwa ani możliwości
modelu językowego. Dla uczciwszych porównań należałoby dodać szum, inne klasy
reguł, większe przestrzenie wejść i koszt obliczeń — nadal z niezależnym
deterministycznym weryfikatorem.

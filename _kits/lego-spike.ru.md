---
name: LEGO® SPIKE™ Prime / Essential / Robot Inventor
title: Приложение для LEGO SPIKE Prime, Essential и Robot Inventor в браузере, бесплатно
description: Программирование хаба LEGO SPIKE Prime (45678), SPIKE Essential (45345) и Robot Inventor (51515) блоками из Chrome, датчики в реальном времени. SPIKE Essential ездит вживую от джойстика. Открывает файлы LEGO .llsp3.
h1: LEGO SPIKE и Robot Inventor в браузере
sim: spike
art: spike
status: beta
tested: Хаб Robot Inventor с Pybricks 4.1.3: подключение, средний мотор, датчик силы
---
ZiBrick подключается к хабу SPIKE по Bluetooth с родной прошивкой LEGO. У Robot Inventor (51515) тот же хаб. Приложение превращает программу из блоков в MicroPython и запускает её на хабе Prime. Хаб SPIKE Essential работает по другому протоколу LEGO (Powered Up) и управляется вживую, как Technic Hub.

## Что работает

- Программы из блоков и плитки-картинки: Prime выполняет их на самом хабе, SPIKE Essential через приложение.
- SPIKE Essential: езда вживую джойстиком, клавиатурой или геймпадом, вкладка «Моторы», удержание курса по гироскопу хаба.
- Датчики и батарея в реальном времени: цвета, расстояния, силы, наклон хаба.
- Программы из приложений LEGO (`.llsp3`, `.llsp`, `.lms`) открываются и превращаются в блоки ZiBrick; экспорт обратно в `.llsp3`.
- SPIKE Prime с бесплатной прошивкой Pybricks: езда вживую джойстиком, клавиатурой или геймпадом, как у других наборов.

## Как подключить

1. Включи хаб центральной кнопкой, потом нажми кнопку Bluetooth: огонёк замигает.
2. Включи Bluetooth. Сопрягать в настройках не нужно.
3. Открой [zibrick.app](https://zibrick.app), выбери SPIKE Prime / Robot Inventor или SPIKE Essential, нажми **Подключить → Bluetooth LE** и выбери хаб.

## Браузеры

- **Android:** Chrome.
- **Компьютер:** Chrome или Edge.
- **iPhone / iPad:** бесплатный браузер Bluefy.

## Вопросы

### Почему у SPIKE Prime с родной прошивкой нет джойстика?

В протоколе LEGO для хаба Prime нет команд моторам вживую, только программы. Для езды вживую поставь Pybricks (code.pybricks.com).

### Откроются мои проекты из SPIKE App?

Проекты из словесных блоков открываются кнопкой **Открыть** на вкладке «Программы». Блоки без пары ZiBrick помечает; проекты на Python пока не переносятся.

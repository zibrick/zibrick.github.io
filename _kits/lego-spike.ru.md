---
name: LEGO® SPIKE™ Prime / Essential / Robot Inventor
title: Приложение для LEGO SPIKE Prime, Essential и Robot Inventor в браузере — бесплатно
description: Программирование хаба LEGO SPIKE Prime (45678), SPIKE Essential (45345) и Robot Inventor (51515) блоками из Chrome, датчики в реальном времени. SPIKE Essential ездит вживую от джойстика. Открывает файлы LEGO .llsp3.
h1: LEGO SPIKE и Robot Inventor в браузере
sim: spike
art: spike
status: beta
---
ZiBrick подключается к хабу SPIKE по Bluetooth с родной прошивкой LEGO. У Robot Inventor (51515) тот же хаб. Приложение превращает программу из блоков в MicroPython и запускает её на хабе Prime. Хаб SPIKE Essential работает по другому протоколу LEGO (Powered Up) и управляется вживую, как Technic Hub.

## Что работает

- Программы из блоков и плитки-картинки: на хабе Prime выполняются на самом хабе, у SPIKE Essential — в приложении.
- SPIKE Essential: езда вживую джойстиком, клавиатурой или геймпадом, вкладка «Моторы», удержание курса по гироскопу хаба.
- Датчики и батарея в реальном времени: цвета, расстояния, силы, наклон хаба.
- Программы из приложений LEGO (`.llsp3`, `.llsp`, `.lms`) открываются и превращаются в блоки ZiBrick; экспорт обратно в `.llsp3`.
- SPIKE Prime с бесплатной прошивкой Pybricks — езда вживую джойстиком, клавиатурой или геймпадом, как у других наборов.

## Как подключить

1. Включите хаб центральной кнопкой, потом нажмите кнопку Bluetooth: огонёк замигает.
2. Включите Bluetooth. Сопрягать в настройках не нужно.
3. Откройте [zibrick.app](https://zibrick.app), выберите SPIKE Prime / Robot Inventor или SPIKE Essential, нажмите **Подключить → Bluetooth LE** и выберите хаб.

## Браузеры

- **Android:** Chrome.
- **Компьютер:** Chrome или Edge.
- **iPhone / iPad:** бесплатный браузер Bluefy.

## Вопросы

### Почему у SPIKE Prime с родной прошивкой нет джойстика?

В протоколе LEGO для хаба Prime нет команд моторам вживую, только программы. Для езды вживую поставьте Pybricks (code.pybricks.com).

### Откроются мои проекты из SPIKE App?

Проекты из словесных блоков открываются кнопкой **Открыть** на вкладке «Программы». Блоки без пары помечаются; проекты на Python пока не переносятся.

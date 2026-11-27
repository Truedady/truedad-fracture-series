# Промпт для Google Flow — CS2 Skin Replacer (V2V, Omni 1.2 Flash)

## 1. Source CS2 Video
Исходное видео с терминалом «Мёртвая рука» (b7bdf978-11276.mp4, 2560×1440, 9 с).

## 2. Skin Reference Images (4 из 4)
1. `1_ekran_celikom.png` — весь экран целиком (главный референс)
2. `2_verhniy_ryad_11.png` — верхний ряд из 11 предметов (крупно)
3. `3_nizhniy_ryad_7.png` — нижний ряд из 7 предметов (крупно)
4. `4_terminal_krupno.png` — терминал с эмблемой крупным планом

## Skin Name
```
Winter Terminal «Ледяная лапа» (Ice Paw) — full screen replacement
```

## Additional Instructions (полная версия)
Новая картинка с первого до последнего кадра — без перехода и морфинга.
```
The winter screen must be visible from the very FIRST frame to the LAST frame. NO transition, NO morphing, NO gradual change, NO fade from the old screen. The old "Мёртвая рука" terminal, desk, ashtray and old skins must never appear in any frame. Use the source video ONLY for camera, timing and mouse cursor motion.

Show the winter terminal screen from the reference images for the whole video. Keep the exact same camera, framing, 16:9 layout and timing as the source: the mouse cursor moves along exactly the same path at the same speed. Nothing else moves, zooms or shifts.

SCENE: the winter desk from refs 1 and 2: frost-covered black terminal case with orange latch and a round white sticker with an ice snow-leopard paw print (ref 4), hot cocoa mugs with marshmallows, tangerines, fir branches with red berries, red knitted scarf, gift box, Christmas fairy lights, frosted AK magazine, pistol, bullets, snow dust on the wood. Soft steam rising from the cocoa mugs, gently blinking fairy lights, slow light snowfall in the upper half.

UI: CS2 interface pixel-aligned with the source. Texts exactly as in ref 1: title "Активировать терминал", subtitle "Активировать Неактивный терминал «Ледяная лапа»". The 18 item tiles exactly as in ref 3, same positions, rarity bars (blue, purple, pink, red, gold) and names. Buttons, dropdown and bottom panel unchanged.

STYLE: Counter-Strike 2 Source 2 render, sharp, no blur, no flicker, no warping of text, identical static image in every frame except the cursor and small ambient effects.
```

## Additional Instructions (короткая версия, если поле ограничено)
```
Winter screen from the references must be shown from the FIRST frame to the LAST: no transition, no morphing, no fade, the old terminal never appears. Use the source only for camera, timing and the exact mouse cursor path. Frosted terminal with ice paw emblem, cocoa, tangerines, fir branches, fairy lights, light snow. Title "Активировать Неактивный терминал «Ледяная лапа»". All 18 item tiles exactly as in ref 3. Sharp CS2 render, static image, no flicker, no text warping.
```

## Настройки
- Video Quality: **720p**
- Number of variations: 2–3, потом выбрать лучший

## Если интерфейс всё равно остался старым
V2V-модель часто сохраняет надписи и плитки интерфейса. Тогда интерфейс накладывается кодом:
`python3 tools/composite.py FLOW.mp4 ORIGINAL.mp4 OUT.mp4 tools/layers`
Сцена берётся из Flow, заголовок и нижняя панель — точно с рендера, курсор — из оригинального видео.

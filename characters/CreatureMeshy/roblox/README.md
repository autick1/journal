# Существо: риг для полноценной анимации (Roblox R15 + когти, уши, носки)

![](poses.png)

Покой · рык (когти сжаты, уши прижаты, руки в стороны) · замах лапой · присед.

## Что в модели (`Creature_R15.fbx`)
- **Скелет R15** (Root → HumanoidRootPart → LowerTorso → UpperTorso → Head, руки, ноги): Studio
  импортирует модель как персонажа с Humanoid — работают Animation Editor, стандартные анимации, ходьба.
- **Когти**: `LeftFinger1..3_1..3`, `RightFinger1..3_1..3` — по 3 когтя на лапе, каждый из 3 фаланг.
- **Уши**: `LeftEar1/LeftEar2`, `RightEar1/RightEar2` — взмах, прижатие, подёргивание.
- **Носки**: `LeftToe`, `RightToe` — перекат стопы.
- 15 частей (MeshPart), ~5 700 треугольников, плавные веса на суставах, ≤ 4 влияний на вершину.
- Рост ~8 стадов, лицо смотрит в −Z. Исходная поза — шаг (одна нога отставлена), как у модели.

## Как поставить
1. Studio → **Import 3D** → `Creature_R15.fbx` (Rig Type: **R15**; если рост не ~8 стадов — поправь Scale).
2. `CreatureNPC.server.lua` → **Script внутри модели**: красит кожу, прячет HumanoidRootPart, водит к игроку.
3. `CreatureBody.client.lua` → **LocalScript** в `StarterPlayer > StarterPlayerScripts`: живое тело
   (дыхание, звериная походка, бег, когти, уши, хватание игрока) — без ID анимаций.
4. **Play**. Если ноги в полу / над полом — подправь `Humanoid.HipHeight` (≈ 3.5–4).

## Свои анимации
- **Roblox**: Avatar → **Animation Editor** → выбери модель — видны все кости, включая фаланги когтей и уши.
  Сохрани анимацию (Publish to Roblox) и проигрывай через `Animator:LoadAnimation`. Отключи
  `CreatureBody.client.lua`, иначе он перебивает анимацию каждый кадр.
- **Blender**: открой `../Creature_R15.blend` — та же модель с готовым скелетом и весами; анимируй и
  экспортируй FBX с анимацией, затем в Animation Editor → Import → FBX Animation.

Пересборка рига: `python ../creature_rig.py -- model.glb out_dir pose`.

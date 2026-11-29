# Супермаркет — 34 предмета для Roblox

![](renders/overview.png)

Всё построено с нуля (`build_supermarket.py`, библиотека — из `../HotelSet/build_hotel_set.py`).
Каждый предмет — отдельная модель из деталей (MeshPart), весь набор ~83 000 треугольников, самая
тяжёлая деталь < 5 000. Текстур нет: материалы и цвета ставит `SupermarketSetup.server.lua`
(металл, пластик, стекло, неон, дерево, картон, резина; товары — яркий пластик).

| Ряд | Предметы |
|---|---|
| Торговый зал | `ShelfGrocery` (бакалея), `ShelfDrinks` (напитки), `ShelfHousehold` (бытовая химия и туалетная бумага), `ShelfCorner` (угловой со снеками), `FridgeDoors` (холодильник на 3 двери), `DeliCase` (открытая витрина), `FruitStand` (фруктовая горка), `BreadRack` (стеллаж «Хлеб») |
| Кассы и промо | `CheckoutLong`, `CheckoutSmall` (кассы с лентой, мониторами, терминалом), `ShoppingCart`, `ShoppingBasket`, `PromoStand` («АКЦИЯ! %»), `ChipsStand` («Скидка!»), `ABoard` («Лучшая цена!»), `SecurityGate` (антикражные ворота), `BasketStack` (стопка корзин) |
| Холод и зал | `ScaleStand` (весы), `FreezerBlue`, `FreezerIceCream` (морозильные лари), `MiniFridge`, `TrashBin`, `Bench`, `PlantPot`, `Totem` |
| Склад и вывески | `PalletBoxes`, `MetalShelf`, `PalletJack`, `HandTruck`, `StaffDoor`, `ExitSign` («ВЫХОД»), `HangingSign` («СУПЕРМАРКЕТ»), `Poster` («БОЛЬШИЕ СКИДКИ %»), `CCTV` |

## Что оживает в игре
- **Двери холодильников** (`FridgeDoors`, `MiniFridge`) и **служебная дверь** — открываются по E;
- **крышки морозильных ларей** — сдвигаются вбок по E;
- **камера наблюдения** — медленно поворачивается, «осматривая» зал;
- **антикражные ворота** — мигают красным, когда рядом игрок;
- **холодильники, витрина, лари** — подсвечены изнутри (неон + свет).

## Как добавить
1. Studio → **Import 3D** → нужные `.fbx` из `roblox/` (File Dimensions = **Meters**).
2. Один Script `SupermarketSetup.server.lua` → в **ServerScriptService**.
   (Если в игре уже стоит `HotelSetup.server.lua` из гостиничного набора — нужен только один из них
   для своего набора; оба могут работать вместе.)
3. **Play**.

Цвета — таблица `PALETTE` в начале скрипта. `models/*.glb` и `Supermarket.blend` — те же модели для Blender.
Пересборка: `python build_supermarket.py -- out_dir render`

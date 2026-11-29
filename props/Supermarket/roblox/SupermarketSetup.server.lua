--[[
	Супермаркет — настройка в Roblox (файл сгенерирован build_supermarket.py).

	Положи этот Script в ServerScriptService (один на весь набор).
	Скрипт находит в Workspace все импортированные предметы набора и:
	  * ставит материалы и цвета каждой детали (дерево, бархат, латунь, стекло, кирпич...);
	  * закрепляет детали (Anchored);
	  * двери шкафа и комнаты открываются, ящики комода и тумбочки выдвигаются (подсказка E);
	  * часы показывают текущее время, маятник качается;
	  * паровой котёл: вентиль крутится (E), стрелка манометра дрожит и подскакивает, из трубы дым;
	  * шкаф для ключей: E у ключа — ключ снимается с крючка и попадает в инвентарь (Tool «Ключ 205», атрибут Room = 205);
	  * звонок портье: нажатие (E или клик) — кнопка уходит вниз и пружинит, купол дрожит, звучит BELL_SOUND;
	  * в камине горит огонь, лампы, бра и люстра светят, на банкетку можно сесть.
	Предметы, добавленные в Workspace позже (копии), настраиваются автоматически.
]]

local OPEN_ANGLE = 95        -- угол открывания дверей, градусы
local TIME = 0.6             -- скорость анимации, секунды
local BELL_SOUND = ""        -- звук звонка: "rbxassetid://ID" из Toolbox (Audio). Пусто — без звука
local TIME_ZONE = 3          -- часовой пояс для часов: Москва = 3. nil = время сервера (UTC)

-- ключ = { материал, цвет, прозрачность, отражение }
local PALETTE = {
	Wood = { Enum.Material.Wood, Color3.fromRGB(88, 38, 27), 0, 0 },
	WoodDark = { Enum.Material.Wood, Color3.fromRGB(56, 24, 17), 0, 0 },
	Fabric = { Enum.Material.Fabric, Color3.fromRGB(122, 22, 34), 0, 0 },
	FabricDark = { Enum.Material.Fabric, Color3.fromRGB(72, 14, 24), 0, 0 },
	Brass = { Enum.Material.Metal, Color3.fromRGB(196, 140, 72), 0, 0 },
	Iron = { Enum.Material.Metal, Color3.fromRGB(52, 50, 48), 0, 0 },
	Glass = { Enum.Material.Glass, Color3.fromRGB(190, 200, 205), 0.7, 0 },
	Mirror = { Enum.Material.Glass, Color3.fromRGB(185, 192, 198), 0.1, 0.6 },
	Leaf = { Enum.Material.LeafyGrass, Color3.fromRGB(38, 66, 34), 0, 0 },
	Terracotta = { Enum.Material.Slate, Color3.fromRGB(150, 78, 52), 0, 0 },
	Soil = { Enum.Material.Ground, Color3.fromRGB(48, 34, 24), 0, 0 },
	Shade = { Enum.Material.Fabric, Color3.fromRGB(226, 192, 150), 0, 0 },
	Leather = { Enum.Material.Leather, Color3.fromRGB(62, 36, 46), 0, 0 },
	Strap = { Enum.Material.Leather, Color3.fromRGB(122, 70, 40), 0, 0 },
	Brick = { Enum.Material.Brick, Color3.fromRGB(122, 56, 40), 0, 0 },
	Mortar = { Enum.Material.Concrete, Color3.fromRGB(40, 30, 26), 0, 0 },
	Log = { Enum.Material.Wood, Color3.fromRGB(66, 44, 30), 0, 0 },
	Fire = { Enum.Material.Neon, Color3.fromRGB(255, 140, 40), 0.25, 0 },
	Paper = { Enum.Material.SmoothPlastic, Color3.fromRGB(232, 220, 196), 0, 0 },
	Black = { Enum.Material.SmoothPlastic, Color3.fromRGB(22, 18, 16), 0, 0 },
	Canvas = { Enum.Material.SmoothPlastic, Color3.fromRGB(90, 90, 80), 0, 0 },
	Rug = { Enum.Material.Fabric, Color3.fromRGB(110, 20, 28), 0, 0 },
	Wax = { Enum.Material.SmoothPlastic, Color3.fromRGB(236, 228, 206), 0, 0 },
	Flame = { Enum.Material.Neon, Color3.fromRGB(255, 190, 90), 0.1, 0 },
	Ink = { Enum.Material.SmoothPlastic, Color3.fromRGB(72, 30, 20), 0, 0 },
	Rust = { Enum.Material.CorrodedMetal, Color3.fromRGB(74, 36, 30), 0, 0 },
	RedPaint = { Enum.Material.CorrodedMetal, Color3.fromRGB(150, 24, 20), 0, 0 },
	Hidden = { Enum.Material.SmoothPlastic, Color3.fromRGB(0, 0, 0), 1, 0 },
	ShelfMetal = { Enum.Material.Metal, Color3.fromRGB(206, 208, 212), 0, 0 },
	DarkMetal = { Enum.Material.Metal, Color3.fromRGB(58, 60, 64), 0, 0 },
	Laminate = { Enum.Material.SmoothPlastic, Color3.fromRGB(150, 154, 160), 0, 0 },
	Rubber = { Enum.Material.Rubber, Color3.fromRGB(34, 34, 37), 0, 0 },
	WoodLight = { Enum.Material.WoodPlanks, Color3.fromRGB(176, 126, 78), 0, 0 },
	Cardboard = { Enum.Material.Cardboard, Color3.fromRGB(188, 143, 94), 0, 0 },
	Tape = { Enum.Material.SmoothPlastic, Color3.fromRGB(150, 110, 70), 0, 0 },
	RedPlastic = { Enum.Material.Plastic, Color3.fromRGB(205, 30, 32), 0, 0 },
	YellowPaint = { Enum.Material.Plastic, Color3.fromRGB(245, 190, 30), 0, 0 },
	White = { Enum.Material.SmoothPlastic, Color3.fromRGB(240, 240, 238), 0, 0 },
	SignGreen = { Enum.Material.Neon, Color3.fromRGB(30, 150, 70), 0, 0 },
	Screen = { Enum.Material.Neon, Color3.fromRGB(40, 90, 170), 0, 0 },
	Glow = { Enum.Material.Neon, Color3.fromRGB(225, 240, 255), 0.2, 0 },
	FreezerBlue = { Enum.Material.SmoothPlastic, Color3.fromRGB(90, 130, 200), 0, 0 },
	Bread = { Enum.Material.SmoothPlastic, Color3.fromRGB(196, 136, 72), 0, 0 },
	PotWhite = { Enum.Material.Plastic, Color3.fromRGB(236, 234, 228), 0, 0 },
	ProdRed = { Enum.Material.SmoothPlastic, Color3.fromRGB(214, 44, 40), 0, 0 },
	ProdBlue = { Enum.Material.SmoothPlastic, Color3.fromRGB(40, 96, 205), 0, 0 },
	ProdGreen = { Enum.Material.SmoothPlastic, Color3.fromRGB(52, 162, 66), 0, 0 },
	ProdYellow = { Enum.Material.SmoothPlastic, Color3.fromRGB(244, 204, 42), 0, 0 },
	ProdOrange = { Enum.Material.SmoothPlastic, Color3.fromRGB(242, 124, 30), 0, 0 },
	ProdPurple = { Enum.Material.SmoothPlastic, Color3.fromRGB(132, 62, 172), 0, 0 },
	ProdWhite = { Enum.Material.SmoothPlastic, Color3.fromRGB(238, 238, 240), 0, 0 },
	ProdBrown = { Enum.Material.SmoothPlastic, Color3.fromRGB(120, 70, 40), 0, 0 },
	FruitRed = { Enum.Material.SmoothPlastic, Color3.fromRGB(200, 28, 30), 0, 0 },
	FruitGreen = { Enum.Material.SmoothPlastic, Color3.fromRGB(120, 190, 50), 0, 0 },
	FruitOrange = { Enum.Material.SmoothPlastic, Color3.fromRGB(248, 140, 20), 0, 0 },
	FruitYellow = { Enum.Material.SmoothPlastic, Color3.fromRGB(250, 220, 60), 0, 0 }
}

-- деталь -> ключ палитры
local PARTS = {
	["ShelfGrocery_Body"] = "ShelfMetal",
	["ShelfGrocery_Holes"] = "DarkMetal",
	["ShelfGrocery_Labels"] = "White",
	["ShelfGrocery_PriceTags"] = "YellowPaint",
	["ShelfGrocery_P_ProdWhite"] = "ProdWhite",
	["ShelfGrocery_P_ProdPurple"] = "ProdPurple",
	["ShelfGrocery_P_ProdRed"] = "ProdRed",
	["ShelfGrocery_P_ProdYellow"] = "ProdYellow",
	["ShelfGrocery_P_ProdGreen"] = "ProdGreen",
	["ShelfGrocery_P_ProdOrange"] = "ProdOrange",
	["ShelfGrocery_P_ProdBlue"] = "ProdBlue",
	["ShelfDrinks_Body"] = "ShelfMetal",
	["ShelfDrinks_Holes"] = "DarkMetal",
	["ShelfDrinks_Labels"] = "White",
	["ShelfDrinks_PriceTags"] = "YellowPaint",
	["ShelfDrinks_P_ProdWhite"] = "ProdWhite",
	["ShelfDrinks_P_ProdRed"] = "ProdRed",
	["ShelfDrinks_P_ProdGreen"] = "ProdGreen",
	["ShelfDrinks_P_ProdBlue"] = "ProdBlue",
	["ShelfDrinks_P_ProdPurple"] = "ProdPurple",
	["ShelfDrinks_P_ProdOrange"] = "ProdOrange",
	["ShelfDrinks_P_ProdYellow"] = "ProdYellow",
	["ShelfHousehold_Body"] = "ShelfMetal",
	["ShelfHousehold_Holes"] = "DarkMetal",
	["ShelfHousehold_Labels"] = "White",
	["ShelfHousehold_PriceTags"] = "YellowPaint",
	["ShelfHousehold_P_ProdWhite"] = "ProdWhite",
	["ShelfHousehold_P_ProdOrange"] = "ProdOrange",
	["ShelfHousehold_P_ProdGreen"] = "ProdGreen",
	["ShelfHousehold_P_ProdRed"] = "ProdRed",
	["ShelfHousehold_P_ProdPurple"] = "ProdPurple",
	["ShelfHousehold_P_ProdBlue"] = "ProdBlue",
	["ShelfCorner_Body"] = "ShelfMetal",
	["ShelfCorner_Holes"] = "DarkMetal",
	["ShelfCorner_Labels"] = "White",
	["ShelfCorner_PriceTags"] = "YellowPaint",
	["ShelfCorner_P_ProdOrange"] = "ProdOrange",
	["ShelfCorner_P_ProdGreen"] = "ProdGreen",
	["ShelfCorner_P_ProdPurple"] = "ProdPurple",
	["ShelfCorner_P_ProdRed"] = "ProdRed",
	["ShelfCorner_P_ProdBlue"] = "ProdBlue",
	["ShelfCorner_P_ProdYellow"] = "ProdYellow",
	["FridgeDoors_Body"] = "DarkMetal",
	["FridgeDoors_Header_Glow"] = "Glow",
	["FridgeDoors_Back_Glow"] = "Glow",
	["FridgeDoors_Shelves"] = "ShelfMetal",
	["FridgeDoors_P_ProdWhite"] = "ProdWhite",
	["FridgeDoors_P_ProdOrange"] = "ProdOrange",
	["FridgeDoors_P_ProdYellow"] = "ProdYellow",
	["FridgeDoors_P_ProdBlue"] = "ProdBlue",
	["FridgeDoors_P_ProdPurple"] = "ProdPurple",
	["FridgeDoors_P_ProdRed"] = "ProdRed",
	["FridgeDoors_P_ProdGreen"] = "ProdGreen",
	["FridgeDoors_Door1"] = "DarkMetal",
	["FridgeDoors_Door1_Glass"] = "Glass",
	["FridgeDoors_Door1_Handle"] = "ShelfMetal",
	["FridgeDoors_Door2"] = "DarkMetal",
	["FridgeDoors_Door2_Glass"] = "Glass",
	["FridgeDoors_Door2_Handle"] = "ShelfMetal",
	["FridgeDoors_Door3"] = "DarkMetal",
	["FridgeDoors_Door3_Glass"] = "Glass",
	["FridgeDoors_Door3_Handle"] = "ShelfMetal",
	["DeliCase_Body"] = "DarkMetal",
	["DeliCase_Body_ShelfMetal"] = "ShelfMetal",
	["DeliCase_Top_Glow"] = "Glow",
	["DeliCase_Back_Glow"] = "Glow",
	["DeliCase_SideGlass"] = "Glass",
	["DeliCase_FrontGlass"] = "Glass",
	["DeliCase_Shelves"] = "ShelfMetal",
	["DeliCase_P_ProdRed"] = "ProdRed",
	["DeliCase_P_ProdOrange"] = "ProdOrange",
	["DeliCase_P_ProdWhite"] = "ProdWhite",
	["DeliCase_P_ProdYellow"] = "ProdYellow",
	["FruitStand_Body"] = "WoodLight",
	["FruitStand_Slats"] = "Bread",
	["FruitStand_Fruit_FruitOrange"] = "FruitOrange",
	["FruitStand_Fruit_FruitYellow"] = "FruitYellow",
	["FruitStand_Fruit_FruitRed"] = "FruitRed",
	["FruitStand_Fruit_FruitGreen"] = "FruitGreen",
	["BreadRack_Body"] = "WoodLight",
	["BreadRack_Bread"] = "Bread",
	["BreadRack_Sign"] = "Black",
	["BreadRack_SignText"] = "White",
	["CheckoutLong_Body"] = "Laminate",
	["CheckoutLong_Body_DarkMetal"] = "DarkMetal",
	["CheckoutLong_Panels"] = "ShelfMetal",
	["CheckoutLong_Belt"] = "Rubber",
	["CheckoutLong_Body_ShelfMetal"] = "ShelfMetal",
	["CheckoutLong_Pos"] = "DarkMetal",
	["CheckoutLong_Screens"] = "Screen",
	["CheckoutSmall_Body"] = "Laminate",
	["CheckoutSmall_Body_DarkMetal"] = "DarkMetal",
	["CheckoutSmall_Panels"] = "ShelfMetal",
	["CheckoutSmall_Belt"] = "Rubber",
	["CheckoutSmall_Body_ShelfMetal"] = "ShelfMetal",
	["CheckoutSmall_Pos"] = "DarkMetal",
	["CheckoutSmall_Screens"] = "Screen",
	["ShoppingCart_Frame"] = "ShelfMetal",
	["ShoppingCart_Handle"] = "RedPlastic",
	["ShoppingCart_Wheels"] = "Rubber",
	["ShoppingBasket_Basket"] = "RedPlastic",
	["ShoppingBasket_Slots"] = "Black",
	["ShoppingBasket_Handles"] = "Black",
	["PromoStand_Base"] = "ShelfMetal",
	["PromoStand_Board"] = "RedPlastic",
	["PromoStand_Text"] = "White",
	["PromoStand_Star"] = "YellowPaint",
	["ChipsStand_Body"] = "ShelfMetal",
	["ChipsStand_P_ProdRed"] = "ProdRed",
	["ChipsStand_P_ProdGreen"] = "ProdGreen",
	["ChipsStand_P_ProdOrange"] = "ProdOrange",
	["ChipsStand_P_ProdYellow"] = "ProdYellow",
	["ChipsStand_Header"] = "RedPlastic",
	["ChipsStand_Text"] = "White",
	["ABoard_Frame"] = "ShelfMetal",
	["ABoard_Poster"] = "YellowPaint",
	["ABoard_Rays"] = "ProdOrange",
	["ABoard_Text"] = "RedPlastic",
	["SecurityGate_Body"] = "White",
	["SecurityGate_Base"] = "DarkMetal",
	["SecurityGate_AlarmL"] = "Screen",
	["SecurityGate_AlarmR"] = "Screen",
	["BasketStack_Stand"] = "DarkMetal",
	["BasketStack_Wheels"] = "Rubber",
	["BasketStack_Basket"] = "RedPlastic",
	["BasketStack_Slots"] = "Black",
	["BasketStack_Handles"] = "Black",
	["ScaleStand_Body"] = "WoodLight",
	["ScaleStand_Body_Bread"] = "Bread",
	["ScaleStand_Icon"] = "ProdBrown",
	["ScaleStand_Scale"] = "Laminate",
	["ScaleStand_Scale_ShelfMetal"] = "ShelfMetal",
	["ScaleStand_Scale_DarkMetal"] = "DarkMetal",
	["ScaleStand_Screens"] = "Screen",
	["ScaleStand_Roll"] = "White",
	["FreezerBlue_Body"] = "FreezerBlue",
	["FreezerBlue_Feet"] = "DarkMetal",
	["FreezerBlue_Body_ShelfMetal"] = "ShelfMetal",
	["FreezerBlue_Inside_Glow"] = "Glow",
	["FreezerBlue_P_ProdYellow"] = "ProdYellow",
	["FreezerBlue_P_ProdWhite"] = "ProdWhite",
	["FreezerBlue_P_ProdBlue"] = "ProdBlue",
	["FreezerBlue_Lid1"] = "ShelfMetal",
	["FreezerBlue_Lid1_Glass"] = "Glass",
	["FreezerBlue_Lid2"] = "ShelfMetal",
	["FreezerBlue_Lid2_Glass"] = "Glass",
	["FreezerBlue_Decal"] = "White",
	["FreezerIceCream_Body"] = "White",
	["FreezerIceCream_Feet"] = "DarkMetal",
	["FreezerIceCream_Body_ShelfMetal"] = "ShelfMetal",
	["FreezerIceCream_Inside_Glow"] = "Glow",
	["FreezerIceCream_P_ProdYellow"] = "ProdYellow",
	["FreezerIceCream_P_ProdBrown"] = "ProdBrown",
	["FreezerIceCream_P_ProdRed"] = "ProdRed",
	["FreezerIceCream_P_ProdWhite"] = "ProdWhite",
	["FreezerIceCream_Lid1"] = "ShelfMetal",
	["FreezerIceCream_Lid1_Glass"] = "Glass",
	["FreezerIceCream_Lid2"] = "ShelfMetal",
	["FreezerIceCream_Lid2_Glass"] = "Glass",
	["FreezerIceCream_Decal"] = "RedPlastic",
	["FreezerIceCream_Cones"] = "Bread",
	["FreezerIceCream_Scoops"] = "ProdWhite",
	["MiniFridge_Body"] = "DarkMetal",
	["MiniFridge_Header_Glow"] = "Glow",
	["MiniFridge_Back_Glow"] = "Glow",
	["MiniFridge_Shelves"] = "ShelfMetal",
	["MiniFridge_P_ProdGreen"] = "ProdGreen",
	["MiniFridge_P_ProdWhite"] = "ProdWhite",
	["MiniFridge_P_ProdRed"] = "ProdRed",
	["MiniFridge_P_ProdOrange"] = "ProdOrange",
	["MiniFridge_P_ProdYellow"] = "ProdYellow",
	["MiniFridge_P_ProdBlue"] = "ProdBlue",
	["MiniFridge_P_ProdPurple"] = "ProdPurple",
	["MiniFridge_Door1"] = "DarkMetal",
	["MiniFridge_Door1_Glass"] = "Glass",
	["MiniFridge_Door1_Handle"] = "ShelfMetal",
	["TrashBin_Body"] = "DarkMetal",
	["TrashBin_Icon"] = "White",
	["Bench_Slats"] = "WoodLight",
	["Bench_Frame"] = "DarkMetal",
	["PlantPot_Pot"] = "PotWhite",
	["PlantPot_Soil"] = "Soil",
	["PlantPot_Stems"] = "Leaf",
	["PlantPot_Leaves"] = "Leaf",
	["Totem_Base"] = "ShelfMetal",
	["Totem_Body"] = "ShelfMetal",
	["Totem_Panel"] = "RedPlastic",
	["Totem_Icon"] = "White",
	["PalletBoxes_Pallet"] = "WoodLight",
	["PalletBoxes_Boxes"] = "Cardboard",
	["PalletBoxes_Tape"] = "Tape",
	["MetalShelf_Frame"] = "ShelfMetal",
	["MetalShelf_Holes"] = "DarkMetal",
	["MetalShelf_Boxes"] = "Cardboard",
	["MetalShelf_Tape"] = "Tape",
	["MetalShelf_Crate_ProdBlue"] = "ProdBlue",
	["PalletJack_Forks"] = "DarkMetal",
	["PalletJack_Wheels"] = "Rubber",
	["PalletJack_Body"] = "YellowPaint",
	["PalletJack_Body_DarkMetal"] = "DarkMetal",
	["PalletJack_Handle"] = "YellowPaint",
	["PalletJack_Handle_Black"] = "Black",
	["HandTruck_Frame"] = "DarkMetal",
	["HandTruck_Wheels"] = "Rubber",
	["HandTruck_Boxes"] = "Cardboard",
	["HandTruck_Tape"] = "Tape",
	["StaffDoor_Body"] = "Laminate",
	["StaffDoor_Leaf"] = "Laminate",
	["StaffDoor_Leaf_DarkMetal"] = "DarkMetal",
	["StaffDoor_Leaf_Glass"] = "Glass",
	["StaffDoor_Leaf_Handle"] = "ShelfMetal",
	["ExitSign_Body"] = "SignGreen",
	["ExitSign_Text"] = "White",
	["HangingSign_Board"] = "Black",
	["HangingSign_Text"] = "White",
	["HangingSign_Rods"] = "DarkMetal",
	["Poster_Frame"] = "YellowPaint",
	["Poster_Poster"] = "RedPlastic",
	["Poster_Text"] = "White",
	["CCTV_Body"] = "White",
	["CCTV_Head"] = "White",
	["CCTV_Head_Black"] = "Black"
}

-- деталь -> поведение
local BEHAVIORS = {
	["FridgeDoors_Door1"] = "hinge",
	["FridgeDoors_Door2"] = "hinge",
	["FridgeDoors_Door3"] = "hinge",
	["SecurityGate_AlarmL"] = "alarm",
	["SecurityGate_AlarmR"] = "alarm",
	["FreezerBlue_Lid1"] = "slidelat",
	["FreezerBlue_Lid2"] = "slidelat",
	["FreezerIceCream_Lid1"] = "slidelat",
	["FreezerIceCream_Lid2"] = "slidelat",
	["MiniFridge_Door1"] = "hinge",
	["StaffDoor_Leaf"] = "hinge",
	["CCTV_Head"] = "pan"
}

local LABELS = {
	Wardrobe = "Шкаф", Dresser = "Комод", Nightstand = "Тумбочка", Door = "Дверь", ReceptionDesk = "Стол", Locker = "Шкафчик", BoilerDoor = "Дверь котельной",
	FridgeDoors = "Холодильник", MiniFridge = "Холодильник", FreezerBlue = "Морозильник",
	FreezerIceCream = "Морозильник", StaffDoor = "Дверь", Lockers = "Шкафчик",
}

local TweenService = game:GetService("TweenService")
local RunService = game:GetService("RunService")
local done = {}

local function itemOf(name)
	return name:match("^([^_]+)_")
end

local function bodyOf(model, partName)
	return model:FindFirstChild(itemOf(partName) .. "_Body", true)
end

-- части, двигающиеся вместе: сама деталь и всё, что начинается с «Имя_» (ручки, табличка...)
local function groupOf(model, name)
	local g = {}
	for _, p in ipairs(model:GetDescendants()) do
		if p:IsA("BasePart") and (p.Name == name or p.Name:sub(1, #name + 1) == name .. "_") then
			table.insert(g, p)
		end
	end
	return g
end

-- оси относительно корпуса: поперёк, «вперёд» (к лицу предмета), глубина и ширина детали, вверх
local function axes(ref, part)
	local cf = ref.CFrame
	local s = part.Size
	local dL = (s.X < s.Z) and Vector3.xAxis or Vector3.zAxis
	local lL = (dL == Vector3.xAxis) and Vector3.zAxis or Vector3.xAxis
	local rel = cf:PointToObjectSpace(part.Position)
	local sign = (rel:Dot(dL) >= 0) and 1 or -1
	local depth = (dL == Vector3.xAxis) and s.X or s.Z
	local width = (lL == Vector3.xAxis) and s.X or s.Z
	return cf:VectorToWorldSpace(lL), cf:VectorToWorldSpace(dL) * sign, depth, width, cf.UpVector
end

local function hingeFn(model, main, group)
	local body = bodyOf(model, main.Name) or main
	local lat, front, depth, width, up = axes(body, main)
	local knob
	for _, p in ipairs(group) do
		if p ~= main and (p.Name:find("Knob") or p.Name:find("Handle")) then knob = p end
	end
	local side
	if knob then      -- петли — с противоположной от ручки стороны
		side = ((knob.Position - main.Position):Dot(lat) > 0) and -1 or 1
	else
		side = ((main.Position - body.Position):Dot(lat) > 0) and 1 or -1
	end
	local hinge = main.Position + lat * side * width / 2 - front * depth / 2
	local ang = math.rad(OPEN_ANGLE)
	local function xf(a)
		return CFrame.new(hinge) * CFrame.fromAxisAngle(up, a) * CFrame.new(-hinge)
	end
	if ((xf(ang) * main.CFrame).Position - main.Position):Dot(front) < 0 then ang = -ang end
	return function(alpha) return xf(ang * alpha) end
end

local function slideFn(model, main)
	local body = bodyOf(model, main.Name) or main
	local _, front, depth = axes(body, main)
	return function(alpha) return CFrame.new(front * depth * 0.75 * alpha) end
end

local function slideLatFn(model, main)            -- крышка морозильника: сдвиг вбок, к центру
	local body = bodyOf(model, main.Name) or main
	local lat, _, _, width = axes(body, main)
	local side = ((main.Position - body.Position):Dot(lat) > 0) and -1 or 1
	return function(alpha) return CFrame.new(lat * side * width * 0.85 * alpha) end
end

local function makeMover(main, group, fn, label)
	local orig = {}
	for _, p in ipairs(group) do orig[p] = p.CFrame end
	local value = Instance.new("NumberValue")
	value.Name = "OpenAmount"
	value.Parent = main
	value.Changed:Connect(function(a)
		local t = fn(a)
		for p, cf in pairs(orig) do p.CFrame = t * cf end
	end)
	local prompt = Instance.new("ProximityPrompt")
	prompt.ActionText = "Открыть"
	prompt.ObjectText = label
	prompt.MaxActivationDistance = 8
	prompt.RequiresLineOfSight = false
	prompt.Parent = main
	local isOpen = false
	prompt.Triggered:Connect(function()
		isOpen = not isOpen
		prompt.ActionText = isOpen and "Закрыть" or "Открыть"
		TweenService:Create(value, TweenInfo.new(TIME, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
			{ Value = isOpen and 1 or 0 }):Play()
	end)
end

local function setupClock(model, item)
	local face = model:FindFirstChild(item .. "_Face", true)
	local body = model:FindFirstChild(item .. "_Body", true)
	if not face then return end
	local fs = face.Size                         -- ось циферблата = самая тонкая сторона, к стрелкам
	local ax, mn = Vector3.xAxis, fs.X
	if fs.Y < mn then ax, mn = Vector3.yAxis, fs.Y end
	if fs.Z < mn then ax = Vector3.zAxis end
	local front = face.CFrame:VectorToWorldSpace(ax)
	local up = Vector3.yAxis
	local c = face.Position
	local hour = model:FindFirstChild(item .. "_HourHand", true)
	local minute = model:FindFirstChild(item .. "_MinuteHand", true)
	local pend = model:FindFirstChild(item .. "_Pendulum", true)
	local h0, m0, p0 = hour and hour.CFrame, minute and minute.CFrame, pend and pend.CFrame
	local pivot = pend and (pend.Position + up * pend.Size.Y / 2)
	local function rot(center, a)
		return CFrame.new(center) * CFrame.fromAxisAngle(front, a) * CFrame.new(-center)
	end
	local ref = hour or minute
	if ref and (ref.Position - c):Dot(front) < 0 then front = -front end
	RunService.Heartbeat:Connect(function()
		local d = TIME_ZONE and os.date("!*t", os.time() + TIME_ZONE * 3600) or os.date("*t")
		local mins = d.min + d.sec / 60
		local hrs = (d.hour % 12) + mins / 60
		if hour then hour.CFrame = rot(c, -hrs / 12 * 2 * math.pi) * h0 end
		if minute then minute.CFrame = rot(c, -mins / 60 * 2 * math.pi) * m0 end
		if pend then pend.CFrame = rot(pivot, 0.12 * math.sin(os.clock() * math.pi)) * p0 end
	end)
end

local function setupPress(model, button)
	local prefix = button.Name:gsub("Button$", "")          -- ReceptionDesk_Bell / DeskBell_
	local dome = model:FindFirstChild(prefix .. "Dome", true)
	local up = Vector3.yAxis
	local b0 = button.CFrame
	local d0 = dome and dome.CFrame
	local depth = button.Size.Y * 0.45                       -- ход кнопки
	button.CanCollide = false
	local sound
	if BELL_SOUND ~= "" then
		sound = Instance.new("Sound")
		sound.SoundId, sound.Volume, sound.RollOffMaxDistance = BELL_SOUND, 0.8, 60
		sound.Parent = dome or button
	end
	local busy = false
	local function ring()
		if busy then return end
		busy = true
		local down = TweenService:Create(button, TweenInfo.new(0.06, Enum.EasingStyle.Quad, Enum.EasingDirection.In),
			{ CFrame = b0 - up * depth })
		down:Play()
		down.Completed:Wait()
		if sound then sound:Play() end
		local back = TweenService:Create(button, TweenInfo.new(0.18, Enum.EasingStyle.Back, Enum.EasingDirection.Out),
			{ CFrame = b0 })
		back:Play()
		if dome then                                         -- купол «звенит» — затухающая дрожь
			for i = 1, 8 do
				local a = math.rad(1.5) * (1 - i / 9) * ((i % 2 == 0) and 1 or -1)
				dome.CFrame = d0 * CFrame.Angles(a, 0, a * 0.6)
				task.wait(0.025)
			end
			dome.CFrame = d0
		end
		back.Completed:Wait()
		busy = false
	end
	local prompt = Instance.new("ProximityPrompt")
	prompt.ActionText, prompt.ObjectText = "Позвонить", "Звонок"
	prompt.MaxActivationDistance, prompt.RequiresLineOfSight = 8, false
	prompt.Parent = dome or button
	prompt.Triggered:Connect(ring)
	local click = Instance.new("ClickDetector")
	click.MaxActivationDistance = 12
	click.Parent = dome or button
	click.MouseClick:Connect(ring)
end

local function thinAxis(part)                -- ось «из плоскости» детали = самая тонкая сторона
	local s = part.Size
	local ax = (s.X <= s.Y and s.X <= s.Z) and Vector3.xAxis or ((s.Y <= s.Z) and Vector3.yAxis or Vector3.zAxis)
	return part.CFrame:VectorToWorldSpace(ax)
end

local function setupTakeKey(model, key)          -- ключ на крючке: взять в инвентарь
	local num = key.Name:match("Key(%d+)$")
	local group = groupOf(model, key.Name)          -- сам ключ + бирка (KeyNNN_Tag)
	local prompt = Instance.new("ProximityPrompt")
	prompt.ActionText, prompt.ObjectText = "Взять ключ", "Номер " .. tostring(num)
	prompt.MaxActivationDistance, prompt.RequiresLineOfSight, prompt.HoldDuration = 6, false, 0.25
	prompt.Parent = key
	prompt.Triggered:Connect(function(player)
		if not prompt.Enabled then return end
		prompt.Enabled = false
		for _, p in ipairs(group) do p.Transparency = 1 end
		local tool = Instance.new("Tool")
		tool.Name = "Ключ " .. tostring(num)
		tool.ToolTip = "Ключ от номера " .. tostring(num)
		tool.CanBeDropped = true
		tool:SetAttribute("Room", tonumber(num))
		local h = key:Clone()
		h.Name = "Handle"
		h.Transparency, h.Anchored, h.CanCollide, h.Massless = 0, false, false, true
		for _, ch in ipairs(h:GetChildren()) do
			if ch:IsA("ProximityPrompt") then ch:Destroy() end
		end
		h.Parent = tool
		tool.Parent = player:FindFirstChildOfClass("Backpack") or player
		key:SetAttribute("TakenBy", player.Name)
	end)
end

local function setupSpin(model, main)             -- вентиль: полтора оборота по E, «давление» растёт
	local axis = thinAxis(main)
	local c0 = main.CFrame
	local value = Instance.new("NumberValue")
	value.Name = "SpinAngle"
	value.Parent = main
	value.Changed:Connect(function(a)
		main.CFrame = CFrame.new(c0.Position) * CFrame.fromAxisAngle(axis, a) * (c0 - c0.Position)
	end)
	local prompt = Instance.new("ProximityPrompt")
	prompt.ActionText, prompt.ObjectText = "Крутить вентиль", "Котёл"
	prompt.MaxActivationDistance, prompt.RequiresLineOfSight = 8, false
	prompt.Parent = main
	local busy = false
	prompt.Triggered:Connect(function()
		if busy then return end
		busy = true
		local tw = TweenService:Create(value, TweenInfo.new(1.2, Enum.EasingStyle.Quad, Enum.EasingDirection.InOut),
			{ Value = value.Value + math.pi * 3 })
		tw:Play()
		model:SetAttribute("Pressure", 1)
		tw.Completed:Wait()
		busy = false
	end)
end

local function setupGauge(model, needle)          -- стрелка манометра: дрожит, после вентиля подскакивает
	local face = model:FindFirstChild(itemOf(needle.Name) .. "_GaugeFace", true)
	if not face then return end
	local n = thinAxis(face)
	if (needle.Position - face.Position):Dot(n) < 0 then n = -n end   -- нормаль к зрителю
	local c = face.Position
	local n0 = needle.CFrame
	local pressure = 0
	RunService.Heartbeat:Connect(function(dt)
		local p = model:GetAttribute("Pressure")
		if p and p > 0 then
			pressure = math.min(1, pressure + p * 0.6)
			model:SetAttribute("Pressure", 0)
		end
		pressure = pressure * (1 - dt * 0.12)
		local t = os.clock()
		local a = -(0.9 + 2.6 * pressure) + 0.06 * math.sin(t * 9) + 0.03 * math.sin(t * 23)
		needle.CFrame = CFrame.new(c) * CFrame.fromAxisAngle(n, a + 2.36) * CFrame.new(-c) * n0   -- по часовой от «7 часов»
	end)
end

local function setupPan(model, head)              -- камера наблюдения: медленно «осматривает» зал
	local c0 = head.CFrame
	local pivot = head.Position
	local mount = model:FindFirstChild(itemOf(head.Name) .. "_Body", true)
	if mount then pivot = mount.Position + (head.Position - mount.Position) * 0.35 end
	RunService.Heartbeat:Connect(function()
		local a = math.rad(35) * math.sin(os.clock() * 0.35)
		head.CFrame = CFrame.new(pivot) * CFrame.Angles(0, a, 0) * CFrame.new(-pivot) * c0
	end)
end

local function setupAlarm(model, light)           -- антикражные ворота: мигают красным, когда рядом игрок
	local base = light.Color
	RunService.Heartbeat:Connect(function()
		local near = false
		for _, pl in ipairs(game:GetService("Players"):GetPlayers()) do
			local hrp = pl.Character and pl.Character:FindFirstChild("HumanoidRootPart")
			if hrp and (hrp.Position - light.Position).Magnitude < 7 then near = true end
		end
		if near and (os.clock() * 4) % 1 < 0.5 then
			light.Color = Color3.fromRGB(255, 30, 30)
		else
			light.Color = base
		end
	end)
end

local MAX_PLAYERS = 8                              -- для экрана «Ожидание игроков»

local function setupPlayerCount(model, counter)  -- экран лобби: живой счётчик игроков «N / 8»
	local display = model:FindFirstChild(itemOf(counter.Name) .. "_Display", true)
	if not display then return end
	counter.Transparency = 1                          -- статичную надпись «0 / 8» заменяем живой
	local n = thinAxis(display)
	if (counter.Position - display.Position):Dot(n) < 0 then n = -n end
	local lv = display.CFrame:VectorToObjectSpace(n)
	local ax, ay, az = math.abs(lv.X), math.abs(lv.Y), math.abs(lv.Z)
	local face
	if az >= ax and az >= ay then face = (lv.Z < 0) and Enum.NormalId.Front or Enum.NormalId.Back
	elseif ax >= ay then face = (lv.X > 0) and Enum.NormalId.Right or Enum.NormalId.Left
	else face = (lv.Y > 0) and Enum.NormalId.Top or Enum.NormalId.Bottom end
	local gui = Instance.new("SurfaceGui")
	gui.Face, gui.SizingMode, gui.PixelsPerStud, gui.LightInfluence = face, Enum.SurfaceGuiSizingMode.PixelsPerStud, 60, 0
	gui.Parent = display
	local label = Instance.new("TextLabel")
	label.BackgroundTransparency = 1
	label.Size, label.Position = UDim2.fromScale(0.6, 0.22), UDim2.fromScale(0.2, 0.6)
	label.TextScaled, label.Font, label.TextColor3 = true, Enum.Font.GothamBold, Color3.fromRGB(245, 240, 230)
	label.Parent = gui
	local Players = game:GetService("Players")
	local function refresh()
		label.Text = string.format("%d / %d", #Players:GetPlayers(), MAX_PLAYERS)
	end
	Players.PlayerAdded:Connect(refresh)
	Players.PlayerRemoving:Connect(function() task.defer(refresh) end)
	refresh()
end

local function setupVend(model, slot)              -- автомат: E — выпадает банка
	local prompt = Instance.new("ProximityPrompt")
	prompt.ActionText, prompt.ObjectText = "Купить", "Автомат"
	prompt.MaxActivationDistance, prompt.RequiresLineOfSight = 7, false
	prompt.Parent = slot
	local colors = { Color3.fromRGB(210, 40, 40), Color3.fromRGB(40, 100, 210), Color3.fromRGB(50, 170, 70), Color3.fromRGB(240, 200, 40) }
	local busy = false
	prompt.Triggered:Connect(function()
		if busy then return end
		busy = true
		task.wait(0.6)
		local can = Instance.new("Part")
		can.Shape = Enum.PartType.Cylinder
		can.Size = Vector3.new(0.45, 0.25, 0.25)
		can.Color, can.Material = colors[math.random(#colors)], Enum.Material.Metal
		can.CFrame = slot.CFrame * CFrame.Angles(0, 0, math.rad(90)) + Vector3.new(0, 0.2, 0)
		can.Name = "Can"
		can.Parent = workspace
		game:GetService("Debris"):AddItem(can, 30)
		busy = false
	end)
end

local function decorate(p)
	if p.Name:match("_LED$") then                          -- тёплые LED-полосы лобби
		local l = Instance.new("PointLight")
		l.Color, l.Brightness, l.Range = Color3.fromRGB(255, 175, 95), 0.8, 8
		l.Parent = p
	elseif p.Name:match("_SpawnPad$") then                 -- коврик у ворот: точка появления игроков
		local sp = Instance.new("SpawnLocation")
		sp.Size = Vector3.new(p.Size.X * 0.8, 0.2, p.Size.Z * 0.8)
		sp.CFrame = p.CFrame + Vector3.new(0, p.Size.Y / 2 + 0.1, 0)
		sp.Transparency, sp.CanCollide, sp.Anchored, sp.Neutral = 1, false, true, true
		sp.Duration = 0
		local decal = sp:FindFirstChildOfClass("Decal")
		if decal then decal:Destroy() end
		sp.Parent = p.Parent
	elseif p.Name:match("_Glow$") then                         -- подсветка холодильников и вывесок
		local l = Instance.new("PointLight")
		l.Color, l.Brightness, l.Range = Color3.fromRGB(215, 235, 255), 1.2, 10
		l.Parent = p
	elseif p.Name:match("_Shades?$") or p.Name:match("_Flames$") then
		local l = Instance.new("PointLight")
		l.Color, l.Brightness, l.Range, l.Shadows = Color3.fromRGB(255, 190, 120), 1.6, 16, true
		l.Parent = p
	elseif p.Name:match("_SteamOut$") then                  -- пар: белый, быстрый
		p.CanCollide = false
		local sm = Instance.new("Smoke")
		sm.Color, sm.Opacity, sm.RiseVelocity, sm.Size = Color3.fromRGB(235, 235, 235), 0.18, 6, 1
		sm.Parent = p
	elseif p.Name:match("_SmokeOut$") then
		p.CanCollide = false
		local sm = Instance.new("Smoke")
		sm.Color, sm.Opacity, sm.RiseVelocity, sm.Size = Color3.fromRGB(70, 65, 60), 0.25, 4, 2
		sm.Parent = p
	elseif p.Name:match("_Fire$") then
		p.CanCollide = false
		local f = Instance.new("Fire")
		f.Size, f.Heat = 3, 6
		f.Color, f.SecondaryColor = Color3.fromRGB(255, 120, 30), Color3.fromRGB(255, 200, 80)
		f.Parent = p
		local l = Instance.new("PointLight")
		l.Color, l.Range, l.Shadows = Color3.fromRGB(255, 140, 60), 20, true
		l.Parent = p
		task.spawn(function()
			while p.Parent do
				l.Brightness = 1.8 + math.random() * 0.9
				task.wait(0.08 + math.random() * 0.1)
			end
		end)
	elseif p.Name:match("_Seat$") then
		local s = Instance.new("Seat")
		s.Name = "SitHere"
		s.Transparency, s.Anchored, s.CanCollide = 1, true, false
		s.Size = Vector3.new(math.min(p.Size.X * 0.7, 3), 0.2, p.Size.Z * 0.6)
		s.CFrame = p.CFrame * CFrame.new(0, p.Size.Y / 2, 0)
		s.Parent = p.Parent
	end
end

local function setupModel(model)
	if done[model] then return end
	done[model] = true
	for _, p in ipairs(model:GetDescendants()) do
		if p:IsA("BasePart") then
			local key = PARTS[p.Name]
			if key then
				local m = PALETTE[key]
				if not p:FindFirstChildOfClass("SurfaceAppearance") then
					p.Material, p.Color = m[1], m[2]
				end
				p.Transparency, p.Reflectance = m[3], m[4]
				p.Anchored = true
				decorate(p)
			end
		end
	end
	for name, kind in pairs(BEHAVIORS) do
		local main = model:FindFirstChild(name, true)
		if main and (kind == "hinge" or kind == "slide" or kind == "slidelat") then
			local group = groupOf(model, name)
			local fn = (kind == "hinge") and hingeFn(model, main, group)
				or (kind == "slide") and slideFn(model, main) or slideLatFn(model, main)
			makeMover(main, group, fn, LABELS[itemOf(name)] or itemOf(name))
		end
	end
	for name, kind in pairs(BEHAVIORS) do          -- часы: стрелки и маятник
		if kind == "hour" and model:FindFirstChild(name, true) then setupClock(model, itemOf(name)) end
		if kind == "playercount" then
			local b = model:FindFirstChild(name, true)
			if b then setupPlayerCount(model, b) end
		end
		if kind == "vend" then
			local b = model:FindFirstChild(name, true)
			if b then setupVend(model, b) end
		end
		if kind == "pan" then
			local b = model:FindFirstChild(name, true)
			if b then setupPan(model, b) end
		end
		if kind == "alarm" then
			local b = model:FindFirstChild(name, true)
			if b then setupAlarm(model, b) end
		end
		if kind == "takekey" then
			local b = model:FindFirstChild(name, true)
			if b then setupTakeKey(model, b) end
		end
		if kind == "spin" then
			local b = model:FindFirstChild(name, true)
			if b then setupSpin(model, b) end
		end
		if kind == "gauge" then
			local b = model:FindFirstChild(name, true)
			if b then setupGauge(model, b) end
		end
		if kind == "press" then
			local b = model:FindFirstChild(name, true)
			if b then setupPress(model, b) end
		end
	end
end

local function scan(root)
	for _, p in ipairs(root:GetDescendants()) do
		if p:IsA("BasePart") and PARTS[p.Name] then
			local m = p:FindFirstAncestorOfClass("Model")
			if m then setupModel(m) end
		end
	end
end

scan(workspace)
workspace.ChildAdded:Connect(function(child)
	task.wait(0.5)
	scan(child)
end)

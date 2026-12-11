-- Script (серверный). Положи ВНУТРЬ импортированной модели Creature_R15 в Workspace.
-- Красит существо (текстуры не нужны), прячет HumanoidRootPart и водит существо к ближайшему игроку.
-- Всё движение тела (походка, руки, когти, уши) делает CreatureBody.client.lua у каждого игрока.

local SKIN_COLOR = Color3.fromRGB(34, 32, 36)    -- цвет кожи
local SKIN_MATERIAL = Enum.Material.SmoothPlastic
local DETECT_RADIUS = 70
local SPEED = 10                                -- больше 11 — включается «бег» (наклон, руки вперёд)
local STOP_DISTANCE = 4

local model = script.Parent
local humanoid = model:WaitForChild("Humanoid")
local root = model:WaitForChild("HumanoidRootPart")

for _, p in ipairs(model:GetDescendants()) do
	if p:IsA("BasePart") then
		if p.Name == "HumanoidRootPart" then
			p.Transparency, p.CanCollide = 1, false
		else
			p.Color, p.Material = SKIN_COLOR, SKIN_MATERIAL
		end
	end
end
for _, s in ipairs(model:GetDescendants()) do               -- стандартный Animate не нужен
	if s:IsA("LocalScript") and s.Name == "Animate" then s:Destroy() end
end

humanoid.WalkSpeed = SPEED
root:SetNetworkOwner(nil)

while model.Parent do
	local target, best = nil, DETECT_RADIUS
	for _, player in ipairs(game:GetService("Players"):GetPlayers()) do
		local hrp = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
		if hrp then
			local d = (hrp.Position - root.Position).Magnitude
			if d < best then best, target = d, hrp end
		end
	end
	if target and best > STOP_DISTANCE then
		humanoid:MoveTo(target.Position)
	else
		humanoid:MoveTo(root.Position)
	end
	task.wait(0.25)
end

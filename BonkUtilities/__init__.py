import unrealsdk
from typing import TypedDict
from mods_base import keybind, EInputEvent, get_pc, build_mod, ENGINE, hook, SliderOption, SETTINGS_DIR, BoolOption, DropdownOption, NestedOption, command, Game
from unrealsdk.hooks import Type, Block
from unrealsdk.unreal import UObject, WrappedStruct, BoundFunction, UStruct
from .maps import *
from .commands import *
import os, json
from typing import List

photomode: bool = False
myPawn = None
myPawnButForNoclip = None
noclip: bool = False
saveslot: int = 0
thirdperson: bool = False
wantstophasejump: bool = False
ignorenextdrop: bool = False
customitems: List[str] = []


FOV: SliderOption = SliderOption("FOV", 110, 65, 180, 1, True)
NoclipSpeed: SliderOption = SliderOption("Noclip Speed", 5000, 500, 12000, 1, True)
MsgDisplayTime: SliderOption = SliderOption("Top Screen Message Time", 3.5, 0, 5, 0.1, False)
UseHLQNoclip: BoolOption = BoolOption("Use HLQ Noclip", True, "Yes", "No")
DesiredFPS: SliderOption = SliderOption("Desired FPS", 120, 30, 1024, 1, True, on_change_while_enabled = lambda _, new_value: setFPS(_, new_value))
MapforTravel: DropdownOption = DropdownOption("Map for Travel Keybind", "Arid Badlands", maps.mapnamelist)
PearlDetector: BoolOption = BoolOption("Pearl Item Detector", True, "On", "Off", description="Displays a message on screen whenever a pearl drops from an enemy or spawns in a chest")

EridianDetector: BoolOption = BoolOption("Rare Eridian Item Detector", True, "On", "Off", description="Displays a message on screen whenever a rare eridian item drops from an enemy or spawns in a chest")

EDStampedingSpatter: BoolOption = BoolOption("Stampeding Spatter Gun", True, "On", "Off", description="Include the Stampeding Spatter Gun in the rare eridian detector")
EDMegaCannon: BoolOption = BoolOption("Mega Cannon", True, "On", "Off", description="Include the Mega Cannon in the rare eridian detector")
EDFirebomb: BoolOption = BoolOption("Firebomb", True, "On", "Off", description="Include the Firebomb in the rare eridian detector")
EDFireball: BoolOption = BoolOption("Fireball", True, "On", "Off", description="Include the Fireball in the rare eridian detector")
EDRollingSpatter: BoolOption = BoolOption("Rolling Spatter Gun", True, "On", "Off", description="Include the Rolling Spatter Gun in the rare eridian detector")
EDSplatGun: BoolOption = BoolOption("Splat Gun", True, "On", "Off", description="Include the Splat Gun in the rare eridian detector")

EridianDetectorOptions: NestedOption = NestedOption("Rare Eridian Options ->", [EDStampedingSpatter, EDMegaCannon, EDFirebomb, EDFireball, EDRollingSpatter, EDSplatGun])

HybridDetector: BoolOption = BoolOption("Hybrid Detector", False, "On", "Off", description="Displays a message on screen whenever a hybrid weapon drops from an enemy or spawns in a chest, this WILL destroy any sense of childlike wonder/mystery/suspense you felt checking each drop to see if its the one.")
AllowNemvader: BoolOption = BoolOption("Include Nemvader in Hybrid Detector", False, "Yes", "No", description="Turn this on to let the hybrid detector detect nemvader drops, leave it off to keep the mystery")
#AllowKnoxGemini: BoolOption = BoolOption("Include Knox Gemini (fake one) in Hybrid Detector", False, "Yes", "No", description="Turn this on to let the hybrid detector detect knox gemini drops (the fake one not the real hybrid), leave it off because it was a dumb joke for a not real hybrid anyways")
MoreHybridsSupport: BoolOption = BoolOption("Include More Hybrids in Hybrid Detector", True, "Yes", "No", description="Turn this on to make the hybrid detector check for the 8 new hybrids added with the 'More Hybrids' mod")
KnoxxComDetector: BoolOption = BoolOption("Knoxx Com Detector", True, "On", "Off", description="Display a message on screen when a loyalty/dlc3 com drops")
CustomItemDetector: BoolOption = BoolOption("Custom Item Detector", False, "On", "Off", description="Use the custom item detector list to check for drops, controlled via console commands")
DetectorDetector: BoolOption = BoolOption("Detector Detector", False, "Yea", "Nah", description="The detector detector exists to detect when a detector detects a drop you want to be detected, then notifies you a detected drop was detected with a detector detected detector notification.")

PearlDetectorVolume: SliderOption = SliderOption("Pearl Detector Volume", 2.5, 0.0, 10.0, 0.1, False)
EridianDetectorVolume: SliderOption = SliderOption("Eridian Detector Volume", 2.5, 0.0, 10.0, 0.1, False)
HybridDetectorVolume: SliderOption = SliderOption("Hybrid Detector Volume", 2.5, 0.0, 10.0, 0.1, False)
KnoxxComDetectorVolume: SliderOption = SliderOption("Knoxx Com Detector Volume", 2.5, 0.0, 10.0, 0.1, False)
CustomItemDetectorVolume: SliderOption = SliderOption("Custom Item Detector Volume", 2.5, 0.0, 10.0, 0.1, False)

DetectorVolumes: NestedOption = NestedOption("Detector Volumes ->", [PearlDetectorVolume, EridianDetectorVolume, HybridDetectorVolume, KnoxxComDetectorVolume, CustomItemDetectorVolume])

ForceSpecificToD: BoolOption = BoolOption("Force a Specific Time Of Day", False, "Yes", "No", description="May require a map change to take effect", on_change_while_enabled = lambda _, new_value: mainTODToggle(_, new_value))
DesiredTimeOfDay: SliderOption = SliderOption("Desired Time Of Day", 65.0, 0.0, 100.0, 0.1, False, description="May require a map change to take effect", on_change_while_enabled = lambda _, new_value: changeTOD(_, new_value))
TimeOfDayRate: SliderOption = SliderOption("Time Of Day Cycle Rate", 0.1, 0.0, 100.0, 0.1, False, description="Sets how fast the day/night cycle is, default is 0.1. This is only for when Force a Specific Time Of Day is off. May require a map change to take effect", on_change_while_enabled = lambda _, new_value: setTODRate(_, new_value))
CrawTracker: BoolOption = BoolOption("The Craw Tracker", False, "On", "Off", description="Tracks Craw kills, pearl drops, drop odds and the last run where u got a pearl. dumps all of these values into separate text files. Manual counter override commands: crawkills [kills], pearlcount [pearl count], lastpearl [last run where you got a pearl]", on_change_while_enabled = lambda _, new_value: crawTrackerToggle(_, new_value))
HoldFFSpeed: SliderOption = SliderOption("Hold To Fast Forward Speed", 16, 0.1, 64, 0.1, False, description="This can also slow the game down if you want")
DisableBlueTunnel: BoolOption = BoolOption("Disable Blue Tunnel", True, "Yes", "No")
DisableIdleCallouts: BoolOption = BoolOption("Disable Idle Dialog", True, "Yes", "No")
LogAwesomeLevels: BoolOption = BoolOption("Log Awesome levels to Console", False, "Yes", "No", description="Print out the level/gamestage/awesomelevel of enemies and interactive objects on kill or use")
TrackLanceChests: BoolOption = BoolOption("Track Opened Lance Chests", True, "Yes", "No", description="Count how many lance chests you open, saved in a sdk_mods/settings/lancechests.txt file")
AutoPickup: BoolOption = BoolOption("Money & Ammo Auto Pickup", True, "Yes", "No")
ShootableChests: BoolOption = BoolOption("Shootable Chests", False, "On", "Off", description="Open lance/red/white chests when they take any damage")
TimeOfDayOptions: NestedOption = NestedOption("Time Of Day Options ->", [ForceSpecificToD, DesiredTimeOfDay, TimeOfDayRate])
if Game.get_current() == Game.BL1E:
    DisableQuitToDesktop: BoolOption = BoolOption("Disable Quit To Desktop", True, "Yes", "No")


class location(TypedDict):
    coords: tuple[float, float, float]
    angles: tuple[int, int, int]

class maplocations(TypedDict):
    map: str
    locations: list[location]

savedlocations: list = []
def prepLocations() -> None:
    global savedlocations
    if not os.path.isfile(f"{SETTINGS_DIR}\\BonkLocations.json"):
        file = open(f"{SETTINGS_DIR}\\BonkLocations.json", "+a")
        for map in maps.maplist:
            newmap: maplocations = {
                "map": map,
                "locations": [],
            }
            savedlocations.append(newmap)
        json.dump(savedlocations, file)
        file.close()
        print(f"Locations file was not found so it was just created")
        locationsfile = open(f"{SETTINGS_DIR}\\BonkLocations.json", "+r")
        savedlocations = json.load(locationsfile)
        locationsfile.close()
    else:
        locationsfile = open(f"{SETTINGS_DIR}\\BonkLocations.json", "+r")
        savedlocations = json.load(locationsfile)
        locationsfile.close()
    return None

prepLocations()

def crawTrackerToggle(_: BoolOption, new_value: bool) -> None:
    if new_value == True:
        if not os.path.isfile(f"{SETTINGS_DIR}\\CrawKills.txt"):
            file = open(f"{SETTINGS_DIR}\\CrawKills.txt", "+a")
            file.write("0")
            file.close
        if not os.path.isfile(f"{SETTINGS_DIR}\\PearlCount.txt"):
            file = open(f"{SETTINGS_DIR}\\PearlCount.txt", "+a")
            file.write("0")
            file.close
        if not os.path.isfile(f"{SETTINGS_DIR}\\PearlOdds.txt"):
            file = open(f"{SETTINGS_DIR}\\PearlOdds.txt", "+a")
            file.write("0")
            file.close
        if not os.path.isfile(f"{SETTINGS_DIR}\\LastPearlRun.txt"):
            file = open(f"{SETTINGS_DIR}\\LastPearlRun.txt", "+a")
            file.write("0")
            file.close
    return None

def mainTODToggle(_: BoolOption, new_value: bool) -> None:
    if new_value == True:
        ENGINE.GetCurrentWorldInfo().GRI.TimeOfDay = new_value
        ENGINE.GetCurrentWorldInfo().GRI.DayNightCycleRate = 0.0
        ENGINE.GetCurrentWorldInfo().GRI.DayNightCycleRateBaseValue = 0.0
        for tod in unrealsdk.find_all("WillowSeqAct_DayNightCycle")[1:]:
            tod.Position = new_value
            tod.ForceStartPosition = new_value
        if get_pc().CheatManager != None:
            get_pc().CheatManager.SetTimeOfDay(new_value)
    else:
        ENGINE.GetCurrentWorldInfo().GRI.DayNightCycleRate = new_value
        ENGINE.GetCurrentWorldInfo().GRI.DayNightCycleRateBaseValue = new_value
    return None

def setTODRate(_: SliderOption, new_value: float) -> None:
    if ForceSpecificToD == False:
        ENGINE.GetCurrentWorldInfo().GRI.DayNightCycleRate = new_value
        ENGINE.GetCurrentWorldInfo().GRI.DayNightCycleRateBaseValue = new_value
    return None

def changeTOD(_: SliderOption, new_value: float) -> None:
    if ForceSpecificToD == True:
        ENGINE.GetCurrentWorldInfo().GRI.TimeOfDay = new_value
        ENGINE.GetCurrentWorldInfo().GRI.DayNightCycleRate = 0.0
        ENGINE.GetCurrentWorldInfo().GRI.DayNightCycleRateBaseValue = 0.0
        for tod in unrealsdk.find_all("WillowSeqAct_DayNightCycle")[1:]:
            tod.Position = new_value
            tod.ForceStartPosition = new_value
        if get_pc().CheatManager != None:
            get_pc().CheatManager.SetTimeOfDay(new_value)
    return None

def setFPS(_: SliderOption, new_value: int) -> None:
    ENGINE.MaxSmoothedFrameRate = new_value
    ENGINE.MinSmoothedFrameRate = new_value
    return None

def displaymessage(message: str) -> None:
    get_pc().myHUD.GetHUDMovie().AddCriticalText(0, message, MsgDisplayTime.value, get_pc().myHUD.WhiteColor, get_pc().myHUD.WPRI)
    return None

def GetColor(color: UStruct) -> str:
    colorstr: str = ""
    if int(color.R) == 0:
        colorstr += "00"
    else:
        colorstr += str(hex(int(color.R))).strip("0x")
    if int(color.G) == 0:
        colorstr += "00"
    else:
        colorstr += str(hex(int(color.G))).strip("0x")
    if int(color.B) == 0:
        colorstr += "00"
    else:
        colorstr += str(hex(int(color.B))).strip("0x")
    return colorstr

def GetRarityColor(rarity: int) -> str:
    theglobals: UObject = unrealsdk.find_object("GlobalsDefinition", "gd_globals.General.Globals")
    color = None
    for raritytype in theglobals.RarityLevelColors:
        if rarity >= raritytype.MinLevel and rarity <= raritytype.MaxLevel:
            color = raritytype.Color
            break
    if color == None:
        return "000000"
    return GetColor(color)

@keybind(identifier="Godmode", key=None, event_filter=EInputEvent.IE_Pressed)
def doGodmode():
    get_pc().bGodMode = not get_pc().bGodMode
    if get_pc().bGodMode:
        displaymessage("Godmode: <font color = \"#00FF00\">On</font>")
    else:
        displaymessage("Godmode: <font color = \"#FF0000\">Off</font>")

@keybind(identifier="Photomode", key=None, event_filter=EInputEvent.IE_Pressed)
def doPhotomode():
    global photomode, myPawn
    if photomode == False:
        myPawn = get_pc().Pawn
        ENGINE.GetCurrentWorldInfo().bPlayersOnly = True
        get_pc().ServerSpectate()
        photomode = True
    else:
        get_pc().Possess(myPawn, True)
        ENGINE.GetCurrentWorldInfo().bPlayersOnly = False
        photomode = False
        myPawn = None

@keybind(identifier="Noclip", key=None, event_filter=EInputEvent.IE_Pressed)
def doNoclip():
    global noclip, myPawnButForNoclip
    if UseHLQNoclip.value == True:
        if Game.get_current() == Game.BL1:
            get_pc().CheatManager.HLQNoClipToggle()
            displaymessage("Toggled HLQ Noclip")
        else:
            if noclip == False:
                get_pc().CheatManager.Ghost()
                get_pc().Pawn.AirSpeed = NoclipSpeed.value
                displaymessage("HLQ Noclip: <font color = \"#00FF00\">On</font>")
                noclip = True
            else:
                get_pc().CheatManager.Walk()
                get_pc().Pawn.AirSpeed = 500.0
                displaymessage("HLQ Noclip: <font color = \"#FF0000\">Off</font>")
                noclip = False
    else:
        if noclip == False:
            myPawnButForNoclip = get_pc().Pawn
            get_pc().Pawn.AirSpeed = NoclipSpeed.value
            get_pc().Pawn.bCollideWorld = False
            get_pc().Pawn.CollisionType = 1
            get_pc().Pawn.LandMovementState = "PlayerFlying"
            get_pc().UnPossess()
            get_pc().Possess(myPawnButForNoclip, False)
            noclip = True
            displaymessage("Noclip: <font color = \"#00FF00\">On</font>")
        else:
            myPawnButForNoclip = get_pc().Pawn
            get_pc().Pawn.AirSpeed = 500.0
            get_pc().Pawn.bCollideWorld = True
            get_pc().Pawn.CollisionType = 6
            get_pc().Pawn.LandMovementState = "PlayerWalking"
            get_pc().UnPossess()
            get_pc().Possess(myPawnButForNoclip, False)
            noclip = False
            displaymessage("Noclip: <font color = \"#FF0000\">Off</font>")

@keybind(identifier="Self Revive", key=None, event_filter=EInputEvent.IE_Pressed)
def doSelfRevive():
    if get_pc().Pawn.bInjuredState > 0 and not get_pc().Pawn.bIsDead:
        get_pc().Pawn.GoFromInjuredToHealthy()
        get_pc().Pawn.EnableProtectionTimer()
        displaymessage("Revived!")

@keybind(identifier="Save Location", key=None, event_filter=EInputEvent.IE_Pressed)
def doSaveLocation():
    global savedlocations, saveslot
    thismapsindex: int = -1
    for mapindex in savedlocations:
        if str(ENGINE.GetCurrentWorldInfo().CommittedPersistentLevelName).lower() == str(savedlocations[savedlocations.index(mapindex)]["map"]).lower():
            thismapsindex = savedlocations.index(mapindex)
    
    if thismapsindex != -1:
        newslot: location = {
            "coords": (get_pc().Pawn.Location.X, get_pc().Pawn.Location.Y, get_pc().Pawn.Location.Z),
            "angles": (get_pc().Pawn.Controller.Rotation.Pitch, get_pc().Pawn.Controller.Rotation.Yaw, 0)
        }
        savedlocations[thismapsindex]["locations"].append(newslot)
        file = open(f"{SETTINGS_DIR}\\BonkLocations.json", "w")
        json.dump(savedlocations, file)
        file.close()
        saveslot = savedlocations[thismapsindex]["locations"].index(newslot)
        displaymessage(f"Saved location in slot <font color = \"#FFD700\">{savedlocations[thismapsindex]["locations"].index(newslot)}</font>")
    else:
        displaymessage("Did not find this map in the list, cannot save")

@keybind(identifier="Load Location", key=None, event_filter=EInputEvent.IE_Pressed)
def doLoadLocation():
    global savedlocations, saveslot
    thismapsindex: int = -1
    for mapindex in savedlocations:
        if str(ENGINE.GetCurrentWorldInfo().CommittedPersistentLevelName).lower() == str(savedlocations[savedlocations.index(mapindex)]["map"]).lower():
            thismapsindex = savedlocations.index(mapindex)
    if thismapsindex == -1:
        displaymessage("Could not find this map in the list, error")
    else:
        pcon = get_pc()
        if len(savedlocations[thismapsindex]["locations"]) == 0 or len(savedlocations[thismapsindex]["locations"]) < saveslot:
            displaymessage(f"No Saved Location in slot <font color = \"#FFD700\">{saveslot}</font>")
        else:
            # why was this such a pain in the ass
            location = unrealsdk.make_struct("Vector", X=savedlocations[thismapsindex]["locations"][saveslot]["coords"][0], Y=savedlocations[thismapsindex]["locations"][saveslot]["coords"][1], Z=savedlocations[thismapsindex]["locations"][saveslot]["coords"][2])
            rotation = unrealsdk.make_struct("Rotator", Pitch=savedlocations[thismapsindex]["locations"][saveslot]["angles"][0], Yaw=savedlocations[thismapsindex]["locations"][saveslot]["angles"][1], Roll=savedlocations[thismapsindex]["locations"][saveslot]["angles"][2])
            pcon.NoFailSetPawnLocation(pcon.Pawn, location)
            get_pc().Pawn.ClientSetRotation(rotation)
            displaymessage(f"Loaded Location in slot <font color = \"#FFD700\">{saveslot}</font>")

@keybind(identifier="Increase Location Slot", key=None, event_filter=EInputEvent.IE_Pressed)
def increaseLocationSlot() -> None:
    global saveslot
    thismapsindex: int = -1
    for mapindex in savedlocations:
        if str(ENGINE.GetCurrentWorldInfo().CommittedPersistentLevelName).lower() == str(savedlocations[savedlocations.index(mapindex)]["map"]).lower():
            thismapsindex = savedlocations.index(mapindex)
    
    saveslot += 1

    if saveslot > len(savedlocations[thismapsindex]["locations"]):
        saveslot = 0

    displaymessage(f"Using Slot: <font color = \"#FFD700\">{saveslot}</font>")

@keybind(identifier="Decrease Location Slot", key=None, event_filter=EInputEvent.IE_Pressed)
def decreaseLocationSlot() -> None:
    global saveslot
    thismapsindex: int = -1
    for mapindex in savedlocations:
        if str(ENGINE.GetCurrentWorldInfo().CommittedPersistentLevelName).lower() == str(savedlocations[savedlocations.index(mapindex)]["map"]).lower():
            thismapsindex = savedlocations.index(mapindex)

    saveslot -= 1
    if saveslot < 0:
        saveslot = len(savedlocations[thismapsindex]["locations"])

    displaymessage(f"Using Slot: <font color = \"#FFD700\">{saveslot}</font>")

@keybind(identifier="Open Fast Travel Menu/Respec", key=None, event_filter=EInputEvent.IE_Pressed)
def doFastTravel():
    get_pc().PlayGfxMovieDefinition("ui_registration_station.Definitions.registration_station_def")

@keybind(identifier="Quit Without Saving", key=None, event_filter=EInputEvent.IE_Pressed)
def doQuitWithoutSaving():
    get_pc().ConsoleCommand("disconnect")

@keybind(identifier="Speed Up Time", key=None, event_filter=EInputEvent.IE_Pressed)
def doSpeedUpTime():
    if ENGINE.GetCurrentWorldInfo().TimeDilation >= 32:
        ENGINE.GetCurrentWorldInfo().TimeDilation = 1
    else:
        ENGINE.GetCurrentWorldInfo().TimeDilation = ENGINE.GetCurrentWorldInfo().TimeDilation * 2

@keybind(identifier="Slow Down Time", key=None, event_filter=EInputEvent.IE_Pressed)
def doSlowDownTime():
    if ENGINE.GetCurrentWorldInfo().TimeDilation <= 0.125:
        ENGINE.GetCurrentWorldInfo().TimeDilation = 1
    else:
        ENGINE.GetCurrentWorldInfo().TimeDilation = ENGINE.GetCurrentWorldInfo().TimeDilation / 2

@keybind(identifier="Reset Game Speed", key=None, event_filter=EInputEvent.IE_Pressed)
def doResetTime():
    ENGINE.GetCurrentWorldInfo().TimeDilation = 1.0

@keybind(identifier="Kill All", key=None, event_filter=EInputEvent.IE_Pressed)
def doKillAll():
    for pawn in get_pc().ThePawnList.FullPawnList:
        if not pawn:
            continue
        if pawn.bIsDead:
            continue
        if pawn.Class.Name != "WillowPlayerPawn" and pawn.Allegiance not in ("gd_allegiance.Player.PlayerAllegiance", "gd_allegiance.Friendly.FriendlyAllegiance", "gd_allegiance.Settler.SettlerAllegiance") and "NPC" not in str(pawn.ControllerTemplate) and "Loader.TheWorld:" in str(pawn):
            if pawn.Base != None:
                if pawn.Base.Class.Name == "WillowVehicle_WheeledVehicle":
                    pawn.Base.BlowupVehicle()
                else:
                    pawn.SetHealth(-1)
            else:
                pawn.SetHealth(-1)

@keybind(identifier="Delete Dropped Items", key=None, event_filter=EInputEvent.IE_Pressed)
def doDeleteItems():
    count: int = 0
    for drop in unrealsdk.find_all("WillowPickup")[1:]:
        if drop.bIsMissionItem == False:
            drop.Behavior_Destroy()
            count += 1
    displaymessage(f"{count} Items Deleted")

@keybind(identifier="Toggle HUD", key=None, event_filter=EInputEvent.IE_Pressed)
def doToggleHUD():
    get_pc().myHUD.ToggleHUD()

@keybind(identifier="Drop Weapon", key=None, event_filter=EInputEvent.IE_Pressed)
def doDropWeapon():
    global ignorenextdrop
    ignorenextdrop = True
    get_pc().ThrowWeapon()

@keybind(identifier="Freeze Time", key=None, event_filter=EInputEvent.IE_Pressed)
def doFreezeTime():
    ENGINE.GetCurrentWorldInfo().bPlayersOnly = not ENGINE.GetCurrentWorldInfo().bPlayersOnly

@keybind(identifier="Refresh Vendor Inventories", key=None, event_filter=EInputEvent.IE_Pressed)
def doNewVendors():
    for vendor in unrealsdk.find_all("WillowVendingMachine")[1:]:
        vendor.ResetInventory()
    displaymessage("Shops have new inventory!")

@keybind(identifier="Toggle Camera Position", key=None, event_filter=EInputEvent.IE_Pressed)
def doCameraPos():
    global thirdperson
    if thirdperson == False:
        get_pc().ServerCamera("3rd")
        thirdperson = True
    else:
        get_pc().ServerCamera("1st")
        thirdperson = False

@keybind(identifier="Phasejump", key=None, event_filter=EInputEvent.IE_Pressed)
def doPhasejump():
    global wantstophasejump
    if get_pc().Pawn.PhaseWalkInfo.bIsPhaseWalking == True:
        wantstophasejump = True
        get_pc().ServerForcePhaseWalkExit()

@keybind(identifier="Travel to Selected Map", key=None, event_filter=EInputEvent.IE_Pressed)
def doTravel():
    get_pc().ConsoleCommand(f"openl {maps.maplist[maps.mapnamelist.index(MapforTravel.value)]}")

@keybind(identifier="Hold To Fast Forward", key=None, event_filter=None)
def doFastForward(event: EInputEvent):
    if event == EInputEvent.IE_Pressed:
        ENGINE.GetCurrentWorldInfo().TimeDilation = HoldFFSpeed.value
    elif event == EInputEvent.IE_Released:
        ENGINE.GetCurrentWorldInfo().TimeDilation = 1.0

@keybind(identifier="Respawn Enemies", key=None, event_filter=EInputEvent.IE_Pressed, description="Some respawned enemies dont drop loot on death, namely craw")
def doEnemyRespawn():
    for thing in unrealsdk.find_all("PopulationMaster", exact=False)[-1].OpportunityList:
        if thing.LoadedOpportunity != None:
            if "den" in str(thing.LoadedOpportunity).lower():
                thing.LoadedOpportunity.bNoRespawning = False
                thing.LoadedOpportunity.IsEnabled = True
                thing.LoadedOpportunity.RespawnKilledActors(1.0)

@keybind(identifier="Reset Action Skill Cooldown", key=None, event_filter=EInputEvent.IE_Pressed)
def doResetACCooldown():
    get_pc().SkillCooldownPool.PoolManager.ResourcePools[get_pc().SkillCooldownPool.PoolIndexInManager].SetCurrentValue(0.0)

@keybind(identifier="Sell Looked At Item", key=None, event_filter=EInputEvent.IE_Pressed)
def sellLookedAtItem():
    if get_pc().myHUD.SavedLookAtInventory != None:
        if get_pc().myHUD.SavedLookAtInventory.CashValue > 0 and get_pc().myHUD.SavedLookAtInventory.Base.bIsMissionItem == False:
            get_pc().PlayerReplicationInfo.AddCurrencyOnHand(get_pc().myHUD.SavedLookAtInventory.CashValue)
            get_pc().myHUD.SavedLookAtInventory.Base.FailedPickup()
            get_pc().myHUD.SavedLookAtInventory.Base.PickupShrinkDuration = 0.25
            get_pc().myHUD.SavedLookAtInventory.Base.ShrinkPickupBeforeDestruction()
            get_pc().myHUD.SavedLookAtInventory.Base.Behavior_ChangeUsability(2)




@hook(hook_func="WillowGame.WillowPlayerPawn:ResurrectPlayer", hook_type=Type.PRE)
def resurrectPlayer(obj: UObject, __args: WrappedStruct, __ret: any, __func: BoundFunction) -> type[Block] | None:
    if DisableBlueTunnel.value == True:
        with unrealsdk.hooks.prevent_hooking_direct_calls():
            obj.ResurrectPlayer(__args.ResurrectReason, True, __args.DeadPlayerPRI)
        return Block
    else:
        return None

@hook(hook_func="WillowGame.WillowPlayerController:SpawningProcessComplete", hook_type=Type.POST)
def finishedSpawning(obj: UObject, __args: WrappedStruct, __ret: any, __func: BoundFunction) -> None:
    get_pc().ClientSetProfileLoaded()
    ENGINE.MaxSmoothedFrameRate = DesiredFPS.value
    ENGINE.MinSmoothedFrameRate = DesiredFPS.value
    if Game.get_current() == Game.BL1:
        get_pc().PlayerClass.FOV = FOV.value
        get_pc().SetFOV(get_pc().PlayerClass.FOV)
        for point in unrealsdk.find_object("InterpTrackFloatProp", "weap_camera_animations.Melee.melee_lilith:InterpGroup_3.InterpTrackFloatProp_0").FloatTrack.Points:
            point.OutVal = FOV.value
        for point in unrealsdk.find_object("InterpTrackFloatProp", "weap_camera_animations.Melee.melee_mordacai:InterpGroup_2.InterpTrackFloatProp_0").FloatTrack.Points:
            point.OutVal = FOV.value
    elif Game.get_current() == Game.BL1E:
        for point in unrealsdk.find_object("InterpTrackFloatProp", "weap_camera_animations.Melee.melee_lilith:InterpGroup_3.InterpTrackFloatProp_0").FloatTrack.Points:
            point.OutVal = 70.0 # thanks enhanced
    if get_pc().CheatManager == None:
        get_pc().CheatManager = unrealsdk.construct_object("WillowGame.WillowCheatManager", get_pc())



@hook(hook_func="WillowGame.WillowPlayerController:Behavior_ExitPhaseWalk", hook_type=Type.PRE)
def exitPhasewalk(obj: UObject, __args: WrappedStruct, __ret: any, __func: BoundFunction) -> None:
    global wantstophasejump
    if wantstophasejump == True:
        unrealsdk.find_all("WillowPlayerInput")[-1].Jump()
        wantstophasejump = False
    return None

def detectHybrid(item: UObject) -> bool:
    if "CustomWeap_SupportMG_AjaxSpear" in str(item.DefinitionData.BalanceDefinition) and "acc5_Atlas_Ogre_Explosive" in str(item.DefinitionData.AccessoryPartDefinition):
        return True
    elif "CustomWeap_repeater_TheDove" in str(item.DefinitionData.BalanceDefinition) and "acc5_Hornet_Dahl_Corrosive" in str(item.DefinitionData.AccessoryPartDefinition):
        return True
    elif "CustomWeap_CombatShotgun_BoomStick" in str(item.DefinitionData.BalanceDefinition) and "acc5_Torgue_FriendlyFire" in str(item.DefinitionData.AccessoryPartDefinition):
        return True
    elif "CustomWeap_RocketLauncher_TheRoaster" in str(item.DefinitionData.BalanceDefinition) and "barrel2_Maliwan_Rhino" in str(item.DefinitionData.BarrelPartDefinition):
        return True
    elif "CustomWeap_Repeater_HyperionNemesis" in str(item.DefinitionData.BalanceDefinition) and "sight5_Hyperion_Invader" in str(item.DefinitionData.SightPartDefinition) and AllowNemvader.value == True:
        return True
    elif "CustomWeap_CombatShotgun_TKsWave" in str(item.DefinitionData.BalanceDefinition) and "mag2_Dahl_Bulldog" in str(item.DefinitionData.MagazinePartDefinition):
        return True
    elif "CustomWeap_SemiAutoSniper_ReaversEdge" in str(item.DefinitionData.BalanceDefinition) and "barrel1_Dahl_Penetrator" in str(item.DefinitionData.BarrelPartDefinition):
        return True
    elif "CustomWeap_SMG_BoneShredder" in str(item.DefinitionData.BalanceDefinition) and "body3_Tediore_Savior" in str(item.DefinitionData.BodyPartDefinition):
        return True
    elif "CustomWeap_Repeater_ChiquitoAmigo" in str(item.DefinitionData.BalanceDefinition) and "body3_Tediore_Protector" in str(item.DefinitionData.BodyPartDefinition):
        return True
    elif "CustomWeap_SemiAutoSniper_KyrosPower" in str(item.DefinitionData.BalanceDefinition) and "sight5_Atlas_Cyclops" in str(item.DefinitionData.SightPartDefinition):
        return True
    #elif "CustomWeap_Repeater_KnoxsGold" in str(item.DefinitionData.BalanceDefinition) and "acc4_DoubleShot" in str(item.DefinitionData.AccessoryPartDefinition) and AllowKnoxGemini.value == True:
    #    return True

    if MoreHybridsSupport.value == True:
        # extended hybrids:
        if "CustomWeap_Repeater_KnoxsGold" in str(item.DefinitionData.BalanceDefinition) and "acc4_SandS_Gemini" in str(item.DefinitionData.AccessoryPartDefinition):
            return True
        elif "CustomWeap_Repeater_LadiesFinger" in str(item.DefinitionData.BalanceDefinition) and "sight5_Hyperion_Invader" in str(item.DefinitionData.SightPartDefinition):
            return True
        elif "CustomWeap_Repeater_AthenasWisdom" in str(item.DefinitionData.BalanceDefinition) and "sight5_Hyperion_Invader" in str(item.DefinitionData.SightPartDefinition):
            return True
        elif "CustomWeap_SMG_Typhoon" in str(item.DefinitionData.BalanceDefinition) and "mag4_Dahl_Wildcat" in str(item.DefinitionData.MagazinePartDefinition):
            return True
        elif "CustomWeap_SupportMG_TheChopper" in str(item.DefinitionData.BalanceDefinition) and "mag5_VladofRevolution" in str(item.DefinitionData.MagazinePartDefinition):
            return True
        elif "CustomWeap_CombatShotgun_DahlJackal" in str(item.DefinitionData.BalanceDefinition) and "mag2_Dahl_Bulldog" in str(item.DefinitionData.MagazinePartDefinition):
            return True
        elif "CustomWeap_CombatRifle_TedioreAvenger" in str(item.DefinitionData.BalanceDefinition) and "body4_Tediore_Guardian" in str(item.DefinitionData.BodyPartDefinition):
            return True
        elif "CustomWeap_SniperRifle_JakobsBessie" in str(item.DefinitionData.BalanceDefinition) and "barrel4_Jakobs_Skullmasher" in str(item.DefinitionData.BarrelPartDefinition):
            return True
    return False

def DetectRareEridian(itemname: str) -> bool:
    if "Eridian Stampeding Spatter Gun" in itemname and EDStampedingSpatter.value == True:
        return True
    elif "Mega Cannon" in itemname and EDMegaCannon.value == True:
        return True
    elif "Eridian Firebomb" in itemname and EDFirebomb.value == True:
        return True
    elif "Eridian Fireball" in itemname and EDFireball.value == True:
        return True
    elif "Eridian Rolling Spatter Gun" in itemname and EDRollingSpatter.value == True:
        return True
    elif "Eridian Splat Gun" in itemname and EDSplatGun.value == True:
        return True
    
    return False

# peashooter: py unrealsdk.find_object("WeaponNamePartDefinition", "gd_weap_repeater_pistol.Title.Title_DamageLow1_Peashooter").Expressions[1].ComparisonOperator = 3

def GetDetectorSound(wantedcue: str) -> UObject:
    if wantedcue == "Eridian_Cue":
        try:
            sound = unrealsdk.find_object("SoundCue", "Transient.Bonk_Eridian_Detector_Sound_Cue")
            return sound
        except:
            rewardcue = unrealsdk.construct_object("SoundCue", ENGINE.Outer, "Bonk_Eridian_Detector_Sound_Cue", template_obj=unrealsdk.find_object("SoundCue", "Interface.User_Interface.UI_Accept_RewardCue"))
            rewardcue.VolumeMultiplier = float(EridianDetectorVolume.value)
            return rewardcue
    elif wantedcue == "Hybrid_Cue":
            try:
                sound = unrealsdk.find_object("SoundCue", "Transient.Bonk_Hybrid_Detector_Sound_Cue")
                return sound
            except:
                rewardcue = unrealsdk.construct_object("SoundCue", ENGINE.Outer, "Bonk_Hybrid_Detector_Sound_Cue", template_obj=unrealsdk.find_object("SoundCue", "Interface.User_Interface.UI_Accept_RewardCue"))
                rewardcue.VolumeMultiplier = float(HybridDetectorVolume.value)
                return rewardcue
    elif wantedcue == "Pearl_Cue":
            try:
                sound = unrealsdk.find_object("SoundCue", "Transient.Bonk_Pearl_Detector_Sound_Cue")
                return sound
            except:
                rewardcue = unrealsdk.construct_object("SoundCue", ENGINE.Outer, "Bonk_Pearl_Detector_Sound_Cue", template_obj=unrealsdk.find_object("SoundCue", "Interface.User_Interface.UI_Accept_RewardCue"))
                rewardcue.VolumeMultiplier = float(PearlDetectorVolume.value)
                return rewardcue
    elif wantedcue == "KnoxxCom_Cue":
        try:
            sound = unrealsdk.find_object("SoundCue", "Transient.Bonk_KnoxxCom_Sound_Cue")
            return sound
        except:
            completedcue = unrealsdk.construct_object("SoundCue", ENGINE.Outer, "Bonk_KnoxxCom_Sound_Cue", template_obj=unrealsdk.find_object("SoundCue", "Interface.User_Interface.UI_Objectives_CompletedCue"))
            completedcue.VolumeMultiplier = float(KnoxxComDetectorVolume.value)
            return completedcue
    elif wantedcue == "CustomItem_Cue":
        try:
            sound = unrealsdk.find_object("SoundCue", "Transient.Bonk_CustomItem_Sound_Cue")
            return sound
        except:
            completedcue = unrealsdk.construct_object("SoundCue", ENGINE.Outer, "Bonk_CustomItem_Sound_Cue", template_obj=unrealsdk.find_object("SoundCue", "Interface.User_Interface.Menu_CloseCue"))
            completedcue.VolumeMultiplier = float(CustomItemDetectorVolume.value)
            return completedcue

# 101-169 pearl rarity
@hook(hook_func="WillowGame.WillowPickup:InitializeFromInventory", hook_type=Type.POST)
def detectPearl(obj: UObject, __args: WrappedStruct, __ret: any, __func: BoundFunction) -> None:
    global ignorenextdrop, customitems
    if ignorenextdrop == True:
        ignorenextdrop = False
        return None
    if str(obj.Inventory.GetShortHumanReadableName()) != "":
        if str(obj.Inventory.GetShortHumanReadableName()).__contains__(" ") == True:
            if EridianDetector.value == True:
                itemname: list = str(obj.Inventory.GetShortHumanReadableName()).split(" ", 1)
                if DetectRareEridian(itemname[1]):
                    get_pc().myHUD.GetHUDMovie().AddCriticalText(0, "<font color = \"#fc9d05\" size = \"32\">Rare Eridian Drop Detected!</font>", 5.0, get_pc().myHUD.WhiteColor, get_pc().myHUD.WPRI)
                    get_pc().PlaySound(GetDetectorSound("Eridian_Cue"), False)
        if HybridDetector.value == True:
            if "WillowWeapon" in str(obj.Inventory):
                if detectHybrid(obj.Inventory) == True:
                    get_pc().myHUD.GetHUDMovie().AddCriticalText(0, "<font color=\"#ffadad\" size=\"32\">H</font><font color=\"#ffd6a5\" size=\"32\">y</font><font color=\"#fdffb6\" size=\"32\">b</font><font color=\"#caffbf\" size=\"32\">r</font><font color=\"#9bf6ff\" size=\"32\">i</font><font color=\"#a0c4ff\" size=\"32\">d</font> <font color=\"#bdb2ff\" size=\"32\">D</font><font color=\"#ffc6ff\" size=\"32\">r</font><font color=\"#ffadad\" size=\"32\">o</font><font color=\"#ffd6a5\" size=\"32\">p</font> <font color=\"#fdffb6\" size=\"32\">D</font><font color=\"#caffbf\" size=\"32\">e</font><font color=\"#9bf6ff\" size=\"32\">t</font><font color=\"#a0c4ff\" size=\"32\">e</font><font color=\"#bdb2ff\" size=\"32\">c</font><font color=\"#ffc6ff\" size=\"32\">t</font><font color=\"#ffadad\" size=\"32\">e</font><font color=\"#ffd6a5\" size=\"32\">d</font><font color=\"#fdffb6\" size=\"32\">!</font>", 5.0, get_pc().myHUD.WhiteColor, get_pc().myHUD.WPRI) # if this works its gonna look so fuckin cool
                    get_pc().PlaySound(GetDetectorSound("Hybrid_Cue"), False)
        if obj.InventoryRarityLevel > 100 and obj.InventoryRarityLevel < 170:
            if PearlDetector.value == True:
                get_pc().myHUD.GetHUDMovie().AddCriticalText(0, "<font color = \"#00ffc8\" size = \"32\">Pearl Drop Detected!</font>", 5.0, get_pc().myHUD.WhiteColor, get_pc().myHUD.WPRI)
                get_pc().PlaySound(GetDetectorSound("Pearl_Cue"), False)
        if CustomItemDetector.value == True:
            for item in customitems:
                if item.lower() in str(obj.Inventory.GetShortHumanReadableName()).lower():
                    get_pc().myHUD.GetHUDMovie().AddCriticalText(0, f"<font color = \"#{GetRarityColor(obj.InventoryRarityLevel)}\" size = \"20\">{obj.Inventory.GetShortHumanReadableName()} Drop Detected!</font>", 5.0, get_pc().myHUD.WhiteColor, get_pc().myHUD.WPRI)
                    get_pc().PlaySound(GetDetectorSound("CustomItem_Cue"), False)
        if KnoxxComDetector.value == True:
            if obj.Inventory.GetCategoryKey() == "Comm":
                if "loyalty" in str(obj.Inventory.DefinitionData.ItemDefinition).lower() or str(obj.Inventory.DefinitionData.BalanceDefinition) in ("InventoryBalanceDefinition'dlc3_gd_customitems.Items.CustomItem_ClassMod_Truxican'", "InventoryBalanceDefinition'dlc3_gd_customitems.Items.CustomItem_ClassMod_Specter'", "InventoryBalanceDefinition'dlc3_gd_customitems.Items.CustomItem_ClassMod_Ogre'", "InventoryBalanceDefinition'dlc3_gd_customitems.Items.CustomItem_ClassMod_Marine'"):
                    get_pc().myHUD.GetHUDMovie().AddCriticalText(0, f"<font color = \"#{GetRarityColor(obj.InventoryRarityLevel)}\" size = \"24\">Knoxx Com Drop Detected!</font>", 5.0, get_pc().myHUD.WhiteColor, get_pc().myHUD.WPRI)
                    get_pc().PlaySound(GetDetectorSound("KnoxxCom_Cue"), False)
        if AutoPickup.value == True:
            if "ammo" in obj.Inventory.GetCategoryKey().lower() or "money" in obj.Inventory.GetCategoryKey().lower() or "instahealth" in obj.Inventory.GetCategoryKey().lower() or "grenade" in obj.Inventory.GetCategoryKey().lower():
                if obj.Inventory.CanBeUsedBy(get_pc().Pawn):
                    obj.Components[1].SetCylinderSize(350, 350)

        # im kinda sorry for the following war crime. (apparently not really cuz i never changed it lol)
        if obj.InventoryRarityLevel > 100 and obj.InventoryRarityLevel < 170:
            if CrawTracker.value == True:
                if get_pc().GetInventoryPawn() == None:
                    return None
                for item in get_pc().GetInventoryPawn().EquippedItems:
                    if obj == item:
                        return None
                equippedweaps: list = [None, None, None, None]
                get_pc().GetInventoryPawn().InvManager.GetEquippedWeapons(equippedweaps[0], equippedweaps[1], equippedweaps[2], equippedweaps[3])
                for weapon in equippedweaps:
                    if obj == weapon:
                        return None
                if obj.Inventory.bSelectRandomPartsOnInitialization == False:
                    return None
                file = open(f"{SETTINGS_DIR}\\PearlCount.txt", "+r")
                numofdrops: int = 0
                numofdrops = int(file.read())
                numofdrops += 1
                file.seek(0)
                file.write(str(numofdrops))
                file.truncate()
                file.close()

                file1 = open(f"{SETTINGS_DIR}\\CrawKills.txt", "+r")
                run = int(file1.read())
                file1.close()
                if numofdrops != 0:
                    pearlodds: float = round(run / numofdrops, 2)
                    file2 = open(f"{SETTINGS_DIR}\\PearlOdds.txt", "+w")
                    file2.write(str(pearlodds))
                    file2.close()

                file3 = open(f"{SETTINGS_DIR}\\LastPearlRun.txt", "+w")
                file3.write(str(run))
                file3.close()
    return None

@hook(hook_func="Engine.SequenceOp:Activated", hook_type=Type.POST)
def forceTimeOfDay(obj: UObject, __args: WrappedStruct, __ret: any, __func: BoundFunction) -> None:
    if ForceSpecificToD.value == True and "WillowSeqAct_DayNightCycle" in str(obj):
        # bro cmon i tried way too much shit for it to be this fuckin simple
        obj.Position = DesiredTimeOfDay.value
        obj.ForceStartPosition = DesiredTimeOfDay.value
        ENGINE.GetCurrentWorldInfo().GRI.TimeOfDay = DesiredTimeOfDay.value
        ENGINE.GetCurrentWorldInfo().GRI.DayNightCycleRate = 0.0
        ENGINE.GetCurrentWorldInfo().GRI.DayNightCycleRateBaseValue = 0.0
    elif ForceSpecificToD.value == False and "WillowSeqAct_DayNightCycle" in str(obj):
        ENGINE.GetCurrentWorldInfo().GRI.DayNightCycleRate = TimeOfDayRate.value
        ENGINE.GetCurrentWorldInfo().GRI.DayNightCycleRateBaseValue = TimeOfDayRate.value
    return None

@hook(hook_func="WillowGame.WillowPawn:Died", hook_type=Type.POST)
def pawnDied(obj: UObject, __args: WrappedStruct, __ret: any, __func: BoundFunction) -> None:
    if LogAwesomeLevels.value == True:
        print(f"{obj.BalanceDefinitionState.BalanceDefinition.Grades[0].GradeModifiers.DisplayName}: ExpLevel: {obj.ExpLevel} GameStage: {obj.GameStage} AwesomeLevel: {obj.AwesomeLevel}")
    if CrawTracker.value == True:
        if str(obj.ControllerTemplate.AIClass.KilledStatID) == "STAT_PLAYER_KILLS_CRAWMERAX":
            file = open(f"{SETTINGS_DIR}\\CrawKills.txt", "+r")
            numofkills: int = 0
            numofkills = int(file.read())
            numofkills += 1
            file.seek(0)
            file.write(str(numofkills))
            file.truncate()
            file.close()

            file1 = open(f"{SETTINGS_DIR}\\PearlCount.txt", "+r")
            pearls = int(file1.read())
            file1.close()

            if pearls != 0:
                pearlodds: float = round(numofkills / pearls, 2)
                file2 = open(f"{SETTINGS_DIR}\\PearlOdds.txt", "+w")
                file2.write(str(pearlodds))
                file2.close()
    return None

@hook(hook_func="WillowGame.WillowHUDGFxMovie:AddCriticalText", hook_type=Type.PRE)
def DetectDetector(obj: UObject, __args: WrappedStruct, __ret: any, __func: BoundFunction) -> None:
    if DetectorDetector.value == True:
        string: str = "<font color = \"#fcbd02\" size = \"32\">Detector Detected!</font>"
        if str(__args.MessageString) == string:
            return None
        if "detected" in str(__args.MessageString).lower() or str(__args.MessageString) == "<font color=\"#ffadad\" size=\"32\">H</font><font color=\"#ffd6a5\" size=\"32\">y</font><font color=\"#fdffb6\" size=\"32\">b</font><font color=\"#caffbf\" size=\"32\">r</font><font color=\"#9bf6ff\" size=\"32\">i</font><font color=\"#a0c4ff\" size=\"32\">d</font> <font color=\"#bdb2ff\" size=\"32\">D</font><font color=\"#ffc6ff\" size=\"32\">r</font><font color=\"#ffadad\" size=\"32\">o</font><font color=\"#ffd6a5\" size=\"32\">p</font> <font color=\"#fdffb6\" size=\"32\">D</font><font color=\"#caffbf\" size=\"32\">e</font><font color=\"#9bf6ff\" size=\"32\">t</font><font color=\"#a0c4ff\" size=\"32\">e</font><font color=\"#bdb2ff\" size=\"32\">c</font><font color=\"#ffc6ff\" size=\"32\">t</font><font color=\"#ffadad\" size=\"32\">e</font><font color=\"#ffd6a5\" size=\"32\">d</font><font color=\"#fdffb6\" size=\"32\">!</font>":
            get_pc().myHUD.GetHUDMovie().AddCriticalText(0, string, 5.0, get_pc().myHUD.WhiteColor, get_pc().myHUD.WPRI)
    return None

lastchest = ""
@hook("WillowGame.WillowInteractiveObject:UseObject", Type.PRE)
def preuseobject(obj: UObject, args: WrappedStruct, ret: any, func: BoundFunction) -> None:
    global lastchest
    if TrackLanceChests.value == True and str(obj.InteractiveObjectDefinition.Name) == "InteractiveObj_crimson_Chest" and str(obj) != lastchest:
        lastchest = str(obj)
        file = open(f"{SETTINGS_DIR}\\lancechests.txt", "+r")
        numofopens: int = 0
        numofopens = int(file.read())
        numofopens += 1
        file.seek(0)
        file.write(str(numofopens))
        file.truncate()
        file.close()
    return None

@hook("WillowGame.WillowInteractiveObject:UseObject", Type.POST_UNCONDITIONAL)
def useobject(obj: UObject, args: WrappedStruct, ret: any, func: BoundFunction) -> None:
    if LogAwesomeLevels.value == True:
        print(f"{obj.InteractiveObjectDefinition.Name}: GameStage: {obj.GameStage} AwesomeLevel: {obj.AwesomeLevel}")

    if AutoPickup.value == True:
        for item in obj.Attached:
            if "pawn" not in str(item).lower() and "interpactor" not in str(item).lower():
                if "ammo" in item.Inventory.GetCategoryKey().lower() or "money" in item.Inventory.GetCategoryKey().lower() or "instahealth" in item.Inventory.GetCategoryKey().lower() or "grenade" in item.Inventory.GetCategoryKey().lower():
                    if item.Inventory.CanBeUsedBy(get_pc().Pawn):
                        get_pc().TouchedPickupable(item)
    return None

@hook("WillowGame.WillowPlayerController:TouchedPickupable", Type.POST)
def touchPickup(obj: UObject, args: WrappedStruct, ret: any, func: BoundFunction) -> None:
    if AutoPickup.value == True:
        if args.Pickup.Inventory != None:
            if "ammo" in args.Pickup.Inventory.GetCategoryKey().lower() or "money" in args.Pickup.Inventory.GetCategoryKey().lower() or "instahealth" in args.Pickup.Inventory.GetCategoryKey().lower() or "grenade" in args.Pickup.Inventory.GetCategoryKey().lower():
                if args.Pickup.Inventory.CanBeUsedBy(get_pc().Pawn):
                    args.Pickup.Inventory.DefinitionData.ItemDefinition.bAutomaticallyPickup = True
    return None

@hook("WillowGame.WillowInteractiveObject:TakeDamage", Type.PRE)
def TakeDamage(obj: UObject, args: WrappedStruct, ret: any, func: BoundFunction) -> None:
    if ShootableChests.value == True:
        if str(obj.InteractiveObjectDefinition.Name) in ("InteractiveObj_TreasureChest", "InteractiveObj_crimson_Chest", "InteractiveObj_Crate_Metal") and obj.bCanBeUsed:
            obj.UseObject(get_pc().Pawn)
    return None

@hook("WillowGame.WillowPlayerController:ClientHearDialog", Type.PRE)
def ClientHearDialog(obj: UObject, args: WrappedStruct, ret: any, func: BoundFunction) -> type[Block] | None:
    if args.DialogType.Name == "PlayerIdle" and DisableIdleCallouts.value == True:
        return Block
    return None

if Game.get_current() == Game.BL1E:
    @hook("WillowGame.WillowGFxLobbyTools:menuAddItem", Type.PRE)
    def menuAddItemHook(obj: UObject, args: WrappedStruct, ret: any, func: BoundFunction) -> type[Block] | None:
        if DisableQuitToDesktop.value == True and args.menuCaption == "$WillowMenu.Pause.QuitPC":
            return Block
        return None

@command("addcustomitem", description="Add a string to the custom item detector list")
def AddCustomItemToTrack(args: Namespace) -> None:
    global customitems
    customitems.append(str(args.item))
    file = open(f"{SETTINGS_DIR}\\CustomItemDetector.txt", "+w")
    file.write("")
    file.close()
    file1 = open(f"{SETTINGS_DIR}\\CustomItemDetector.txt", "+a")
    for item in customitems:
        file1.write(f"{item}\n")
    file1.close()
    
    print(f"Added {args.item} to the list")
    return None

AddCustomItemToTrack.add_argument("item", help="The string to search for in the item name")

@command("deletecustomitem", description="Remove a string from the custom item detector list")
def DeleteCustomItemToTrack(args: Namespace) -> None:
    global customitems
    if str(args.item) in customitems:
        customitems.remove(str(args.item))
        file = open(f"{SETTINGS_DIR}\\CustomItemDetector.txt", "+w")
        file.write("")
        file.close()
        file1 = open(f"{SETTINGS_DIR}\\CustomItemDetector.txt", "+a")
        for item in customitems:
            file1.write(f"{item}\n")
        file1.close()
        print(f"Removed {args.item} from the list")
    return None

DeleteCustomItemToTrack.add_argument("item", help="the string to remove")

@command("listcustomitems", description="Print out everything in the custom tracked items")
def ListCustomItems(args: Namespace) -> None:
    global customitems
    for item in customitems:
        print(item)
    return None

def Enable() -> None:
    global customitems
    if not os.path.isfile(f"{SETTINGS_DIR}\\lancechests.txt"):
        file = open(f"{SETTINGS_DIR}\\lancechests.txt", "+a")
        file.write("0")
        file.close()
    if not os.path.isfile(f"{SETTINGS_DIR}\\CustomItemDetector.txt"):
        file = open(f"{SETTINGS_DIR}\\CustomItemDetector.txt", "+a")
        file.close()
    else:
        file = open(f"{SETTINGS_DIR}\\CustomItemDetector.txt", "+r")
        for line in file.readlines():
            customitems.append(line.strip("\n"))
        file.close()
    return None

if Game.get_current() == Game.BL1E:
    build_mod(on_enable=Enable, options=[DesiredFPS, MsgDisplayTime, UseHLQNoclip, NoclipSpeed, PearlDetector, EridianDetector, EridianDetectorOptions, HybridDetector, AllowNemvader, MoreHybridsSupport, KnoxxComDetector, CustomItemDetector, DetectorDetector, DetectorVolumes, MapforTravel, CrawTracker, HoldFFSpeed, DisableBlueTunnel, DisableIdleCallouts, LogAwesomeLevels, TrackLanceChests, AutoPickup, ShootableChests, DisableQuitToDesktop, TimeOfDayOptions])
else:
    build_mod(on_enable=Enable, options=[FOV, DesiredFPS, MsgDisplayTime, UseHLQNoclip, NoclipSpeed, PearlDetector, EridianDetector, EridianDetectorOptions, HybridDetector, AllowNemvader, MoreHybridsSupport, KnoxxComDetector, CustomItemDetector, DetectorDetector, DetectorVolumes, MapforTravel, CrawTracker, HoldFFSpeed, DisableBlueTunnel, DisableIdleCallouts, LogAwesomeLevels, TrackLanceChests, AutoPickup, ShootableChests, TimeOfDayOptions])
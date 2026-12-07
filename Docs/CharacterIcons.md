# Character icons

Every character in this plugin has a square icon in `/Other5Characters/Icons`, named after its mesh
(`T_Icon_SKM_Manny`, `T_Icon_SKM_Quinn`, `T_Icon_SM_Countess`, `T_Icon_Gideon`). Character select, the HUD's
character icon and the Tab player list show them through each skin's **Portrait** (Other5 Character Skins).

## Making or refreshing the icons

The icons are photographed in the level `/Other5Characters/IconCapture/L_CharacterIconCapture`: a grey backdrop,
a key, fill and rim light, fixed exposure, and a camera (`IconCamera`, a Scene Capture 2D). It has no sky, fog or
weather, so every icon looks the same whatever the game's levels are doing.

In the editor, open the Output Log, switch its input box to **Python**, and run:

```
import other5_character_icons as icons
icons.capture()
```

The editor opens the capture level (building it the first time), stands every character mesh in the plugin in front
of the camera in turn, waits for it to load, and saves the picture over the old icon. Anything that uses the icons
keeps pointing at them. `icons.capture(['SKM_Quinn'])` redoes only the meshes named.

To change the look, move the level's lights or edit its `IconLook` post process volume, save the level, and capture
again. `icons.build_level(force=True)` rebuilds the level from the script and loses those changes.

A new character added to the plugin gets its icon the next time you capture.

## Using the icons in a creation

Set each skin's **Portrait** to its icon by hand, or let the editor do every skin at once:

```
import unreal
bp = unreal.load_asset('/YourCreation/Blueprints/BP_YourCharacter')
unreal.Other5EditorScripting.assign_fighter_portraits(bp, '/Other5Characters/Icons')
```

Then compile and save the Blueprint. A skin with no icon (your own character, for example) still gets a portrait
photographed live in the game.

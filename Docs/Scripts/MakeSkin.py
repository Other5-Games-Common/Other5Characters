# "Make Other5 skin" from a guide's Do it for me (Guide_OptionalSkins) or by hand:
#   py "<this file>" PACK=/Game/ParagonGideon SKIN=Tough [PLUGIN=Other5Gideon] [MAX_TEXTURE=2048]
#   py "<this file>" FOLDER=/Game/ParagonGideon/Characters/Heroes/Gideon/Skins/Tough
# Finds PACK's .../Skins/<SKIN> folder (or takes FOLDER) and makes it an optional skin of the character plugin whose
# character has the same skeleton, as the Content Browser's right-click > Make Other5 skin... does
# (Other5Tool's Other5SkinImport.cpp; other5.xyz/Creators/OptionalSkins).
import sys
import unreal

ARGS = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
folder = ARGS.get("FOLDER") or unreal.Other5SkinLibrary.find_pack_skin_folder(ARGS.get("PACK", "/Game"), ARGS.get("SKIN", ""))
if not folder:
    unreal.log_error("MakeSkin: no %s skin folder under %s yet (add the art pack from Fab first)" % (ARGS.get("SKIN", "any"), ARGS.get("PACK", "/Game")))
else:
    # Python returns the message when it worked and None when it didn't (the reason is in the log as "Make Other5 skin: ...").
    message = unreal.Other5SkinLibrary.make_other5_skin(folder, ARGS.get("PLUGIN", ""), ARGS.get("NAME", ""), int(ARGS.get("MAX_TEXTURE", "2048")))
    if message is None:
        unreal.log_error("MakeSkin: %s wasn't made a skin (see Make Other5 skin above)" % folder)
    else:
        unreal.log("MakeSkin: " + (message[-1] if isinstance(message, tuple) else message))

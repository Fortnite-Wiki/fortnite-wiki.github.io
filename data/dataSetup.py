import os
import json
import shutil
import time
import re
from pathlib import Path

from incremental_gzip import IncrementalGzip

t0 = time.time()
gzip_cache = IncrementalGzip(os.path.dirname(__file__))

def prune_generated_gz(root, keep):
    root = Path(root).resolve()
    if not root.is_relative_to(gzip_cache.root) or not root.exists():
        return
    for path in root.rglob("*.json.gz"):
        if path.resolve().is_relative_to(root) and path.resolve() not in keep:
            gzip_cache.remove(path)

def copy_if_changed(source, destination):
    raw = Path(source).read_bytes()
    destination = Path(destination)
    if destination.is_file() and destination.read_bytes() == raw:
        return False
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)
    return True

# The exported emote has no ItemName, so it would otherwise be omitted from the index.
MISSING_ITEM_NAMES = {"EID_TonicMailWeb": "Helicopter"}

def add_missing_item_name(data):
    changed = False
    for entry in data:
        name = MISSING_ITEM_NAMES.get(entry.get("Name"))
        if name and not entry.get("Properties", {}).get("ItemName", {}).get("LocalizedString"):
            entry.setdefault("Properties", {})["ItemName"] = {
                "Namespace": "", "Key": "", "SourceString": name, "LocalizedString": name
            }
            changed = True
    return changed

CONFIG_FILE = "mt_config.json"

config = {}
if os.path.exists(CONFIG_FILE):
    with open(CONFIG_FILE, "r") as f:
        config = json.load(f)

def get_exports_dir():
    if "fmodel_exports_dir" in config:
        return config["fmodel_exports_dir"]
    path = input("Enter your FModel Exports directory path: ").strip()
    with open(CONFIG_FILE, "w") as f:
        json.dump({"fmodel_exports_dir": path}, f)
    return path

BASE_DIR = os.path.join(get_exports_dir(), "FortniteGame")

BR_COSMETICS_DIR = os.path.join(
    BASE_DIR,
    r"Plugins\GameFeatures\BRCosmetics\Content\Athena\Items\Cosmetics"
)

OLD_BR_COSMETICS_DIR = os.path.join(
    BASE_DIR,
    r"Content\Athena\Items\Cosmetics"
)

KICKS_DIR = os.path.join(
    BASE_DIR,
    r"Plugins\GameFeatures\CosmeticShoes\Content\Assets\Items\Cosmetics"
)

FESTIVAL_COSMETICS_DIR = os.path.join(
    BASE_DIR,
    r"Plugins\GameFeatures\FM\SparksCosmetics\Content"
)

RACING_COSMETICS_DIR = os.path.join(
    BASE_DIR,
    r"Plugins\GameFeatures\VehicleCosmetics\Content\Mutable"
)

COMPANIONS_DIR = os.path.join(
    BASE_DIR,
    r"Plugins\GameFeatures\CosmeticCompanions\Content\Assets\Items"
)

DEFAULT_ATHENA_CHARACTER_DIR = os.path.join(
    BASE_DIR,
    r"Plugins\GameFeatures\DefaultCosmeticsAthena\Content\Characters\Items\Character"
)

SOLIDWAVE_CIDS_DIR = os.path.join(
    BASE_DIR,
    r"Plugins\GameFeatures\FNE\SolidWave\SolidWaveCosmetics\Content\CIDs"
)

COSMETICS_DIRS = [
    BR_COSMETICS_DIR,
    OLD_BR_COSMETICS_DIR,
    KICKS_DIR,
    FESTIVAL_COSMETICS_DIR,
    RACING_COSMETICS_DIR,
    COMPANIONS_DIR,
    DEFAULT_ATHENA_CHARACTER_DIR,
    SOLIDWAVE_CIDS_DIR
]

LOC_DIRECTORY = os.path.join(
    BASE_DIR,
    r"Content\Localization"
)

RACING_LOC_ROOT = os.path.join(
    BASE_DIR,
    r"Plugins\GameFeatures\VehicleCosmetics\Content\Localization"
)
RACING_LOC_DIRECTORY = os.path.join(RACING_LOC_ROOT, "VehicleCosmetics")
RACING_LOC_CHUNK_PATTERN = re.compile(r"^VehicleCosmetics_locchunk(\d+)$", re.IGNORECASE)

FIGURE_COSMETICS_DIR = os.path.join(
    BASE_DIR,
    r"Plugins\GameFeatures\Juno\FigureCosmetics\Content\Items"
)
DT_BEAN_MAP_FILE = os.path.join(
    BASE_DIR,
    r"Plugins\GameFeatures\FNE\Beanstalk\BeanstalkCosmetics\Content\Cosmetics\DataTables\DT_BeanCosmeticsMap.json"
)
NEW_BEANSTALK_DEF_DIR = os.path.join(
    BASE_DIR,
    r"Plugins\GameFeatures\FNE\Beanstalk\BeanstalkCosmetics\Content\Cosmetics\Def"
)

SETS_JSON_FILE = os.path.join(
    BASE_DIR,
    r"Content\Athena\Items\Cosmetics\Metadata\CosmeticSets.json"
)

SEARCH_TAGS_JSON_FILE = os.path.join(
    BASE_DIR,
    r"Content\Balance\DataTables\GeneratedSearchTagData.json"
)

DISPLAY_ASSETS_DIR = os.path.join(
    BASE_DIR,
    r"Plugins\GameFeatures\OfferCatalog\Content\NewDisplayAssets"
)
BUNDLE_DISPLAY_ASSETS_DIR = os.path.join(
    BASE_DIR,
    r"Plugins\GameFeatures\OfferCatalog\Content\DisplayAssets"
)

WEAPON_DEFINITIONS_DIR = os.path.join(
    BASE_DIR,
    r"Plugins\GameFeatures\BRCosmetics\Content\Athena\Items\Weapons"
)

OLD_WEAPON_DEFINITIONS_DIR = os.path.join(
    BASE_DIR,
    r"Content\Athena\Items\Weapons"
)

BANNER_ICONS_DIR = os.path.join(
    BASE_DIR,
    r"Plugins\GameFeatures\BRCosmetics\Content\Athena\Items\BannerIcons"
)

COMPANION_VARIANT_TOKENS_DIR = os.path.join(
    BASE_DIR,
    r"Plugins\GameFeatures\CosmeticCompanions\Content\Assets\Items\CosmeticVariantTokens"
)

COMPANION_FILTER_SET_DIR = os.path.join(
    BASE_DIR,
    r"Plugins/GameFeatures/CosmeticCompanions/Content/Data/VariantFilterSet"
)

CHARACTER_COLOR_SWATCHES_DIRS = [
    os.path.join(
        BASE_DIR,
        r"Content/Characters/CharacterColorSwatches/Misc"
    ),
    os.path.join(
        BASE_DIR,
        r"Plugins/GameFeatures/BRCosmetics/Content/Characters/CharacterColorSwatches/Misc"
    )
]

VALID_TYPES = {
    "AthenaCharacterItemDefinition",
    "AthenaBackpackItemDefinition",
    "AthenaPickaxeItemDefinition",
    "AthenaDanceItemDefinition",
    "AthenaGliderItemDefinition",
    "AthenaItemWrapDefinition",
    "AthenaLoadingScreenItemDefinition",
    "AthenaMusicPackItemDefinition",
    "AthenaSkyDiveContrailItemDefinition",
    "AthenaSprayItemDefinition",
    "AthenaEmojiItemDefinition",
    "AthenaPetCarrierItemDefinition",
    "AthenaPetItemDefinition",
    "AthenaToyItemDefinition",
    "CosmeticShoesItemDefinition",
    "SparksBassItemDefinition",
    "SparksDrumItemDefinition",
    "SparksGuitarItemDefinition",
    "SparksKeyboardItemDefinition",
    "SparksMicItemDefinition",
    "SparksAuraItemDefinition",
    "FortVehicleCosmeticsItemDefinition_Body",
    "FortVehicleCosmeticsItemDefinition_Skin",
    "FortVehicleCosmeticsItemDefinition_Wheel",
    "FortVehicleCosmeticsItemDefinition_DriftTrail",
    "FortVehicleCosmeticsItemDefinition_Booster",
    "CosmeticCompanionItemDefinition",
    "CosmeticCompanionReactFXItemDefinition",
    "FortVariantTokenType", # for companion emotes
}

_FILE_CACHE = {}

def load_json(filepath):
    if filepath in _FILE_CACHE:
        return _FILE_CACHE[filepath]
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            _FILE_CACHE[filepath] = data
            return data
    except:
        _FILE_CACHE[filepath] = None
        return None

def is_valid_json(data):
    return data and isinstance(data, list) and data[0]

def normalize_path(path, base_remove):
    rel_path = os.path.relpath(path, base_remove).replace("\\", "/")
    return rel_path

def get_set_id(props):
    for item in props.get("DataList", []):
        for tag in item.get("Tags", []):
            if tag.startswith("Cosmetics.Set."):
                return tag.replace("Cosmetics.Set.", "")
    return None

def build_index(dirs):
    index = []
    localization_keys = {}

    def should_skip_subdir(subdir):
        return subdir.endswith(("Archive", "Tandem", "Localization", "CosmeticVariantTokens", "QuestAssets", "TestItems", "Abilities", "Prototype"))

    def get_entry(data):
        return next((item for item in data if item.get("Type") in VALID_TYPES), None)

    def get_car_body_tag(props):
        restrictions = props.get("RestrictionDefinitions", [])
        if not restrictions:
            for item in props.get("DataList", []):
                for tag in item.get("Tags", []):
                    if tag.lower().startswith("vehiclecosmetics.body."):
                        return tag
        else:
            tag_dict = restrictions[0].get("RequiredTagQuery", {}).get("TagDictionary", [])
            if len(tag_dict) > 1:
                print(f"{entry.get('Name')} has two cars in its restriction tagDictionary???")
                return None
            return tag_dict[0].get("TagName") if tag_dict else None

    def get_weapon_definition(entry):
        if entry.get("Type") != "AthenaPickaxeItemDefinition":
            return ""

        ref = entry.get("Properties", {}).get("WeaponDefinition", {})
        weapon_definition = (ref.get("AssetPathName") or ref.get("ObjectPath") or "").split(".")[0].lstrip("/")
        if not weapon_definition:
            return ""

        if weapon_definition.startswith("SparksCosmetics/Items/Weapons/"):
            rel_path = weapon_definition.removeprefix("SparksCosmetics/")
            return f"cosmetics/Festival/{rel_path}.json"

        if (
            weapon_definition.startswith("BRCosmetics/Athena/Items/Weapons/") or
            weapon_definition.startswith("Game/Athena/Items/Weapons/")
        ):
            rel_path = weapon_definition.split("/Items/Weapons/", 1)[1]
            return f"cosmetics/Weapons/{rel_path}.json"

        return ""

    def get_companion_emotes(data):
        found_emotes = []
        for entry in data:
            if entry.get("Type") == "FortCosmeticContextualAnimSceneEmoteVariant":
                emoteOptions = entry.get("Properties").get("ContextualAnimSceneEmoteOptions")
                for emote in emoteOptions:
                    if emote.get("ContextualAnimSceneEmote").get("AssetPathName") != "":
                        emoteName = emote.get("VariantName").get("LocalizedString")
                        variantTag = emote.get("CustomizationVariantTag").get("TagName")

                        found_emotes.append({
                            "emoteName": emoteName,
                            "variantTag": variantTag
                        })
            elif entry.get("Type") == "CosmeticCompanionItemDefinition":
                this_companion = entry.get("Name")

        if not this_companion:
            return []

        found_variant_emotes = []
        for file in os.listdir(COMPANION_VARIANT_TOKENS_DIR):
            if not file.endswith('.json'):
                continue
            
            path = os.path.join(COMPANION_VARIANT_TOKENS_DIR, file)
            data = load_json(path)
            if not is_valid_json(data):
                continue

            entry = {}
            for check_entry in data:
                if check_entry.get("Type") == "FortVariantTokenType":
                    entry = check_entry

            props = entry.get("Properties", {})
          
            related_companion = (
                props.get("cosmetic_item", {})
                .get("ObjectPath", "RAAAAAAAA")
                .split('/')[-1]
                .split('.')[0]
            )
            
            if related_companion == this_companion:
                variantTag = props.get("VariantNameTag").get("TagName")
                variantID = entry.get("Name")
                itemNameKey = props.get("ItemName", {}).get("Key", "")
                
                found_variant_emotes.append({
                    "variantTag": variantTag,
                    "variantID": variantID,
                    "itemNameKey": itemNameKey
                })

        matched = []
        for emote in found_emotes:
            for variant in found_variant_emotes:
                if emote["variantTag"] == variant["variantTag"]:
                    matched.append({
                        "emoteName": emote["emoteName"],
                        "variantID": variant["variantID"],
                        "itemNameKey": variant["itemNameKey"]
                    })

        return matched

    def is_default_item(props):
        return any("Cosmetics.Source.DefaultItem" in item.get("Tags", []) for item in props.get("DataList", []))

    def should_keep_default_item(entry, directory):
        if entry.get("Name") in {"DefaultContrail", "DefaultGlider", "DefaultPickaxe"}:
            return True
        return directory == DEFAULT_ATHENA_CHARACTER_DIR and entry.get("Type") == "AthenaCharacterItemDefinition"

    def adjust_path(path, directory):
        rel_path = normalize_path(path, directory)
        if directory == KICKS_DIR:
            return "Shoes/" + rel_path
        elif directory == OLD_BR_COSMETICS_DIR and rel_path.startswith("PickAxes/"):
            return "Pickaxes/" + rel_path.removeprefix("PickAxes/")
        elif directory == FESTIVAL_COSMETICS_DIR:
            rel_path = rel_path.replace("Cosmetics/", "").replace("Items/Pickaxes/", "Items/PickAxes/")
            return "Festival/" + rel_path
        elif directory == RACING_COSMETICS_DIR:
            return "Racing/" + rel_path
        elif directory == COMPANIONS_DIR:
            return "Companions/" + rel_path
        elif directory in {DEFAULT_ATHENA_CHARACTER_DIR, SOLIDWAVE_CIDS_DIR}:
            return "Characters/" + rel_path
        return rel_path
    
    for directory in dirs:
        for subdir, _, files in os.walk(directory):
            if should_skip_subdir(subdir):
                continue
            for file in files:
                if not file.endswith('.json'):
                    continue
                if (directory == OLD_BR_COSMETICS_DIR
                        and os.path.isfile(os.path.join(BR_COSMETICS_DIR, os.path.relpath(subdir, directory), file))):
                    continue
                
                path = os.path.join(subdir, file)
                data = load_json(path)
                if not is_valid_json(data):
                    continue

                add_missing_item_name(data)

                entry = get_entry(data)
                if not entry:
                    continue
                
                cosmetic_id = entry.get("Name")
                props = entry.get("Properties", {})
                item_name = props.get("ItemName", {}).get("LocalizedString") or ""
                rel_path = adjust_path(path, directory)
                if item_name.strip().casefold() == "blank":
                    gzip_cache.preserve_blank_text(data, gzip_cache.root / "cosmetics" / (rel_path + ".gz"))
                    item_name = props.get("ItemName", {}).get("LocalizedString") or ""
                if not item_name and entry.get("Type") == "AthenaGliderItemDefinition":
                    item_name = cosmetic_id
                elif not item_name and cosmetic_id == "DefaultContrail":
                    item_name = props.get("ItemShortDescription", {}).get("LocalizedString") or cosmetic_id

                if not cosmetic_id or not item_name or (is_default_item(props) and not should_keep_default_item(entry, directory)):
                    continue
                    
                generated_tags = None
                for item in props.get("DataList", []):
                    if "GeneratedTagsIndexes" in item:
                        generated_tags = item["GeneratedTagsIndexes"]
                        break

                weapon_definition_path = get_weapon_definition(entry)
                car_body_tag = get_car_body_tag(props)
                set_id = get_set_id(props)

                companion_emotes = []
                if entry.get("Type") == "CosmeticCompanionItemDefinition":
                    companion_emotes = get_companion_emotes(data)

                item_entry = {
                    "id": cosmetic_id,
                    "name": item_name,
                    "path": rel_path
                }

                name_field = props.get("ItemName") or {}
                if name_field.get("Key"):
                    localization_keys[rel_path] = {
                        field: name_field[field]
                        for field in ("Key", "Namespace", "Category") if field in name_field
                    }

                if car_body_tag:
                    item_entry["carBodyTag"] = car_body_tag
                if set_id:
                    item_entry["setID"] = set_id
                if weapon_definition_path != "":
                    item_entry["weaponDefinition"] = weapon_definition_path

                if generated_tags:
                    item_entry["generatedSearchTagIndexes"] = generated_tags

                if companion_emotes != []:
                    for companion_emote in companion_emotes:
                        companion_emote_index = {
                            "id": companion_emote["variantID"],
                            "name": companion_emote["emoteName"],
                            "itemNameKey": companion_emote["itemNameKey"],
                            "companion_id": cosmetic_id,
                            "companionEmote": True
                        }

                        index.append(companion_emote_index)
                
                index.append(item_entry)
                
    return index, localization_keys

def build_jido_map(fig_dir):
    mapping = {}
    for root, _, files in os.walk(fig_dir):
        for file in files:
            if not file.endswith(".json"):
                continue
            file_path = os.path.join(root, file)
            data = load_json(file_path)
            if not data or not isinstance(data, list):
                continue
            for entry in data:
                if entry.get("Type") == "JunoAthenaCharacterItemOverrideDefinition":
                    jido_id = entry.get("Name")
                    asset_path = entry.get("Properties", {}) \
                                      .get("BaseAthenaCharacterItemDefinition", {}) \
                                      .get("AssetPathName", "")
                    if asset_path:
                        cosmetic_id = asset_path.split("/")[-1].split(".")[0]
                        mapping[cosmetic_id] = jido_id
                elif entry.get("Type") == "JunoAthenaDanceItemOverrideDefinition":
                    jido_id = entry.get("Name")
                    asset_path = entry.get("Properties", {}) \
                                      .get("BaseAthenaDanceItemDefinition", {}) \
                                      .get("AssetPathName", "")
                    if asset_path:
                        cosmetic_id = asset_path.split("/")[-1].split(".")[0]
                        mapping[cosmetic_id] = jido_id
                    
    return mapping

def build_bean_map(bean_file, new_bean_directory):
    mapping = {}
    data = load_json(bean_file)
    if not data or not isinstance(data, list):
        return mapping
    table = data[0]
    rows = table.get("Rows", {})
    for cid, row in rows.items():
        asset_path = row.get("Definition", {}).get("AssetPathName", "")
        if asset_path:
            bean_id = asset_path.split("/")[-1].split(".")[0]
            mapping[cid] = bean_id

    for root, _, files in os.walk(new_bean_directory):
        for file in files:
            if not file.endswith(".json") or not file.startswith("BIDO"):
                continue
            file_path = os.path.join(root, file)
            data = load_json(file_path)
            if not data or not isinstance(data, list):
                continue
            for entry in data:
                if entry.get("Type") == "BeanAthenaCharacterItemDefinitionOverride":
                    props = entry.get("Properties", {})
                    cid_asset_path = props.get("BaseAthenaCharacterItemDefinition", {}).get("AssetPathName", "")
                    cid = cid_asset_path.split("/")[-1].split(".")[0]

                    bean_asset_path = props.get("BeanAthenaCharacterItemDefinitionOverride", {}).get("AssetPathName", "")
                    bean_id = bean_asset_path.split("/")[-1].split(".")[0]

                    if bean_id != "" and cid != "":
                        mapping[cid] = bean_id
    return mapping

def build_sets_maps(sets_file):
    data = load_json(sets_file)
    if not data or not isinstance(data, list) or not data[0]:
        return {}, {}
    rows = data[0].get("Rows", {})
    names, keys = {}, {}
    for set_id, row in rows.items():
        dn = row.get("DisplayName", {})
        if ls := dn.get("LocalizedString"):
            names[set_id] = ls
        if k := dn.get("Key"):
            keys[set_id] = k
    return names, keys

def get_search_tags(search_tags_file):
    data = load_json(search_tags_file)
    if not data or not isinstance(data, list) or not data[0]:
        return {}
    
    output = []
    
    props = data[0].get("Properties", {})
    tags = props.get("LocalizedTags", [])

    for tag in tags:
        tag_name = tag.get("LocalizedString")
        if tag_name:
            output.append(tag_name)

    return output

bundle_re = re.compile(r"^DA_(?:((?:Character|CID)_([^/\n]+))|(([^/\n]+)_(?:Character|CID))|Feature(?:d)?_([^/\n]+?)_Bundle|Feature(?:d)?_([^/\n]*Starter[^/\n]*))$", re.IGNORECASE)

def build_starter_dav2_candidates(starter_id):
    variants = []

    def add(value):
        if value and value not in variants:
            variants.append(value)

    add(starter_id)
    add(re.sub(r"_StarterPack(?=$|_)", "StarterPack", starter_id, flags=re.IGNORECASE))
    add(re.sub(r"StarterQP\b", "Starter_QP", starter_id, flags=re.IGNORECASE))

    candidates = []
    for variant in variants:
        candidates.extend([
            f"DAv2_RMT_{variant}.json",
            f"DAv2_{variant}.json",
        ])
    return candidates

def build_bundle_index(index, localization_keys):
    # Build a quick lookup of DAv2 display asset files
    dav2_files = {}
    for droot, _, dfiles in os.walk(DISPLAY_ASSETS_DIR):
        for dfile in dfiles:
            if not dfile.endswith('.json'):
                continue
            rel = os.path.relpath(os.path.join(droot, dfile), DISPLAY_ASSETS_DIR).replace("\\", "/")
            dav2_files[dfile.lower()] = rel

    seen_bundle_ids = set()

    for root, _, files in os.walk(BUNDLE_DISPLAY_ASSETS_DIR):
        for file in files:
            if not file.endswith(".json"):
                continue
            file_path = os.path.join(root, file)
            data = load_json(file_path)
            if not data or not isinstance(data, list):
                continue
            for entry in data:
                if entry.get("Type") != "FortMtxOfferData":
                    continue

                props = entry.get("Properties", {}) or {}
                display = (props or {}).get("DisplayName") or {}
                bundle_name = display.get("LocalizedString") or display.get("SourceString") or display.get("CultureInvariantString")

                filename_no_ext = os.path.splitext(file)[0]
                m = bundle_re.search(filename_no_ext)
                if not m:
                    continue

                bundle_id = (
                    (f"DA_{m.group(1)}" if m.group(1) else None)
                    or (f"DA_{m.group(3)}" if m.group(3) else None)
                    or m.group(5)
                    or m.group(6)
                )
                character_part = m.group(2) or m.group(4)
                starter_part = m.group(6)
                if not bundle_id or bundle_id in seen_bundle_ids:
                    continue
                seen_bundle_ids.add(bundle_id)

                rel_da_path = os.path.relpath(file_path, BUNDLE_DISPLAY_ASSETS_DIR).replace("\\", "/")
                da_path = f"DA/{rel_da_path}"
                if display.get("Key"):
                    localization_keys[da_path] = {
                        "Key": display["Key"],
                        "Namespace": display.get("Namespace", "")
                    }

                # Try to find a matching DAv2 file in DISPLAY_ASSETS_DIR
                dav2_path = None
                candidates = [
                    f"DAv2_Bundle_Featured_{bundle_id}.json",
                    f"DAv2_Featured_Bundle_{bundle_id}.json",
                    f"DAv2_Bundle_{bundle_id}.json",
                ]
                if starter_part:
                    candidates.extend(build_starter_dav2_candidates(starter_part))
                if character_part:
                    character_part_base = character_part.replace("_Athena_Commando", "")
                    candidates.extend([
                        f"DAv2_Character_{character_part}.json",
                        f"DAv2_{character_part}_Character.json",
                        f"DAv2_CID_{character_part}.json",
                        f"DAv2_CID_{character_part_base}.json",
                        f"DAv2_{character_part}_CID.json",
                      f"DAv2_{character_part_base}_CID.json"
                    ])
                for cand in candidates:
                    cand_lower = cand.lower()
                    if cand_lower in dav2_files:
                        dav2_path = f"DAv2/{dav2_files[cand_lower]}"
                        break

                bundle_entry = {
                    "bundle_id": bundle_id,
                    "bundle_name": bundle_name,
                    "da_path": da_path,
                }
                if dav2_path:
                    bundle_entry["dav2_path"] = dav2_path

                index.append(bundle_entry)

    return index

def build_banner_index(index):
    for root, _, files in os.walk(BANNER_ICONS_DIR):
        for file in files:
            if not file.endswith(".json"):
                continue
            file_path = os.path.join(root, file)
            data = load_json(file_path)
            if not data or not isinstance(data, list):
                continue
            for entry in data:
                banner_id = entry.get("Name")
                if entry.get("Type") == "FortHomebaseBannerIconItemDefinition":
                    props = entry.get("Properties", {})

                    banner_icon = ""
                    for item in props.get("DataList", []):
                        if item.get("LargeIcon", {}) != {}:
                            banner_icon = item.get("LargeIcon").get("AssetPathName").split('/')[-1].split('.')[0]
                    if banner_icon == "":
                        for item in props.get("DataList", []):
                            if item.get("Icon", {}) != {}:
                                banner_icon = item.get("Icon").get("AssetPathName").split('/')[-1].split('.')[0]
                    set_id = get_set_id(props)

                    if set_id:
                        banner_entry = {
                            "banner_id": banner_id,
                            "banner_icon": banner_icon,
                            "setID": set_id
                        }

                        index.append(banner_entry)
    return index

def build_companion_style_index():
    output = []
    for file in os.listdir(COMPANION_VARIANT_TOKENS_DIR):
        if not file.endswith('.json'):
            continue
        
        path = os.path.join(COMPANION_VARIANT_TOKENS_DIR, file)
        data = load_json(path)
        if not is_valid_json(data):
            continue

        entry = {}
        for check_entry in data:
            if check_entry.get("Type") == "FortVariantTokenType":
                entry = check_entry

        props = entry.get("Properties", {})

        variantID = entry.get("Name")
        variantChannelTag = props.get("VariantChannelTag").get("TagName")
        variantNameTag = props.get("VariantNameTag").get("TagName")

        itemShortDescription = props.get("ItemShortDescription").get("LocalizedString")

        if itemShortDescription == "Style":
            output.append({
                "ID": variantID,
                "channelTag": variantChannelTag,
                "nameTag": variantNameTag
            })

    return output

print("Starting data setup...")

index, cosmetic_localization_keys = build_index(COSMETICS_DIRS)
jido_map = build_jido_map(FIGURE_COSMETICS_DIR)
bean_map = build_bean_map(DT_BEAN_MAP_FILE, NEW_BEANSTALK_DEF_DIR)
sets_map, localized_sets_map = build_sets_maps(SETS_JSON_FILE)
tags = get_search_tags(SEARCH_TAGS_JSON_FILE)
companion_style_index = build_companion_style_index()

display_assets_files = {}
for root, _, files in os.walk(DISPLAY_ASSETS_DIR):
    for file in files:
        if file.endswith(".json"):
            rel_path = os.path.relpath(os.path.join(root, file), DISPLAY_ASSETS_DIR).replace("\\", "/")
            display_assets_files.setdefault(file.lower(), []).append(rel_path)

def get_display_asset_keys(cid):
    keys = [
        f"DAv2_{cid}.json",
        f"DAv2_{cid.replace('Shoes', 'Shoe')}.json",
        f"DAv2_{cid.replace('_Athena_Commando', '')}.json",
    ]

    sparks_match = re.fullmatch(r"Sparks_(Bass|Drum|DrumKit|Guitar|Keytar|Mic)_(.+)", cid, re.IGNORECASE)
    if sparks_match:
        instrument = sparks_match.group(1)
        base_id = sparks_match.group(2)
        instruments = ["Drum", "DrumKit"] if instrument.lower().startswith("drum") else [instrument]
        for item_instrument in reversed(instruments):
            keys.insert(0, f"DAv2_Sparks_{base_id}_{item_instrument}.json")

    sparks_suffix_match = re.fullmatch(r"Sparks_(.+)_(Bass|Drum|DrumKit|Guitar|Keytar|Mic)", cid, re.IGNORECASE)
    if sparks_suffix_match:
        base_id = sparks_suffix_match.group(1)
        instrument = sparks_suffix_match.group(2)
        instruments = ["Drum", "DrumKit"] if instrument.lower().startswith("drum") else [instrument]
        for item_instrument in reversed(instruments):
            keys.insert(0, f"DAv2_Sparks_{base_id}_{item_instrument}.json")
            keys.append(f"DAv2_Sparks_{item_instrument}_{base_id}.json")

    return keys

def get_display_asset_season(path):
    match = re.search(r"(?:^|/)S(\d+)(?:/|$)", path, re.IGNORECASE)
    return int(match.group(1)) if match else -1

for entry in index:
    cid = entry["id"]
    if cid in jido_map:
        entry["jido"] = jido_map[cid]
    if cid in bean_map:
        entry["beanid"] = bean_map[cid]

    for key in get_display_asset_keys(cid):
        display_asset_paths = display_assets_files.get(key.lower())
        if display_asset_paths:
            latest_display_asset_path = max(display_asset_paths, key=get_display_asset_season)
            entry["dav2"] = f"DAv2/{latest_display_asset_path}"
            break

index = build_bundle_index(index, cosmetic_localization_keys)
index = build_banner_index(index)

index_json = json.dumps(index, indent=2, ensure_ascii=False, sort_keys=True)
index_raw = index_json.encode('utf-8')
gzip_cache.compress_bytes(index_raw, gzip_cache.root / "index.json.gz")
gzip_cache.compress_bytes(
    json.dumps(cosmetic_localization_keys, ensure_ascii=False, sort_keys=True).encode("utf-8"),
    gzip_cache.root / "hotfixes" / "cosmetic-keys.json.gz"
)

print(f"index.json.gz created with {len(index)} entries. "
          f"{len(jido_map)} have JIDO values, "
          f"{len(bean_map)} have BeanID values.")

with open("CosmeticSets.json", 'w', encoding='utf-8') as f:
    json.dump(sets_map, f, indent=2, ensure_ascii=False)

print(f"CosmeticSets.json created with {len(sets_map)} sets.")

with open("CosmeticSetLocalizations.json", 'w', encoding='utf-8') as f:
    json.dump(localized_sets_map, f, indent=2, ensure_ascii=False)

print(f"CosmeticSetLocalizations.json created with {len(localized_sets_map)} sets.")

with open("CosmeticSearchTags.json", 'w', encoding='utf-8') as f:
    json.dump(tags, f, indent=2, ensure_ascii=False)

print(f"CosmeticSearchTags.json created with {len(tags)} tags.")

with open("CompanionStyleVariantTokens.json", 'w', encoding='utf-8') as f:
    json.dump(companion_style_index, f, indent=2, ensure_ascii=False)

print(f"CompanionStyleVariantTokens.json created with {len(companion_style_index)} VTIDs.")

def copy_and_gzip(src_root, dest_root, label, filename_pattern=None):
    count = 0
    written_before = gzip_cache.written
    for subdir, _, files in os.walk(src_root):
        if "Archive" in subdir or "Tandem" in subdir or "Datatables" in subdir or "TestItems" in subdir or "Abilities" in subdir or ("Localization" not in src_root and "Localization" in subdir) or "CosmeticVariantTokens" in subdir or "QuestAssets" in subdir or "Prototype" in subdir:
            continue

        # Remove "Cosmetics" from the relative path if present
        rel = os.path.relpath(subdir, src_root)
        rel_parts = rel.split(os.sep)
        filtered_parts = [part for part in rel_parts if part != "Cosmetics"]
        if src_root == FESTIVAL_COSMETICS_DIR and len(filtered_parts) >= 2 and filtered_parts[0] == "Items" and filtered_parts[1] == "Pickaxes":
            filtered_parts[1] = "PickAxes"
        rel = os.path.join(*filtered_parts) if filtered_parts else ""

        dest_dir = os.path.join(dest_root, rel)
        os.makedirs(dest_dir, exist_ok=True)
        
        for file in files:
            if not file.endswith(".json"):
                continue
            if (src_root == OLD_BR_COSMETICS_DIR
                    and os.path.isfile(os.path.join(BR_COSMETICS_DIR, os.path.relpath(subdir, src_root), file))):
                continue
            if (rel == "Characters" and src_root in {BR_COSMETICS_DIR, OLD_BR_COSMETICS_DIR}
                    and os.path.isfile(os.path.join(DEFAULT_ATHENA_CHARACTER_DIR, file))):
                continue
            # Apply filename pattern filter if provided
            if filename_pattern:
                filename_no_ext = os.path.splitext(file)[0]
                if not filename_pattern.search(filename_no_ext):
                    continue
            src_path = os.path.join(subdir, file)
            dest_path = os.path.join(dest_dir, file + ".gz")
            raw = Path(src_path).read_bytes()
            if file == "EID_TonicMailWeb.json" and src_root == BR_COSMETICS_DIR:
                data = json.loads(raw)
                if add_missing_item_name(data):
                    raw = json.dumps(data, indent=2, ensure_ascii=False).encode("utf-8")
            gzip_cache.compress_bytes(raw, dest_path)
            count += 1
    print(f"{count} JSON files checked in {label}; {gzip_cache.written - written_before} compressed")

def copy_and_gzip_vehicle_localization(src_root, output_folder):
    """Copy and gzip one VehicleCosmetics localization folder, including chunks."""
    target_path = os.path.join(
        os.path.dirname(__file__),
        "localization",
        output_folder,
    )
    os.makedirs(target_path, exist_ok=True)

    keep = set()
    count = 0
    for root, _, files in os.walk(src_root):
        relative = os.path.relpath(root, src_root)
        for file in files:
            src_path = os.path.join(root, file)
            dest_path = os.path.join(target_path, relative, file)
            if file.endswith(".gz"):
                copy_if_changed(src_path, dest_path)
            else:
                dest_path += ".gz"
                gzip_cache.compress(src_path, dest_path)
                count += 1
            keep.add(Path(dest_path).resolve())

    prune_generated_gz(target_path, keep)
    print(
        f"Moved and compressed {count} VehicleCosmetics localization files "
        f"from {os.path.basename(src_root)}"
    )


# Process the original VehicleCosmetics localization folder, if present.
if os.path.isdir(RACING_LOC_DIRECTORY):
    copy_and_gzip_vehicle_localization(RACING_LOC_DIRECTORY, "VehicleCosmetics")

# Process chunked folders alongside VehicleCosmetics, e.g. VehicleCosmetics_locchunk1029.
if os.path.isdir(RACING_LOC_ROOT):
    racing_chunk_folders = sorted(
        (
            entry
            for entry in os.listdir(RACING_LOC_ROOT)
            if RACING_LOC_CHUNK_PATTERN.fullmatch(entry)
            and os.path.isdir(os.path.join(RACING_LOC_ROOT, entry))
        ),
        key=lambda folder: int(RACING_LOC_CHUNK_PATTERN.fullmatch(folder).group(1)),
    )
    for folder in racing_chunk_folders:
        copy_and_gzip_vehicle_localization(
            os.path.join(RACING_LOC_ROOT, folder),
            folder,
        )


def localization_folder_sort_key(folder):
    match = re.fullmatch(r"Fortnite_locchunk(\d+)", folder)
    if match:
        return (0, -int(match.group(1)), folder)
    if folder == "Fortnite":
        return (1, 0, folder)
    match = RACING_LOC_CHUNK_PATTERN.fullmatch(folder)
    if match:
        return (2, -int(match.group(1)), folder)
    if folder == "VehicleCosmetics":
        return (3, 0, folder)
    return (4, 0, folder)

def build_localization_index():
    localization_root = os.path.join(os.path.dirname(__file__), "localization")
    if not os.path.exists(localization_root):
        return

    legacy_sparks_root = os.path.join(localization_root, "SparksCosmetics")
    if os.path.exists(legacy_sparks_root):
        shutil.rmtree(legacy_sparks_root)

    folders = [
        entry
        for entry in os.listdir(localization_root)
        if not entry.startswith("UEFN") and os.path.isdir(os.path.join(localization_root, entry))
    ]
    folders.sort(key=localization_folder_sort_key)

    out_path = os.path.join(localization_root, "index.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(folders, f, indent=2, ensure_ascii=False)

    print(f"localization/index.json created with {len(folders)} folders.")

ccs_target_path = os.path.join(os.path.dirname(__file__), "cosmetics", "Characters", "ColorSwatches")
ccs_to_keep = set()
ccs_count = 0

for src_root in CHARACTER_COLOR_SWATCHES_DIRS:
    if not os.path.exists(src_root):
        continue

    for root, _, files in os.walk(src_root):
        relative = os.path.relpath(root, src_root)

        for file in files:
            src_path = os.path.join(root, file)
            dest_path = os.path.join(ccs_target_path, relative, file)
            
            if file.endswith('.gz'):
                copy_if_changed(src_path, dest_path)
            else:
                dest_path += '.gz'
                gzip_cache.compress(src_path, dest_path)
                ccs_count += 1
            
            ccs_to_keep.add(Path(dest_path).resolve())
    prune_generated_gz(ccs_target_path, ccs_to_keep)

    print(f"Moved and compressed {ccs_count} Character ColorSwatches")


# Move and compress Companion ColorSwatches/MaterialParameterSets

## these directories do contain a lot of other stuff - so be careful!
COMPANION_COLORS_AND_MATERIALS_DIRS = [
    os.path.join(BASE_DIR, r"Plugins\GameFeatures\CosmeticCompanions\Content\Assets\Biped"),
    os.path.join(BASE_DIR, r"Plugins\GameFeatures\CosmeticCompanions\Content\Assets\Quadruped"),
    os.path.join(BASE_DIR, r"Plugins\GameFeatures\CosmeticCompanions\Content\Assets\Other")
]
# Folder names Epic uses for the same thing. Anything listed here is normalized
# to the canonical name ("MaterialParameterSets" / "ColorSwatches") on output.
COMPANION_MPS_FOLDER_VARIANTS = {
    "MPS",
    "MaterialParameters",
    "MaterialParamaterSets",
    "MaterialParamSets",
    "MaterialParamSet",
    "MaterialParametrs",
    "MaterialParamSettings",
    "MaterialParametrSets",
}
COMPANION_CS_FOLDER_VARIANTS = {
    "ColorSwatch",
}

def move_and_compress_companion_colors_and_materials(src_dirs):
    count = 0
    keep = set()
    base_target = os.path.join(
        os.path.dirname(__file__),
        "cosmetics",
        "Companions"
    )

    for sub in ("ColorSwatches", "MaterialParameterSets"):
        target_path = os.path.join(base_target, sub)
        os.makedirs(target_path, exist_ok=True)

    for src_root in src_dirs:
        if not os.path.exists(src_root):
            continue
        
        for root, dirs, files in os.walk(src_root):
            folder_name = os.path.basename(root)
            # treat Epic's mistakes as MaterialParameterSets
            if folder_name in COMPANION_MPS_FOLDER_VARIANTS:
                folder_name = "MaterialParameterSets"
            # same for ColorSwatches variants (e.g. singular "ColorSwatch")
            elif folder_name in COMPANION_CS_FOLDER_VARIANTS:
                folder_name = "ColorSwatches"

            if folder_name not in ("ColorSwatches", "MaterialParameterSets"):
                direct_mps_files = [file for file in files if file.endswith(".json") and file.startswith("MPS_")]
                if direct_mps_files:
                    rel_path = os.path.relpath(root, src_root)
                    target_path = os.path.join(base_target, "MaterialParameterSets", rel_path)
                    os.makedirs(target_path, exist_ok=True)
                    for file in direct_mps_files:
                        shutil.copy2(os.path.join(root, file), os.path.join(target_path, file))
                direct_cs_files = [file for file in files if file.endswith(".json") and file.startswith("CS_")]
                if direct_cs_files:
                    rel_path = os.path.relpath(root, src_root)
                    target_path = os.path.join(base_target, "ColorSwatches", rel_path)
                    os.makedirs(target_path, exist_ok=True)
                    for file in direct_cs_files:
                        shutil.copy2(os.path.join(root, file), os.path.join(target_path, file))
                continue
            
            rel_path = os.path.relpath(root, src_root)
            # get path *above* the ColorSwatches/MaterialParameterSets folder
            parent_rel = os.path.dirname(rel_path)
            target_path = os.path.join(base_target, folder_name, parent_rel)
            os.makedirs(target_path, exist_ok=True)

            for subroot, _, subfiles in os.walk(root):
                inner_rel = os.path.relpath(subroot, root)
                dest_subdir = os.path.join(target_path, inner_rel)
                os.makedirs(dest_subdir, exist_ok=True)

                for file in subfiles:
                    shutil.copy2(os.path.join(subroot, file), os.path.join(dest_subdir, file))

    for root, _, files in os.walk(base_target):
        for file in files:
            if not file.endswith('.json') or not (file.startswith('CS_') or file.startswith('MPS_')):
                continue

            src_path = os.path.join(root, file)
            dest_path = src_path + '.gz'
            gzip_cache.compress(src_path, dest_path)
            keep.add(Path(dest_path).resolve())
            os.remove(src_path)
            count += 1

    # FModel can omit companion material assets that still have useful data.
    # Keep those existing outputs and report them instead of deleting them.
    retained = 0
    for sub in ("ColorSwatches", "MaterialParameterSets"):
        target_path = Path(base_target, sub)
        if not target_path.exists():
            continue
        for destination in target_path.rglob("*.json.gz"):
            if destination.resolve() not in keep:
                retained += 1
    print(f"Kept {retained} existing ColorSwatches/MaterialParameterSets outputs not in this export")
    print(f"Moved and compressed {count} ColorSwatches/MaterialParameterSets for Companions")

def move_and_compress_lego():
    jbp_count = 0
    prop_count = 0
    keep = set()
    juno_root = os.path.join(BASE_DIR, r"Plugins\GameFeatures\Juno")
    target_decor = os.path.join(os.path.dirname(__file__), "LEGO", "Decor Bundles")
    target_props = os.path.join(os.path.dirname(__file__), "LEGO", "CraftingFormulas")

    for target in (target_decor, target_props):
        os.makedirs(target, exist_ok=True)

    if os.path.exists(juno_root):
        for root, _, files in os.walk(juno_root):
            for file in files:
                if not file.endswith(".json"):
                    continue

                if file.startswith("JBPID_"):
                    src_path = os.path.join(root, file)
                    dest_path = os.path.join(target_decor, file + ".gz")
                    gzip_cache.compress(src_path, dest_path)
                    keep.add(Path(dest_path).resolve())
                    jbp_count += 1
                    continue

                if "_CraftingFormulas.json" in file:
                    src_path = os.path.join(root, file)
                    dest_path = os.path.join(target_props, file + ".gz")
                    gzip_cache.compress(src_path, dest_path)
                    keep.add(Path(dest_path).resolve())
                    prop_count += 1

    if os.path.exists(juno_root):
        for target in (target_decor, target_props):
            prune_generated_gz(target, keep)
    print(f"Moved and compressed {jbp_count} JBPID JSON files to LEGO/Decor Bundles")
    print(f"Moved and compressed {prop_count} _CraftingFormulas JSON files to LEGO/CraftingFormulas")


def build_jbpid_index():
    juno_root = os.path.join(BASE_DIR, r"Plugins\GameFeatures\Juno")
    out_dir = os.path.join(os.path.dirname(__file__), "LEGO")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "jbpid_index.json")

    entries = []

    if os.path.exists(juno_root):
        for root, _, files in os.walk(juno_root):
            for file in files:
                if not (file.endswith(".json") and file.startswith("JBPID_")):
                    continue

                data = load_json(os.path.join(root, file))
                if not data or not isinstance(data, list):
                    continue

                entry = next((e for e in data if e.get("Type") == "JunoBuildingPropAccountItemDefinition"), None)
                if not entry:
                    entry = data[0] if isinstance(data[0], dict) else None
                if not entry:
                    continue

                props = entry.get("Properties", {})
                jbp_id = entry.get("Name")
                name = props.get("ItemName", {}).get("LocalizedString")

                tag = ""
                for dl in props.get("DataList", []):
                    if isinstance(dl, dict) and isinstance(dl.get("Tags"), list) and dl.get("Tags"):
                        for dlTag in dl.get("Tags"):
                            if dlTag.lower().startswith("juno.accountitems.unlock.buildingprop."):
                                tag = dlTag
                                break

                if jbp_id and name:
                    entries.append({"id": jbp_id, "name": name, "tag": tag})

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(entries, f, indent=2, ensure_ascii=False)

    print(f"jbpid_index.json created with {len(entries)} entries in LEGO/")


def build_prop_indexes():
    juno_root = os.path.join(BASE_DIR, r"Plugins\GameFeatures\Juno")
    out_dir = os.path.join(os.path.dirname(__file__), "LEGO")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "jbid_index.json")

    entries = []

    if os.path.exists(juno_root):
        for root, _, files in os.walk(juno_root):
            for file in files:
                if not ("_CraftingFormulas.json" in file):
                    continue

                data = load_json(os.path.join(root, file))
                if not data or not isinstance(data, list):
                    continue

                table = next((e for e in data if isinstance(e, dict) and e.get("Type") == "DataTable"), None)
                if not table:
                    table = data[0] if isinstance(data[0], dict) else None
                if not table:
                    continue

                rows = table.get("Rows", {}) or {}
                for row_id, row in rows.items():
                    if not isinstance(row, dict):
                        continue

                    name = row.get("DisplayName", {}).get("LocalizedString") or row.get("DisplayName", {}).get("CultureInvariantString")
                    attribute_tags = row.get("AttributeTags", []) or []

                    reqs = []
                    req_map = {}
                    for ing in row.get("RequiredIngredients", []) or []:
                        if not isinstance(ing, dict):
                            continue
                        tags = ing.get("IngredientTags", []) or []
                        count = ing.get("Count")
                        if tags and count is not None:
                            reqs.append({"tag": tags[0], "count": count})
                            req_map[tags[0]] = count

                    if row_id and name:
                        entries.append({
                            "id": row_id,
                            "name": name,
                            "attributeTags": attribute_tags,
                            "requiredIngredients": req_map
                        })

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(entries, f, indent=2, ensure_ascii=False)

    print(f"jbid_index.json created with {len(entries)} entries in LEGO/")

    filtered_entries = [e for e in entries if any(tag.lower().startswith("juno.accountitems.unlock.buildingprop.") for tag in e.get("attributeTags", []))]
    out_path_filtered = os.path.join(out_dir, "buildingprop_index.json")
    with open(out_path_filtered, "w", encoding="utf-8") as f:
        json.dump(filtered_entries, f, indent=2, ensure_ascii=False)
    
    print(f"buildingprop_index.json created with {len(filtered_entries)} entries in LEGO/")

move_and_compress_lego()

build_jbpid_index()
build_prop_indexes()

move_and_compress_companion_colors_and_materials(COMPANION_COLORS_AND_MATERIALS_DIRS)

copy_and_gzip(BR_COSMETICS_DIR, os.path.join(os.path.dirname(__file__), "cosmetics"), "cosmetics")
copy_and_gzip(OLD_BR_COSMETICS_DIR, os.path.join(os.path.dirname(__file__), "cosmetics"), "cosmetics (old FortniteGame/Content/Athena/Items/Cosmetics folder)")
copy_and_gzip(KICKS_DIR, os.path.join(os.path.dirname(__file__), "cosmetics", "Shoes"), "cosmetics/Shoes")
copy_and_gzip(FESTIVAL_COSMETICS_DIR, os.path.join(os.path.dirname(__file__), "cosmetics", "Festival"), "cosmetics/Festival")
copy_and_gzip(RACING_COSMETICS_DIR, os.path.join(os.path.dirname(__file__), "cosmetics", "Racing"), "cosmetics/Racing")
copy_and_gzip(COMPANIONS_DIR, os.path.join(os.path.dirname(__file__), "cosmetics", "Companions"), "cosmetics/Companions")
copy_and_gzip(DEFAULT_ATHENA_CHARACTER_DIR, os.path.join(os.path.dirname(__file__), "cosmetics", "Characters"), "cosmetics/Characters (DefaultCosmeticsAthena)")
copy_and_gzip(SOLIDWAVE_CIDS_DIR, os.path.join(os.path.dirname(__file__), "cosmetics", "Characters"), "cosmetics/Characters (SolidWave)")
copy_and_gzip(LOC_DIRECTORY, os.path.join(os.path.dirname(__file__), "localization"), "localization")
build_localization_index()
copy_and_gzip(DISPLAY_ASSETS_DIR, os.path.join(os.path.dirname(__file__), "DAv2"), "DAv2")
copy_and_gzip(BUNDLE_DISPLAY_ASSETS_DIR, os.path.join(os.path.dirname(__file__), "DA"), "DA (Bundle)", bundle_re)
copy_and_gzip(WEAPON_DEFINITIONS_DIR, os.path.join(os.path.dirname(__file__), "cosmetics/Weapons"), "cosmetics/Weapons")
copy_and_gzip(OLD_WEAPON_DEFINITIONS_DIR, os.path.join(os.path.dirname(__file__), "cosmetics/Weapons"), "cosmetics/Weapons (default pickaxe)", re.compile(r"^WID_Harvest_Pickaxe_Athena_C_T01$"))
copy_and_gzip(BANNER_ICONS_DIR, os.path.join(os.path.dirname(__file__), "banners"), "banners")
copy_and_gzip(COMPANION_FILTER_SET_DIR, os.path.join(os.path.dirname(__file__), "cosmetics", "Companions", "VariantFilterSets"), "cosmetics/Companions/VariantFilterSets")
gzip_cache.save()
print(f"Gzip output: {gzip_cache.written} compressed, {gzip_cache.reused} reused")
report_path = Path(__file__).resolve().parent.parent / "temp" / "datasetup-changes.txt"
report_counts = gzip_cache.write_report(report_path)
if sum(report_counts.values()):
    shutil.copyfile(report_path, Path(__file__).resolve().parent / "datasetup-changes.txt")
print(f"Change report: {report_path} ({sum(report_counts.values())} files)")
print(f"Completed in {time.time() - t0:.2f}s")

try:
    input("\nPress Enter to exit...")
except EOFError:
    pass

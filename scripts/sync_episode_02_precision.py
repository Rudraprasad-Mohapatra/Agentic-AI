#!/usr/bin/env python3
"""
scripts/sync_episode_02_precision.py
Updates episode_02_doha_2_hariharan.json with millisecond-exact speech recognition
timestamps, restored Bala-Budhi-Vidya alignment for the synthesis prayer,
zero repetitive loops, and cinematic slow-motion pacing.
Also regenerates 16:9 and 9:16 ASS and SRT subtitles.
"""

import json
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
SB_PATH = BASE_DIR / "episode_02_doha_2_hariharan.json"

ALL_SHOTS = [
    # Beat 01: Sacred Doha Line 1 Recitation (0.00s - 11.45s)
    {
        "id": "01a",
        "parent_beat": "01",
        "duration": 3.82,
        "narration_script": "बुद्धिहीन तनु जानिके (Devotional Recitation)",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "बुद्धिहीन तनु जानिके - अपने सीमित ज्ञान और देह-भाव का बोध",
        "subtitle_english": "Buddhiheen Tanu Janike - Acknowledging mortal limitations",
        "shot_scale": "Establishing Altar Push-in (Frame 1 Hook)",
        "camera_vector": "Majestic slow dolly push forward into glowing sanctum",
        "motion_prompt": "Majestic slow dolly push forward towards the glowing brass lamp altar with flame embers and incense smoke drifting",
        "keyframe_prompt": "Cinematic establishing shot of Lord Hanuman inside ancient sandstone temple sanctum, ornate brass diyas, floating incense smoke, 35mm grain",
        "file": "01_Camera_pushing_into_temple_sanctum_hanuman_ji_inside.mp4"
    },
    {
        "id": "01b",
        "parent_beat": "01",
        "duration": 3.82,
        "narration_script": "सुमिरौ (Devotional Recitation)",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "सुमिरौ पवन-कुमार - पवनपुत्र श्री हनुमान का पावन स्मरण",
        "subtitle_english": "Sumirau Pavana-Kumara - Meditating upon the Son of the Wind",
        "shot_scale": "Macro Probe Chanting Insert",
        "camera_vector": "Macro tracking along wooden beads",
        "motion_prompt": "Slow smooth macro glide tracking along sacred brown tulsi beads with subtle dust motes floating",
        "keyframe_prompt": "Extreme macro probe lens shot of fingers gently turning sacred tulsi mala beads in prayer, temple stone in background, 35mm grain",
        "file": "ep2_01b_macro_tulsi_mala_chanting.mp4"
    },
    {
        "id": "01c",
        "parent_beat": "01",
        "duration": 3.81,
        "narration_script": "पवन-कुमार (Devotional Recitation)",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "पवन-कुमार - प्राण-वायु के स्वामी संकटमोचन",
        "subtitle_english": "Pavana-Kumara - Lord of the Life-Breath and Dispeller of Sorrows",
        "shot_scale": "Heroic Low-Angle Dynamic",
        "camera_vector": "Fast dynamic upward tilt into wind",
        "motion_prompt": "Dynamic low-angle upward tilt into the roaring wind vortex as golden embers weave around Lord Hanuman silhouette",
        "keyframe_prompt": "Monumental low-angle shot of Lord Hanuman on mountain cliff amidst swirling celestial wind, billowing saffron cape, chiseled stone, 35mm grain",
        "file": "ep2_01c_pavan_putra_celestial_wind_vortex.mp4"
    },

    # Beat 02 & 03: Part 1 Narration (Line 1 Teaching, 11.45s - 61.35s = 49.90s)
    {
        "id": "02a",
        "parent_beat": "02",
        "duration": 4.60,
        "narration_script": "चलिए, इस दोहे को अब बहुत ध्यान से समझते हैं।",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "चलिए, इस दोहे को अब बहुत ध्यान से समझते हैं",
        "subtitle_english": "Let us understand this sacred Doha with deep reverence",
        "shot_scale": "Medium Devotional Bow",
        "camera_vector": "Gentle tilt down following forehead to floor",
        "motion_prompt": "Gentle camera tilt down following the humble bow, holding steady as forehead rests against sacred temple floor with curling incense smoke",
        "keyframe_prompt": "Cinematic shot of humble devotee in saffron cloth bowing deeply until forehead touches ancient black basalt stone floor, warm lamp embers, 35mm grain",
        "file": "ep2_02a_devotee_bowing_floor_surrender.mp4"
    },
    {
        "id": "02b",
        "parent_beat": "02",
        "duration": 4.10,
        "narration_script": "'बुद्धिहीन तनु जानिके'...",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "'बुद्धिहीन तनु जानिके' यानी स्वयं को सीमित समझ वाला मानना",
        "subtitle_english": "Buddhiheen Tanu Janike - Acknowledging our finite intellect",
        "shot_scale": "Macro Devotional Insert",
        "camera_vector": "Slow macro push into joined palms",
        "motion_prompt": "Slow macro dolly push forward onto folded hands with rudraksha beads as curling incense smoke drifts past",
        "keyframe_prompt": "Extreme macro shot of folded praying hands wrapped in dark rudraksha beads, golden altar light reflections, chiseled stone, 35mm grain",
        "file": "04b_macro_folded_hands_rudraksha.mp4"
    },
    {
        "id": "02c",
        "parent_beat": "02",
        "duration": 4.10,
        "narration_script": "...यानी तुलसीदास जी कह रहे हैं कि मैं स्वयं को सीमित बुद्धि और समझ वाला मानता हूँ।",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "तुलसीदास जी कहते हैं: मैं सीमित बुद्धि और समझ वाला हूँ",
        "subtitle_english": "Tulsidas says: I consider myself limited in understanding",
        "shot_scale": "Atmospheric Wide Metaphor",
        "camera_vector": "Slow backward dolly revealing vast dark hall",
        "motion_prompt": "Slow backward camera dolly pulling away from the lone flame revealing vast shadowy stone hall with floating dust particles",
        "keyframe_prompt": "Cinematic wide shot of solitary small clay diya burning with fragile golden flame in colossal shadowy ancient stone temple hall, 35mm grain",
        "file": "ep2_02c_single_diya_infinite_darkness.mp4"
    },
    {
        "id": "02d",
        "parent_beat": "02",
        "duration": 3.60,
        "narration_script": "मुझे सब कुछ नहीं आता, मेरा ज्ञान अधूरा है।",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "मुझे सब कुछ नहीं आता, मेरा ज्ञान अधूरा है",
        "subtitle_english": "I do not know everything; my knowledge is incomplete",
        "shot_scale": "Atmospheric Seeker Journey",
        "camera_vector": "Tracking forward through misty path",
        "motion_prompt": "Slow forward tracking dolly following pilgrim footsteps as heavy morning mist and incense smoke swirl gently",
        "keyframe_prompt": "Cinematic wide shot of pilgrim walking forward along ancient stone mountain stairway wrapped in dense mist, 35mm grain",
        "file": "ep2_03b_seeker_walking_through_mist.mp4"
    },
    {
        "id": "02e",
        "parent_beat": "02",
        "duration": 3.70,
        "narration_script": "यहाँ तुलसीदास जी हमें एक बहुत बड़ी सीख देते हैं।",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "यहाँ तुलसीदास जी हमें एक बहुत बड़ी सीख देते हैं",
        "subtitle_english": "Here Tulsidas imparts a profound spiritual lesson",
        "shot_scale": "Golden Spiritual Illumination",
        "camera_vector": "Slow forward glide into blessing light",
        "motion_prompt": "Slow forward tracking glide as golden blessing light illuminates temple stone corridor and floating dust motes",
        "keyframe_prompt": "Medium cinematic shot of golden spiritual blessing light washing over meditating devotee inside stone temple corridor, warm embers, 35mm grain",
        "file": "05c_golden_blessing_light_devotee.mp4"
    },
    {
        "id": "02f",
        "parent_beat": "02",
        "duration": 4.00,
        "narration_script": "जब हम भगवान के सामने प्रार्थना करते हैं, तो हमें अपने ज्ञान और अहंकार का घमंड छोड़कर...",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "भगवान के सामने ज्ञान और अहंकार का घमंड छोड़ना चाहिए",
        "subtitle_english": "Surrender intellectual pride and ego before God",
        "shot_scale": "Metaphorical Spiritual Transformation",
        "camera_vector": "Tracking push as shadow dissolves",
        "motion_prompt": "Smooth tracking push-in as dark shadowy edges evaporate cleanly into sparkling golden embers and incense smoke",
        "keyframe_prompt": "Ethereal cinematic shot of dark shadow silhouette of human pride gently disintegrating into golden dust particles and smoke, 35mm grain",
        "file": "ep2_02d_dissolving_shadow_of_human_ego.mp4"
    },
    {
        "id": "02g",
        "parent_beat": "02",
        "duration": 4.00,
        "narration_script": "...विनम्र भाव से जाना चाहिए।",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "विनम्र भाव से भगवान की शरण में जाना चाहिए",
        "subtitle_english": "Approach the Divine with sincere humility",
        "shot_scale": "Devotional Surrender Ground View",
        "camera_vector": "Gentle downward tilt on bowing devotee",
        "motion_prompt": "Slow steady downward tilt holding on joined hands and forehead resting against cold stone floor with scattering flame reflections",
        "keyframe_prompt": "Close-up of devotee in saffron cloth bowing humbly against black basalt temple stone, jasmine petals, warm lamp embers, 35mm grain",
        "file": "ep2_02a_devotee_bowing_floor_surrender.mp4"
    },
    {
        "id": "03a",
        "parent_beat": "03",
        "duration": 4.35,
        "narration_script": "'सुमिरौं पवन-कुमार' यानी हे पवनपुत्र हनुमान जी...",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "'सुमिरौं पवन-कुमार' - हे पवनपुत्र हनुमान जी",
        "subtitle_english": "'Sumirau Pavana-Kumara' - O Son of the Celestial Wind",
        "shot_scale": "Dynamic Nature Sweeping Wind",
        "camera_vector": "Forward tracking rush following golden breeze",
        "motion_prompt": "Camera tracking forward rush following swirling ribbon of golden wind through temple banyan tree with drifting dust",
        "keyframe_prompt": "Cinematic low-angle shot of golden wind sweeping through ancient temple courtyard, saffron leaves dancing, glowing dust motes, 35mm grain",
        "file": "ep2_03a_pavan_putra_wind_over_pilgrim.mp4"
    },
    {
        "id": "03b",
        "parent_beat": "03",
        "duration": 4.35,
        "narration_script": "...मैं आपका स्मरण करता हूँ, आपकी शरण में आता हूँ।",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "मैं आपका स्मरण करता हूँ, आपकी शरण में आता हूँ",
        "subtitle_english": "I remember You and surrender at Your lotus feet",
        "shot_scale": "Close-Up Hero Countenance",
        "camera_vector": "Slow push-in on loving divine expression",
        "motion_prompt": "Slow gentle dolly push into Lord Hanuman serene countenance as soft incense smoke curls gently across the altar",
        "keyframe_prompt": "Cinematic close-up portrait of Lord Hanuman looking with profound compassion, golden mukut catching warm fire flame, 35mm grain",
        "file": "04_God_Lord_Hanuman_looking_up_serenely_b0383910.mp4"
    },
    {
        "id": "03c",
        "parent_beat": "03",
        "duration": 3.50,
        "narration_script": "अब समझिए, तुलसीदास जी हनुमान जी को क्यों याद कर रहे हैं?",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "तुलसीदास जी हनुमान जी को क्यों याद कर रहे हैं?",
        "subtitle_english": "Why does Tulsidas invoke Lord Hanuman?",
        "shot_scale": "Kinetic Temple Aisle Rush",
        "camera_vector": "Ground level tracking push towards altar",
        "motion_prompt": "Fast dynamic ground rush forward along carved stone temple walkway with warm diya flame embers glowing",
        "keyframe_prompt": "Dynamic low-angle tracking shot along ancient carved temple floor towards glowing sanctum, incense smoke, 35mm grain",
        "file": "01a_ground_rush_temple_floor.mp4"
    },
    {
        "id": "03d",
        "parent_beat": "03",
        "duration": 2.90,
        "narration_script": "क्योंकि उन्हें अपनी सीमाओं का एहसास है...",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "क्योंकि उन्हें अपनी मानवीय सीमाओं का गहरा एहसास है...",
        "subtitle_english": "Because he is acutely aware of human limitations...",
        "shot_scale": "Macro Mindful Chanting",
        "camera_vector": "Macro glide along sacred prayer beads",
        "motion_prompt": "Macro tracking glide along brown tulsi beads with subtle sunlight glint and floating dust motes",
        "keyframe_prompt": "Macro shot of fingers counting tulsi mala beads in prayer, dark temple stone in background, warm embers, 35mm grain",
        "file": "ep2_01b_macro_tulsi_mala_chanting.mp4"
    },
    {
        "id": "03e",
        "parent_beat": "03",
        "duration": 3.35,
        "narration_script": "...और वे जानते हैं कि सही मार्ग पर चलने के लिए...",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "...और वे जानते हैं कि धर्म के सही मार्ग पर चलने के लिए...",
        "subtitle_english": "...and he knows that to walk the righteous path...",
        "shot_scale": "Epic Grand Architecture Sunrise",
        "camera_vector": "Sweeping crane upward into dawn sun",
        "motion_prompt": "Slow sweeping crane rise past intricately carved temple kalash as golden morning sun blazes with floating incense smoke",
        "keyframe_prompt": "Epic panoramic sunrise over ancient sandstone temple spires of Ayodhya, golden sunbeams through purple mist, 35mm grain",
        "file": "04c_ayodhya_temple_spires_sunrise.mp4"
    },
    {
        "id": "03f",
        "parent_beat": "03",
        "duration": 3.35,
        "narration_script": "...ईश्वर की कृपा और मार्गदर्शन आवश्यक है।",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "ईश्वर की कृपा और मार्गदर्शन अनिवार्य है",
        "subtitle_english": "Divine grace and guidance are essential",
        "shot_scale": "Sanctum Altar Push",
        "camera_vector": "Slow steady dolly push into sanctum glow",
        "motion_prompt": "Majestic slow dolly push towards glowing inner altar with golden flame embers drifting softly",
        "keyframe_prompt": "Cinematic shot of Lord Hanuman inside temple sanctum bathed in warm firelight, stone carvings in shadow, 35mm grain",
        "file": "01_Camera_pushing_into_temple_sanctum_hanuman_ji_inside.mp4"
    },

    # Beat 04: Sacred Doha Line 2 Recitation (61.35s - 76.10s = 14.75s)
    {
        "id": "04a",
        "parent_beat": "04",
        "duration": 3.69,
        "narration_script": "बल (Devotional Recitation)",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "बल - वज्र के समान अटूट आत्मिक और शारीरिक शक्ति",
        "subtitle_english": "Bala - Indomitable spiritual and physical strength",
        "shot_scale": "Low-Angle Hero Relic",
        "camera_vector": "Low-angle tracking tilt up mace",
        "motion_prompt": "Dynamic low-angle upward tilt tracking along glowing golden gada shaft with pulsing flame veins and drifting embers",
        "keyframe_prompt": "Cinematic low-angle tracking shot of Lord Hanuman massive ornate golden Gada standing upright on black stone dais, 35mm grain",
        "file": "ep2_04a_golden_gada_vajra_strength.mp4"
    },
    {
        "id": "04b",
        "parent_beat": "04",
        "duration": 3.69,
        "narration_script": "बुधि (Devotional Recitation)",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "बुद्धि - सत्य और असत्य का भेद करने वाला विवेक",
        "subtitle_english": "Budhi - Sharp discernment and luminous clarity of mind",
        "shot_scale": "Macro Flame Kinetic",
        "camera_vector": "Slow tilt down onto flame",
        "motion_prompt": "Slow macro tracking tilt down toward glowing brass diya flame with embers rising in slow motion against deep stone shadows",
        "keyframe_prompt": "Extreme macro cinematic shot of heavy brass temple diya flame blazing steadily on stone altar, glowing embers, 35mm grain",
        "file": "05b_macro_blazing_diya_embers.mp4"
    },
    {
        "id": "04c",
        "parent_beat": "04",
        "duration": 3.69,
        "narration_script": "बिद्या देहु मोहि (Devotional Recitation)",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "विद्या - आत्मज्ञान और अज्ञानता का नाश करने वाला बोध",
        "subtitle_english": "Bidya - Sacred Vedic knowledge that dispels ignorance",
        "shot_scale": "Macro Ancient Manuscript Insert",
        "camera_vector": "Gliding macro dolly across Sanskrit text",
        "motion_prompt": "Smooth macro dolly glide across ancient palm leaf manuscripts with glowing golden letters and curling incense smoke",
        "keyframe_prompt": "Cinematic macro shot of ancient palm-leaf manuscripts inscribed with golden Sanskrit slokas, sandalwood paste, stone desk, 35mm grain",
        "file": "ep2_04c_sacred_palm_leaf_scriptures_vidya.mp4"
    },
    {
        "id": "04d",
        "parent_beat": "04",
        "duration": 3.68,
        "narration_script": "हरहु कलेस बिकार (Devotional Recitation)",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "हरहु कलेस बिकार - मन के समस्त दुःख और विकारों का नाश",
        "subtitle_english": "Harahu Kalesa Bikara - Burning away all suffering and impurities",
        "shot_scale": "Kinetic Sacred Fire",
        "camera_vector": "Push-in into blazing havan kund",
        "motion_prompt": "Dynamic push-in toward sacred yajna fire as blazing flame tongues lick upward consuming dark smoke in blinding warmth",
        "keyframe_prompt": "Cinematic shot of roaring sacred Vedic Yajna fire inside stone courtyard, ghee offering burst, glowing embers, 35mm grain",
        "file": "ep2_04d_yajna_fire_consuming_kalesa.mp4"
    },

    # Beat 05 & 06: Part 2 Narration (Line 2 Teaching & 4 Virtues, 76.10s - 154.70s = 78.60s)
    {
        "id": "05a",
        "parent_beat": "05",
        "duration": 3.90,
        "narration_script": "अब इस दोहे की दूसरी पंक्ति समझिए...",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "अब इस दोहे की दूसरी पंक्ति को समझिए...",
        "subtitle_english": "Now let us understand the second line of the Doha...",
        "shot_scale": "Sacred Emblem Orbit",
        "camera_vector": "Orbital tracking around floating sacred energies",
        "motion_prompt": "Rotational orbital tracking circling floating sacred golden symbols with ribbons of golden prana and dust particles",
        "keyframe_prompt": "Cinematic shot of floating luminous spiritual emblems above temple altar, glowing Vajra, brass flame, lotus scroll, 35mm grain",
        "file": "05_Glowing_sacred_symbols_orbit_a2fb7aeb.mp4"
    },
    {
        "id": "05b",
        "parent_beat": "05",
        "duration": 4.20,
        "narration_script": "...जहाँ तुलसीदास जी हनुमान जी से चार बहुत महत्वपूर्ण बातें माँगते हैं।",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "जहाँ तुलसीदास जी हनुमान जी से चार महत्वपूर्ण वरदान माँगते हैं",
        "subtitle_english": "Where Tulsidas asks Hanuman for four essential blessings",
        "shot_scale": "Heroic Countenance Grace",
        "camera_vector": "Gentle dolly push into Hanuman's serene presence",
        "motion_prompt": "Gentle dolly push towards Lord Hanuman tranquil countenance as curling incense smoke drifts past altar flame",
        "keyframe_prompt": "Close-up of Lord Hanuman looking with profound grace, golden mukut reflecting warm 3200K firelight, stone background, 35mm grain",
        "file": "04_God_Lord_Hanuman_looking_up_serenely_b0383910.mp4"
    },
    {
        "id": "05c",
        "parent_beat": "05",
        "duration": 5.60,
        "narration_script": "'बल' यानी शरीर और मन की शक्ति, ताकि हम कठिनाइयों का सामना कर सकें।",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "'बल' यानी शरीर और मन की अटूट शक्ति, कठिनाइयों से लड़ने हेतु",
        "subtitle_english": "'Bala' is steadfast strength of body and mind to face adversity",
        "shot_scale": "Heroic Medium Resilience",
        "camera_vector": "Slow orbital arc around resolute figure",
        "motion_prompt": "Slow orbital arc around steadfast devotee as mountain wind and storm swirl without shaking their resolve, dust motes drifting",
        "keyframe_prompt": "Cinematic medium shot of devotee in saffron cloth standing atop ancient stone cliff facing fierce wind, calm face, 35mm grain",
        "file": "ep2_05b_warrior_monk_standing_resolute.mp4"
    },
    {
        "id": "05d",
        "parent_beat": "05",
        "duration": 5.80,
        "narration_script": "'बुद्धि' यानी सही और गलत में अंतर समझने और सही निर्णय लेने की क्षमता।",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "'बुद्धि' यानी सही-गलत का भेद और सही निर्णय लेने की क्षमता",
        "subtitle_english": "'Budhi' is clarity to discern right from wrong and decide wisely",
        "shot_scale": "Extreme Macro Eye Discernment",
        "camera_vector": "Slow intense push-in on pupil reflection",
        "motion_prompt": "Slow intense push-in on steady reflection of sacred brass diya flame inside tranquil human pupil with warm flame embers",
        "keyframe_prompt": "Extreme macro cinematic shot of serene human eye, pupil reflecting unwavering diya flame, iris texture, temple soot, 35mm grain",
        "file": "ep2_05c_macro_eye_reflecting_steady_flame.mp4"
    },
    {
        "id": "05e",
        "parent_beat": "05",
        "duration": 4.35,
        "narration_script": "'विद्या' यानी सच्चा ज्ञान, जो हमें अज्ञानता से बाहर निकालता है।",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "'विद्या' यानी सच्चा ज्ञान, जो हमें अज्ञानता से बाहर निकालता है",
        "subtitle_english": "'Vidya' is true knowledge that liberates us from darkness",
        "shot_scale": "High-Angle Illumination",
        "camera_vector": "Crane down into sunlit scripture",
        "motion_prompt": "Camera tilts and cranes down into open sunlit Sanskrit scroll as golden morning sunbeam expands across stone desk with dust",
        "keyframe_prompt": "Cinematic high-angle shot inside stone temple alcove as dazzling shaft of sunlight strikes open scripture scroll, swirling dust, 35mm grain",
        "file": "ep2_05d_sunlight_illuminating_sacred_scroll.mp4"
    },
    {
        "id": "05f",
        "parent_beat": "05",
        "duration": 4.95,
        "narration_script": "'देहु मोहि' यानी हे प्रभु, मुझे ये तीनों गुण प्रदान कीजिए।",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "'देहु मोहि' यानी हे प्रभु, मुझे ये तीनों गुण प्रदान कीजिए",
        "subtitle_english": "'Dehu Mohi' means Lord, bestow these three virtues upon me",
        "shot_scale": "Medium Spiritual Blessing",
        "camera_vector": "Dolly forward into golden blessing light",
        "motion_prompt": "Camera tracking dolly forward as golden spiritual blessing light washes over devotee in prayer with floating embers",
        "keyframe_prompt": "Medium shot of golden blessing light showering meditating devotee inside stone temple hallway, illuminated dust particles, 35mm grain",
        "file": "05c_golden_blessing_light_devotee.mp4"
    },
    {
        "id": "06a",
        "parent_beat": "06",
        "duration": 5.85,
        "narration_script": "इसके बाद वे कहते हैं... 'हरहु कलेस बिकार'। 'हरहु' यानी दूर कर दीजिए।",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "'हरहु कलेस बिकार' - 'हरहु' यानी दूर कर दीजिए",
        "subtitle_english": "'Harahu Kalesa Bikara' - 'Harahu' means eradicate completely",
        "shot_scale": "Dramatic Breaking Sky Storm",
        "camera_vector": "Sweeping crane upward into breaking clouds",
        "motion_prompt": "Sweeping crane movement upward toward breaking black storm clouds as solar rays pierce through dissolving smoke into golden vapor",
        "keyframe_prompt": "Dramatic cinematic time-lapse of heavy black storm clouds above temple spires cracking open, massive golden sunbeam, 35mm grain",
        "file": "ep2_06a_dark_storm_clouds_churning_kalesa.mp4"
    },
    {
        "id": "06b",
        "parent_beat": "06",
        "duration": 4.20,
        "narration_script": "'कलेस' यानी जीवन के दुख, परेशानियाँ और मानसिक कष्ट।",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "'कलेस' यानी जीवन के समस्त दुख, परेशानियाँ और मानसिक कष्ट",
        "subtitle_english": "'Kalesa' means worldly sufferings, grief and mental anguish",
        "shot_scale": "Epic Pilgrim In Storm",
        "camera_vector": "Steadicam tracking alongside pilgrim facing blizzard",
        "motion_prompt": "Steadicam tracking dolly alongside pilgrim advancing steadily through howling wind and blizzard with warm glowing aura",
        "keyframe_prompt": "Epic medium shot of traveler walking steadily along high stone mountain ledge in snowstorm, hands folded, dust motes, 35mm grain",
        "file": "ep2_07b_pilgrim_walking_boldly_in_storm.mp4"
    },
    {
        "id": "06c1",
        "parent_beat": "06",
        "duration": 3.50,
        "narration_script": "और 'बिकार' यानी हमारे मन की बुराइयाँ...",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "और 'बिकार' यानी हमारे मन की आंतरिक बुराइयाँ...",
        "subtitle_english": "And 'Bikara' are our internal mental vices...",
        "shot_scale": "Dissolving Inner Vice Shadow",
        "camera_vector": "Slow tracking push into dissolving shadow",
        "motion_prompt": "Tracking push forward as dark shadowy silhouettes of inner vices dissolve into soft smoke and embers",
        "keyframe_prompt": "Cinematic visual of dark shadowy human ego figures dissolving into golden dust motes, stone background, 35mm grain",
        "file": "ep2_02d_dissolving_shadow_of_human_ego.mp4"
    },
    {
        "id": "06c2",
        "parent_beat": "06",
        "duration": 3.50,
        "narration_script": "...जैसे क्रोध, लोभ, मोह और अहंकार।",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "...जैसे क्रोध, लोभ, मोह और अहंकार",
        "subtitle_english": "...such as anger, greed, attachment and arrogance",
        "shot_scale": "Kinetic Sacred Fire Consuming Smoke",
        "camera_vector": "Fast macro zoom into embers consuming dark smoke",
        "motion_prompt": "Fast macro zoom-in as dark smoky tendrils touch roaring fire coals and vaporize into dazzling golden sparks",
        "keyframe_prompt": "Cinematic close-up of dark smoke tendrils being drawn toward Vedic havan flame coals, vaporizing into embers, stone altar, 35mm grain",
        "file": "ep2_06b_havan_flame_vaporizing_dark_smoke.mp4"
    },

    # Restored Grand Synthesis Prayer: Bala, Budhi, Vidya, Harahu Kalesa Bikara (121.95s - 141.15s)
    {
        "id": "06d",
        "parent_beat": "06",
        "duration": 2.89,
        "narration_script": "यानी तुलसीदास जी हनुमान जी से प्रार्थना कर रहे हैं:",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "यानी तुलसीदास जी हनुमान जी से प्रार्थना कर रहे हैं:",
        "subtitle_english": "Thus Tulsidas prays unto Lord Hanuman:",
        "shot_scale": "Sanctum Reverent Push",
        "camera_vector": "Dolly forward towards glowing inner sanctum",
        "motion_prompt": "Majestic slow dolly push towards glowing brass lamp altar with flame embers and incense smoke drifting",
        "keyframe_prompt": "Cinematic shot of Lord Hanuman inside ancient sandstone temple sanctum, ornate brass diyas, floating incense smoke, 35mm grain",
        "file": "01_Camera_pushing_into_temple_sanctum_hanuman_ji_inside.mp4"
    },
    {
        "id": "06e",
        "parent_beat": "06",
        "duration": 3.50,
        "narration_script": "हे प्रभु! मुझे इतनी शक्ति दीजिए कि मैं कठिनाइयों से लड़ सकूँ,",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "हे प्रभु! मुझे इतनी शक्ति (बल) दीजिए कि कठिनाइयों से लड़ सकूँ",
        "subtitle_english": "O Lord! Grant me strength (Bala) to face all difficulties",
        "shot_scale": "Golden Gada Thunder Strength",
        "camera_vector": "Low-angle upward tracking along glowing gada",
        "motion_prompt": "Dynamic low-angle upward tilt tracking along glowing golden gada shaft with pulsing flame veins and drifting embers",
        "keyframe_prompt": "Cinematic low-angle tracking shot of Lord Hanuman massive ornate golden Gada standing upright on black stone dais, 35mm grain",
        "file": "ep2_04a_golden_gada_vajra_strength.mp4"
    },
    {
        "id": "06f",
        "parent_beat": "06",
        "duration": 3.40,
        "narration_script": "इतनी बुद्धि दीजिए कि मैं सही रास्ता चुन सकूँ,",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "इतनी बुद्धि (विवेक) दीजिए कि सही रास्ता चुन सकूँ",
        "subtitle_english": "Grant me wisdom (Budhi) to choose the righteous path",
        "shot_scale": "Macro Flame Kinetic Wisdom",
        "camera_vector": "Slow tilt down onto steady flame",
        "motion_prompt": "Slow macro tracking tilt down toward glowing brass diya flame with embers rising in slow motion against deep stone shadows",
        "keyframe_prompt": "Extreme macro cinematic shot of heavy brass temple diya flame blazing steadily on stone altar, glowing embers, 35mm grain",
        "file": "05b_macro_blazing_diya_embers.mp4"
    },
    {
        "id": "06g",
        "parent_beat": "06",
        "duration": 3.60,
        "narration_script": "इतना ज्ञान दीजिए कि मैं अज्ञानता से मुक्त हो सकूँ,",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "इतना ज्ञान (विद्या) दीजिए कि अज्ञानता से मुक्त हो सकूँ",
        "subtitle_english": "Grant me knowledge (Vidya) to be free from ignorance",
        "shot_scale": "Macro Ancient Manuscript Illumination",
        "camera_vector": "Gliding macro dolly across glowing Sanskrit slokas",
        "motion_prompt": "Smooth macro dolly glide across ancient palm leaf manuscripts with glowing golden letters and curling incense smoke",
        "keyframe_prompt": "Cinematic macro shot of ancient palm-leaf manuscripts inscribed with golden Sanskrit slokas, sandalwood paste, stone desk, 35mm grain",
        "file": "ep2_04c_sacred_palm_leaf_scriptures_vidya.mp4"
    },
    {
        "id": "06h",
        "parent_beat": "06",
        "duration": 5.81,
        "narration_script": "और मेरे मन से सारी बुराइयों और कष्टों को दूर कर दीजिए।",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "और मेरे मन से सारे कष्ट व विकार दूर कर दीजिए (हरहु कलेस बिकार)",
        "subtitle_english": "And cleanse my soul of all vices and suffering",
        "shot_scale": "Single Crystal Water Droplet Ripple",
        "camera_vector": "Slow motion tracking into tranquil expanding ripples",
        "motion_prompt": "Dynamic slow-motion tracking tilt down into temple stone water basin as single water droplet falls creating harmonic ripples reflecting firelight",
        "keyframe_prompt": "Ultra-slow-motion macro shot of crystal-clear single water droplet falling into perfectly still granite basin, expanding ripples, 35mm grain",
        "file": "ep2_06c_crystal_water_droplet_calm_basin.mp4"
    },

    # Beat 07 & 08: Core Essence & Spiritual Pause (141.15s - 154.70s)
    {
        "id": "07a",
        "parent_beat": "07",
        "duration": 5.20,
        "narration_script": "इस पूरे दोहे का सार यही है कि भगवान से केवल सुख नहीं माँगना चाहिए...",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "दोहे का सार: भगवान से केवल सांसारिक सुख नहीं माँगना चाहिए...",
        "subtitle_english": "Essence: Do not pray merely for worldly comforts...",
        "shot_scale": "Metaphorical Shift Dissolving Gold",
        "camera_vector": "Slow pan away from fading gold towards altar",
        "motion_prompt": "Slow camera pan away from blurring gold coins toward glowing spiritual lamp flame on altar in background with dust particles",
        "keyframe_prompt": "Cinematic shot of ornate gold coins and royal jewelry lying on cold stone floor slowly losing luster and dissolving into gray dust, 35mm grain",
        "file": "ep2_07a_material_gold_fading_in_shadow.mp4"
    },
    {
        "id": "07b",
        "parent_beat": "07",
        "duration": 3.75,
        "narration_script": "...बल्कि वह शक्ति, बुद्धि और ज्ञान भी माँगना चाहिए...",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "...बल्कि वह आत्म-शक्ति, बुद्धि और ज्ञान माँगना चाहिए...",
        "subtitle_english": "...instead pray for inner strength, intellect, and wisdom...",
        "shot_scale": "Heroic Devotee Fortitude",
        "camera_vector": "Orbital tracking arc around resolute seeker",
        "motion_prompt": "Slow orbital arc around steadfast devotee on cliff as wind swirls without shaking their resolve with golden dust motes",
        "keyframe_prompt": "Cinematic medium shot of devotee in saffron cloth standing atop ancient stone cliff facing wind, calm eyes, 35mm grain",
        "file": "ep2_05b_warrior_monk_standing_resolute.mp4"
    },
    {
        "id": "07c",
        "parent_beat": "07",
        "duration": 3.30,
        "narration_script": "...जिससे हम जीवन की हर परिस्थिति का सामना कर सकें।",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "...जिससे हम जीवन की हर विषम परिस्थिति का सामना कर सकें",
        "subtitle_english": "...so that we can face every circumstance in life with poise",
        "shot_scale": "Monumental Cosmic Guardianship",
        "camera_vector": "Sweeping crane pull-back revealing golden shield",
        "motion_prompt": "Sweeping epic crane pull-back revealing vast scale of Lord Hanuman protective golden shield over temple valley with amber clouds",
        "keyframe_prompt": "Majestic wide shot of Lord Hanuman standing tall atop mountain pass at sunset, dome of radiant energy enveloping valley, 35mm grain",
        "file": "ep2_07c_hanuman_golden_protective_aura.mp4"
    },
    {
        "id": "08a",
        "parent_beat": "08",
        "duration": 1.30,
        "narration_script": "[Spiritual Reverence Pause - Flute Swell]",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "संकटमोचन श्री हनुमान का परम शांत और अभय स्वरूप",
        "subtitle_english": "Hanuman's serene and fear-dispelling divine presence",
        "shot_scale": "Extreme Close-Up Devotional Stillness",
        "camera_vector": "Slow reverent push-in on divine countenance",
        "motion_prompt": "Slow reverent dolly push-in toward Lord Hanuman compassionate eyes with warm 3200K diya flame embers drifting gently",
        "keyframe_prompt": "Cinematic close-up portrait of Lord Hanuman looking with infinite tenderness and grace, ornate golden mukut, 35mm grain",
        "file": "ep2_08a_hanuman_close_face_serene_grace.mp4"
    },

    # Beat 09: CTA & Outro (154.70s - 163.59s)
    {
        "id": "09a",
        "parent_beat": "09",
        "duration": 3.15,
        "narration_script": "अगर यह अर्थ आपके दिल तक पहुँचा, तो इसे अपनों के साथ शेयर करें,",
        "lyric_devanagari": "अगला भाग: चौपाई १ - जय हनुमान ज्ञान गुन सागर...",
        "subtitle_hindi": "अगर यह अर्थ आपके दिल तक पहुँचा, तो इसे अपनों के साथ शेयर करें,",
        "subtitle_english": "If this meaning touched your heart, share with loved ones,",
        "shot_scale": "Kinetic Temple Bell Tolling",
        "camera_vector": "Dutch angle tracking swing with ringing bell",
        "motion_prompt": "Dynamic camera tracking swing with tolling bronze temple bell as sound waves ripple curling incense smoke",
        "keyframe_prompt": "Cinematic Dutch-angle close-up of massive ancient carved bronze temple bell tolling, sunset glow on aged patina, 35mm grain",
        "file": "06a_temple_bell_tolling_dutch_angle.mp4"
    },
    {
        "id": "09b",
        "parent_beat": "09",
        "duration": 3.15,
        "narration_script": "...और चैनल को सब्सक्राइब करें।",
        "lyric_devanagari": "अगला भाग: चौपाई १ - जय हनुमान ज्ञान गुन सागर...",
        "subtitle_hindi": "...और चैनल को सब्सक्राइब करें।",
        "subtitle_english": "...and subscribe for upcoming Chaupais.",
        "shot_scale": "Twilight Courtyard Sea of Lamps",
        "camera_vector": "Slow sweeping crane rise over flickering lamps",
        "motion_prompt": "Slow sweeping crane rise and tracking upward over sea of flickering temple clay diyas towards evening stars with drifting embers",
        "keyframe_prompt": "Wide cinematic shot of ancient temple courtyard at twilight, hundreds of small clay diyas flickering on stone steps, 35mm grain",
        "file": "06_Temple_diya_flame_flickering_46fa37c6.mp4"
    },
    {
        "id": "09c",
        "parent_beat": "09",
        "duration": 2.59,
        "narration_script": "जय श्री राम!",
        "lyric_devanagari": "अगला भाग: चौपाई १ - जय हनुमान ज्ञान गुन सागर...",
        "subtitle_hindi": "जय श्री राम! जय वीर हनुमान!",
        "subtitle_english": "Jai Shree Ram! Victory to Lord Hanuman!",
        "shot_scale": "Epic Skyward Temple Dhwaja",
        "camera_vector": "Upward tilt past flag toward emerging stars",
        "motion_prompt": "Majestic camera tilt up past waving saffron flag toward emerging evening constellations with embers sparkling like celestial dust",
        "keyframe_prompt": "Dramatic low-angle shot looking up past massive triangular saffron flag fluttering on grand temple shikhara, evening stars, 35mm grain",
        "file": "ep2_09c_saffron_flag_twilight_stars.mp4"
    }
]

def main():
    with open(SB_PATH, "r", encoding="utf-8") as f:
        sb = json.load(f)

    sb["shots"] = ALL_SHOTS
    total_dur = round(sum(s["duration"] for s in ALL_SHOTS), 2)
    sb["episode"]["total_duration_sec"] = total_dur

    with open(SB_PATH, "w", encoding="utf-8") as f:
        json.dump(sb, f, indent=2, ensure_ascii=False)

    print(f"[✓] Storyboard updated with {len(ALL_SHOTS)} precision shots! Total duration: {total_dur:.2f}s")

    # Generate ASS & SRT subtitles
    sys.path.insert(0, str(BASE_DIR))
    from scripts.assemble_episode import generate_subtitles
    for aspect in ["16:9", "9:16"]:
        generate_subtitles(sb, aspect_ratio=aspect, sb_name=SB_PATH.name)
    print("[✓] Regenerated 16:9 and 9:16 ASS and SRT subtitles successfully!")

if __name__ == "__main__":
    main()

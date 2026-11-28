#!/usr/bin/env python3
"""
scripts/sync_episode_02_precision.py
Updates episode_02_doha_2_hariharan.json with millisecond-exact speech recognition
timestamps matching the fresh ElevenLabs Doha audio (144.78s), completely removes
the lotus/sacred symbols clip (05_Glowing_sacred_symbols_orbit_a2fb7aeb.mp4),
restores thematic Lord Hanuman & Ayodhya temple visuals,
and regenerates 16:9 and 9:16 ASS and SRT subtitles.
"""

import json
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
SB_PATH = BASE_DIR / "episode_02_doha_2_hariharan.json"

ALL_SHOTS = [
    # Beat 01: Fresh ElevenLabs Doha Line 1 Recitation (0.00s - 3.85s)
    {
        "id": "01a",
        "parent_beat": "01",
        "duration": 1.30,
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
        "duration": 1.25,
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
        "duration": 1.30,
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

    # Beat 02 & 03: Part 1 Narration (Line 1 Teaching, 3.85s - 53.05s = 49.20s)
    {
        "id": "02a",
        "parent_beat": "02",
        "duration": 4.20,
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
        "duration": 4.00,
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
        "duration": 4.00,
        "narration_script": "...यानी तुलसीदास जी कह रहे हैं कि मैं स्वयं को सीमित बुद्धि और समझ वाला मानता हूँ।",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "तुलसीदास जी कहते हैं: मैं सीमित बुद्धि और समझ वाला हूँ",
        "subtitle_english": "Tulsidas says: I consider myself limited in understanding",
        "shot_scale": "Atmospheric Wide Metaphor",
        "camera_vector": "Slow backward dolly revealing vast dark hall",
        "motion_prompt": "Slow backward camera dolly pulling away from lone flickering diya flame in vast cosmic temple hall with glowing dust motes",
        "keyframe_prompt": "Cinematic wide shot of tiny clay diya flame burning inside colossal shadowy temple stone hall, infinite darkness, 35mm grain",
        "file": "ep2_02c_single_diya_infinite_darkness.mp4"
    },
    {
        "id": "02d",
        "parent_beat": "02",
        "duration": 3.60,
        "narration_script": "मुझे सब कुछ नहीं आता, मेरा ज्ञान अधूरा है।",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "मुझे सब कुछ नहीं आता, मेरा ज्ञान अधूरा है",
        "subtitle_english": "I do not know all, my worldly knowledge is incomplete",
        "shot_scale": "Wide Atmospheric Mist Walk",
        "camera_vector": "Tracking dolly behind pilgrim in mist",
        "motion_prompt": "Slow tracking dolly following lone pilgrim walking on wet stone mountain steps through dense mist as faint golden temple glow reveals path",
        "keyframe_prompt": "Wide cinematic shot of humble pilgrim walking through dense morning mist on ancient stone mountain path, golden light beacon ahead, 35mm grain",
        "file": "ep2_03b_seeker_walking_through_mist.mp4"
    },
    {
        "id": "02e",
        "parent_beat": "02",
        "duration": 3.70,
        "narration_script": "यहाँ तुलसीदास जी हमें एक बहुत बड़ी सीख देते हैं।",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "यहाँ तुलसीदास जी हमें एक बहुत बड़ी सीख देते हैं",
        "subtitle_english": "Here, Tulsidas ji imparts a profound spiritual lesson",
        "shot_scale": "Macro Ray Illumination",
        "camera_vector": "Slow camera crane down into open palms",
        "motion_prompt": "Slow camera crane down into devotee open cupped palms receiving warm volumetric light beams from above with dust motes",
        "keyframe_prompt": "Cinematic shot of devotee cupped hands receiving radiant golden divine sunlight from temple high window, floating dust motes, 35mm grain",
        "file": "05c_golden_blessing_light_devotee.mp4"
    },
    {
        "id": "02f",
        "parent_beat": "02",
        "duration": 4.00,
        "narration_script": "जब हम भगवान के सामने प्रार्थना करते हैं, तो हमें अपने ज्ञान और अहंकार का घमंड छोड़कर...",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "भगवान के सामने ज्ञान और अहंकार का घमंड त्यागें...",
        "subtitle_english": "When we pray, we must shed all pride of intellect and ego...",
        "shot_scale": "Dissolving Metaphorical Silhouette",
        "camera_vector": "Push-in toward evaporating shadow",
        "motion_prompt": "Slow tracking push-in as dark human ego silhouette gently disintegrates into floating golden embers and fragrant incense smoke",
        "keyframe_prompt": "Ethereal cinematic shot of dark shadowy human ego silhouette dissolving cleanly into golden glowing embers, revealing peaceful seeker, 35mm grain",
        "file": "ep2_02d_dissolving_shadow_of_human_ego.mp4"
    },
    {
        "id": "02g",
        "parent_beat": "02",
        "duration": 4.00,
        "narration_script": "...विनम्र भाव से जाना चाहिए।",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "विनम्र भाव से भगवान की शरण में जाना चाहिए",
        "subtitle_english": "...and approach the Divine with pure humility",
        "shot_scale": "Medium Devotional Bow",
        "camera_vector": "Gentle tilt down following forehead to floor",
        "motion_prompt": "Gentle camera tilt down following the humble bow, holding steady as forehead rests against sacred temple floor with curling incense smoke",
        "keyframe_prompt": "Cinematic shot of humble devotee in saffron cloth bowing deeply until forehead touches ancient black basalt stone floor, warm lamp embers, 35mm grain",
        "file": "ep2_02a_devotee_bowing_floor_surrender.mp4"
    },
    {
        "id": "03a",
        "parent_beat": "03",
        "duration": 4.00,
        "narration_script": "'सुमिरौं पवन-कुमार' यानी हे पवनपुत्र हनुमान जी...",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "'सुमिरौं पवन-कुमार' - हे पवनपुत्र हनुमान जी...",
        "subtitle_english": "Sumirau Pavana-Kumara - O Hanuman, Son of the Wind...",
        "shot_scale": "Celestial Wind Metaphor",
        "camera_vector": "Forward tracking following swirling golden wind",
        "motion_prompt": "Camera tracking forward following swirling ribbon of golden celestial wind through ancient carved stone pillars with glowing dust motes",
        "keyframe_prompt": "Cinematic low-angle shot of golden wind currents sweeping through ancient stone temple courtyard, floating saffron leaves and embers, 35mm grain",
        "file": "ep2_03a_pavan_putra_wind_over_pilgrim.mp4"
    },
    {
        "id": "03b",
        "parent_beat": "03",
        "duration": 4.00,
        "narration_script": "...मैं आपका स्मरण करता हूँ, आपकी शरण में आता हूँ।",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "...मैं आपका स्मरण करता हूँ, आपकी शरण में आता हूँ",
        "subtitle_english": "...I remember you and take unconditional refuge in you",
        "shot_scale": "Compassionate Close-Up",
        "camera_vector": "Slow tilt down from mukut to compassionate eyes",
        "motion_prompt": "Slow reverent tilt down from ornate golden mukut to Hanuman compassionate eyes reflecting warm temple diya flames",
        "keyframe_prompt": "Cinematic close-up portrait of Lord Hanuman looking with profound unconditional grace and love, ornate golden mukut, 35mm grain",
        "file": "04_God_Lord_Hanuman_looking_up_serenely_b0383910.mp4"
    },
    {
        "id": "03c",
        "parent_beat": "03",
        "duration": 3.80,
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
        "duration": 3.10,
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
        "duration": 3.40,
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
        "duration": 3.40,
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

    # Beat 04: Fresh ElevenLabs Doha Line 2 Recitation (53.05s - 57.77s = 4.72s)
    {
        "id": "04a",
        "parent_beat": "04",
        "duration": 1.10,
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
        "duration": 1.05,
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
        "duration": 1.20,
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
        "duration": 1.37,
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

    # Beat 05 & 06: Part 2 Narration (Line 2 Teaching & 4 Virtues, 57.77s - 135.92s = 78.15s)
    # Shot 05a REPLACED: Removed lotus/conch clip (05_Glowing_sacred_symbols_orbit_a2fb7aeb.mp4), replaced with Lord Hanuman Golden Aura!
    {
        "id": "05a",
        "parent_beat": "05",
        "duration": 3.80,
        "narration_script": "अब इस दोहे की दूसरी पंक्ति समझिए...",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "अब इस दोहे की दूसरी पंक्ति को समझिए...",
        "subtitle_english": "Now let us understand the second line of the Doha...",
        "shot_scale": "Divine Golden Protection & Wisdom",
        "camera_vector": "Reverent slow push-in toward Lord Hanuman golden aura",
        "motion_prompt": "Slow reverent dolly push toward Lord Hanuman radiating warm golden protective aura and boundless compassion in ancient sanctum",
        "keyframe_prompt": "Cinematic medium portrait of Lord Hanuman in golden protective aura, chiseled features, serene divine eyes, 35mm grain",
        "file": "ep2_07c_hanuman_golden_protective_aura.mp4"
    },
    {
        "id": "05b",
        "parent_beat": "05",
        "duration": 4.20,
        "narration_script": "...जहाँ तुलसीदास जी हनुमान जी से चार बहुत महत्वपूर्ण बातें माँगते हैं।",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "जहाँ तुलसीदास जी हनुमान जी से चार महत्वपूर्ण बातें माँगते हैं",
        "subtitle_english": "Where Tulsidas asks Hanuman for four essential virtues",
        "shot_scale": "Compassionate Reverence",
        "camera_vector": "Slow tilt down onto divine countenance",
        "motion_prompt": "Slow cinematic tilt down onto Lord Hanuman loving face as warm firelight glistens on golden mukut with floating incense smoke",
        "keyframe_prompt": "Cinematic shot of Lord Hanuman looking with infinite kindness, golden mukut, warm temple diya reflections, 35mm grain",
        "file": "04_God_Lord_Hanuman_looking_up_serenely_b0383910.mp4"
    },
    {
        "id": "05c",
        "parent_beat": "05",
        "duration": 5.60,
        "narration_script": "'बल' यानी शरीर और मन की शक्ति, ताकि हम कठिनाइयों का सामना कर सकें।",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "'बल' यानी शरीर और मन की अटूट शक्ति, कठिनाइयों से लड़ने हेतु",
        "subtitle_english": "Bala - Spiritual and physical strength to face all hardships",
        "shot_scale": "Medium Warrior Monk Heroic",
        "camera_vector": "Low-angle tracking tilt upward into storm",
        "motion_prompt": "Dynamic low-angle upward tilt tracking warrior monk standing unshaken on mountain peak facing fierce howling winds with amber embers",
        "keyframe_prompt": "Cinematic medium shot of spiritual seeker standing immovable against mountain wind on ancient stone pass, saffron dhoti, 35mm grain",
        "file": "ep2_05b_warrior_monk_standing_resolute.mp4"
    },
    {
        "id": "05d",
        "parent_beat": "05",
        "duration": 5.80,
        "narration_script": "'बुद्धि' यानी सही और गलत में अंतर समझने और सही निर्णय लेने की क्षमता।",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "'बुद्धि' यानी सही-गलत का भेद और सही निर्णय लेने की क्षमता",
        "subtitle_english": "Budhi - Luminous wisdom to discern right from wrong",
        "shot_scale": "Extreme Macro Eye Discernment",
        "camera_vector": "Extreme macro push into iris reflection",
        "motion_prompt": "Extreme macro zoom push into serene human eye as iris reflects a steady golden diya flame with dust particles",
        "keyframe_prompt": "Macro shot of calm, focused spiritual eye reflecting a single golden temple flame in pupil, micro-details of iris, 35mm grain",
        "file": "ep2_05c_macro_eye_reflecting_steady_flame.mp4"
    },
    {
        "id": "05e",
        "parent_beat": "05",
        "duration": 4.35,
        "narration_script": "'विद्या' यानी सच्चा ज्ञान, जो हमें अज्ञानता से बाहर निकालता है।",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "'विद्या' यानी सच्चा ज्ञान, जो हमें अज्ञानता से बाहर निकालता है",
        "subtitle_english": "Vidya - True knowledge that liberates us from ignorance",
        "shot_scale": "Macro Illuminated Text",
        "camera_vector": "Macro tracking pan across sunlit slokas",
        "motion_prompt": "Macro tracking pan as warm golden sunlight beam sweeps across ancient Sanskrit palm-leaf manuscript with rising incense smoke",
        "keyframe_prompt": "Cinematic macro shot of ancient palm leaf scripture bathed in warm golden dawn light, Sanskrit text glowing, 35mm grain",
        "file": "ep2_05d_sunlight_illuminating_sacred_scroll.mp4"
    },
    {
        "id": "05f",
        "parent_beat": "05",
        "duration": 4.95,
        "narration_script": "'देहु मोहि' यानी हे प्रभु, मुझे ये तीनों गुण प्रदान कीजिए।",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "'देहु मोहि' यानी हे प्रभु, मुझे ये तीनों गुण प्रदान कीजिए",
        "subtitle_english": "Dehu Mohi - O Lord, bestow these three supreme qualities upon me",
        "shot_scale": "Macro Devotional Cupped Hands",
        "camera_vector": "Crane tilt down into illuminated palms",
        "motion_prompt": "Slow crane tilt down onto open praying palms filled with golden light and drifting flower petals with dust particles",
        "keyframe_prompt": "Cinematic shot of devotee open cupped palms receiving radiant golden sunlight from above, floating jasmine petals, 35mm grain",
        "file": "05c_golden_blessing_light_devotee.mp4"
    },
    {
        "id": "06a",
        "parent_beat": "06",
        "duration": 5.85,
        "narration_script": "इसके बाद वे कहते हैं... 'हरहु कलेस बिकार'। 'हरहु' यानी दूर कर दीजिए।",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "'हरहु कलेस बिकार' - 'हरहु' यानी दूर कर दीजिए",
        "subtitle_english": "Harahu Kalesa Bikara - 'Harahu' means dispel and remove",
        "shot_scale": "Atmospheric Storm Skies Breaking",
        "camera_vector": "Time-lapse upward tilt as clouds dissipate",
        "motion_prompt": "Dynamic upward tilt as dark churning storm clouds break apart revealing brilliant golden sunbeams piercing through with dust motes",
        "keyframe_prompt": "Cinematic skyward shot of ominous dark gray storm clouds over ancient temple shikhara suddenly pierced by blinding golden god rays, 35mm grain",
        "file": "ep2_06a_dark_storm_clouds_churning_kalesa.mp4"
    },
    {
        "id": "06b",
        "parent_beat": "06",
        "duration": 4.20,
        "narration_script": "'कलेस' यानी जीवन के दुख, परेशानियाँ और मानसिक कष्ट।",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "'कलेस' यानी जीवन के समस्त दुख, परेशानियाँ और मानसिक संताप",
        "subtitle_english": "Kalesa - The sufferings, afflictions, and mental torments of life",
        "shot_scale": "Steadfast Pilgrim in Storm",
        "camera_vector": "Tracking profile beside determined pilgrim",
        "motion_prompt": "Steadicam tracking beside pilgrim marching forward through heavy mountain mist and wind with calm resolute expression",
        "keyframe_prompt": "Cinematic side-profile shot of humble pilgrim walking purposefully through misty mountain pass, wind billowing saffron robes, 35mm grain",
        "file": "ep2_07b_pilgrim_walking_boldly_in_storm.mp4"
    },
    {
        "id": "06c1",
        "parent_beat": "06",
        "duration": 3.50,
        "narration_script": "और 'बिकार' यानी हमारे मन की बुराइयाँ...",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "और 'बिकार' यानी हमारे मन की आंतरिक बुराइयाँ...",
        "subtitle_english": "And Bikara - The inner corruptions and toxic tendencies of mind...",
        "shot_scale": "Dissolving Metaphorical Silhouette",
        "camera_vector": "Slow push-in toward dissipating darkness",
        "motion_prompt": "Slow camera push-in as dark shadowy human ego silhouette gently disintegrates into floating golden embers with curling smoke",
        "keyframe_prompt": "Ethereal cinematic shot of dark shadowy human ego silhouette dissolving cleanly into golden glowing embers, 35mm grain",
        "file": "ep2_02d_dissolving_shadow_of_human_ego.mp4"
    },
    {
        "id": "06c2",
        "parent_beat": "06",
        "duration": 3.50,
        "narration_script": "...जैसे क्रोध, लोभ, मोह और अहंकार।",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "...जैसे क्रोध, लोभ, मोह और अहंकार",
        "subtitle_english": "...such as anger, greed, blind attachment, and arrogance",
        "shot_scale": "Purifying Fire Vaporization",
        "camera_vector": "Fast push-in into leaping flames",
        "motion_prompt": "Fast dynamic camera push-in into blazing havan kund as golden flames instantly vaporize dark shadowy smoke with sparkling embers",
        "keyframe_prompt": "Cinematic shot of roaring sacred Vedic Yajna fire inside stone courtyard, ghee offering burst, glowing embers, 35mm grain",
        "file": "ep2_06b_havan_flame_vaporizing_dark_smoke.mp4"
    },
    {
        "id": "06d",
        "parent_beat": "06",
        "duration": 2.89,
        "narration_script": "यानी तुलसीदास जी हनुमान जी से प्रार्थना कर रहे हैं:",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "यानी तुलसीदास जी हनुमान जी से प्रार्थना कर रहे हैं:",
        "subtitle_english": "Thus Tulsidas prays to Lord Hanuman:",
        "shot_scale": "Establishing Altar Push-in",
        "camera_vector": "Majestic slow dolly push into sanctum",
        "motion_prompt": "Majestic slow dolly push forward towards the glowing brass lamp altar with flame embers and incense smoke drifting",
        "keyframe_prompt": "Cinematic establishing shot of Lord Hanuman inside ancient sandstone temple sanctum, ornate brass diyas, floating incense smoke, 35mm grain",
        "file": "01_Camera_pushing_into_temple_sanctum_hanuman_ji_inside.mp4"
    },
    {
        "id": "06e",
        "parent_beat": "06",
        "duration": 3.50,
        "narration_script": "हे प्रभु! मुझे इतनी शक्ति दीजिए कि मैं कठिनाइयों से लड़ सकूँ,",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "हे प्रभु! मुझे इतनी शक्ति (बल) दीजिए कि मैं कठिनाइयों से लड़ सकूँ,",
        "subtitle_english": "O Lord! Grant me strength to confront all adversities,",
        "shot_scale": "Golden Gada Divine Strength",
        "camera_vector": "Low-angle upward tilt along glowing gada",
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
        "subtitle_hindi": "इतनी बुद्धि (विवेक) दीजिए कि सही रास्ता चुन सकूँ,",
        "subtitle_english": "Grant me wisdom to always choose the righteous path,",
        "shot_scale": "Macro Flame of Budhi",
        "camera_vector": "Slow tilt down onto steady flame",
        "motion_prompt": "Slow macro tracking tilt down toward glowing brass diya flame with embers rising in slow motion against deep stone shadows",
        "keyframe_prompt": "Extreme macro cinematic shot of heavy brass temple diya flame blazing steadily on stone altar, glowing embers, 35mm grain",
        "file": "05b_macro_blazing_diya_embers.mp4"
    },
    {
        "id": "06g",
        "parent_beat": "06",
        "duration": 3.60,
        "narration_script": "इतना ज्ञान दीजिए कि मैं अज्ञानता से मुक्त हो सकूँ...",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "इतना ज्ञान (विद्या) दीजिए कि अज्ञानता से मुक्त हो सकूँ...",
        "subtitle_english": "Bestow such knowledge that I may be freed from ignorance...",
        "shot_scale": "Macro Manuscript of Vidya",
        "camera_vector": "Gliding macro dolly across Sanskrit slokas",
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

    # Beat 07 & 08: Core Essence & Spiritual Pause (122.92s - 135.92s = 13.00s)
    {
        "id": "07a",
        "parent_beat": "07",
        "duration": 5.10,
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
        "duration": 3.05,
        "narration_script": "...जिससे हम जीवन की हर परिस्थिति का सामना कर सकें।",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "...जिससे हम जीवन की हर विषम परिस्थिति का सामना कर सकें",
        "subtitle_english": "...so that we can face every circumstance in life with poise",
        "shot_scale": "Ayodhya Sunrise Spire Horizon",
        "camera_vector": "Sweeping crane upward into dawn sun piercing darkness",
        "motion_prompt": "Slow sweeping crane rise past carved temple spires as golden morning sun blazes with floating incense smoke",
        "keyframe_prompt": "Epic panoramic sunrise over ancient sandstone temple spires of Ayodhya, golden sunbeams through purple mist, 35mm grain",
        "file": "04c_ayodhya_temple_spires_sunrise.mp4"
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

    # Beat 09: CTA & Outro (135.92s - 144.78s = 8.86s)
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
        "duration": 2.56,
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

def format_srt_timestamp(seconds: float) -> str:
    millis = int(round((seconds - int(seconds)) * 1000))
    s = int(seconds)
    m, s = divmod(s, 60)
    h, m = divmod(m, 60)
    return f"{h:02d}:{m:02d}:{s:02d},{millis:03d}"

def format_ass_timestamp(seconds: float) -> str:
    cs = int(round((seconds - int(seconds)) * 100))
    s = int(seconds)
    m, s = divmod(s, 60)
    h, m = divmod(m, 60)
    return f"{h:d}:{m:02d}:{s:02d}.{cs:02d}"

def generate_subtitles_for_aspect(aspect_ratio: str = "16:9"):
    OUTPUT_DIR = BASE_DIR / "output"
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    is_16x9 = (aspect_ratio == "16:9")
    aspect_tag = "16x9" if is_16x9 else "9x16"
    sb_stem = "episode_02_doha_2_hariharan"

    srt_file = OUTPUT_DIR / f"{sb_stem}_{aspect_tag}.srt"
    ass_file = OUTPUT_DIR / f"{sb_stem}_{aspect_tag}.ass"

    # 1. SRT
    srt_lines = []
    current_sec = 0.0
    for idx, s in enumerate(ALL_SHOTS, 1):
        dur = float(s.get("duration", 2.5))
        start_str = format_srt_timestamp(current_sec)
        end_str = format_srt_timestamp(current_sec + dur)
        current_sec += dur

        h_sub = s.get("subtitle_hindi", "").replace("—", "-").replace("–", "-")
        e_sub = s.get("subtitle_english", "").replace("—", "-").replace("–", "-")
        srt_lines.append(f"{idx}")
        srt_lines.append(f"{start_str} --> {end_str}")
        srt_lines.append(f"{h_sub}\n{e_sub}\n")

    srt_file.write_text("\n".join(srt_lines), encoding="utf-8")
    print(f"[✓] Generated SRT subtitle file [{aspect_ratio}]: {srt_file}")

    # 2. ASS
    if is_16x9:
        ass_header = r"""[Script Info]
Title: Hanuman Chalisa Subtitles (16:9 Landscape)
ScriptType: v4.00+
WrapStyle: 0
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.601
PlayResX: 1920
PlayResY: 1080

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,28,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,2,1,2,30,30,30,1
Style: DohaTop,Arial,36,&H0000D7FF,&H000000FF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,3,2,8,40,40,35,1
Style: HindiBottom,Arial,32,&H0000FFFF,&H000000FF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,2.5,1.5,2,40,40,45,1
Style: EnglishTrans,Arial,22,&H00E0E0E0,&H000000FF,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,2,1,2,40,40,15,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    else:
        ass_header = r"""[Script Info]
Title: Hanuman Chalisa Subtitles (9:16 Vertical Safe Zones)
ScriptType: v4.00+
WrapStyle: 0
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.601
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,32,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,2,1,2,40,40,40,1
Style: DohaTop,Arial,38,&H0000D7FF,&H000000FF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,3.5,2,8,60,60,330,1
Style: HindiBottom,Arial,36,&H0000FFFF,&H000000FF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,3,2,2,60,60,400,1
Style: EnglishTrans,Arial,24,&H00E0E0E0,&H000000FF,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,2,1,2,60,60,350,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

    events = []
    current_sec = 0.0
    for s in ALL_SHOTS:
        dur = float(s.get("duration", 2.5))
        st_str = format_ass_timestamp(current_sec)
        et_str = format_ass_timestamp(current_sec + dur)
        current_sec += dur

        doha_line = s.get("lyric_devanagari", "").replace("—", "-").replace("–", "-")
        h_sub = s.get("subtitle_hindi", "").replace("—", "-").replace("–", "-")
        e_sub = s.get("subtitle_english", "").replace("—", "-").replace("–", "-")

        if doha_line:
            events.append(f"Dialogue: 0,{st_str},{et_str},DohaTop,,0,0,0,,{doha_line}")
        if h_sub:
            events.append(f"Dialogue: 1,{st_str},{et_str},HindiBottom,,0,0,0,,{h_sub}")
        if e_sub:
            events.append(f"Dialogue: 0,{st_str},{et_str},EnglishTrans,,0,0,0,,{e_sub}")

    ass_content = ass_header + "\n".join(events) + "\n"
    ass_file.write_text(ass_content, encoding="utf-8")
    print(f"[✓] Generated ASS subtitle file [{aspect_ratio}]: {ass_file}")

def main():
    if not SB_PATH.exists():
        print(f"[!] Storyboard file not found: {SB_PATH}")
        sys.exit(1)

    sb_data = json.loads(SB_PATH.read_text(encoding="utf-8"))
    sb_data["shots"] = ALL_SHOTS
    total_dur = sum(s["duration"] for s in ALL_SHOTS)
    sb_data["episode"]["total_duration_sec"] = round(total_dur, 2)

    SB_PATH.write_text(json.dumps(sb_data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[✓] Storyboard updated with {len(ALL_SHOTS)} precision shots! Total duration: {total_dur:.2f}s")

    generate_subtitles_for_aspect("16:9")
    generate_subtitles_for_aspect("9:16")
    print("[✓] Regenerated 16:9 and 9:16 ASS and SRT subtitles successfully!")

if __name__ == "__main__":
    main()

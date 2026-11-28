#!/usr/bin/env python3
"""
scripts/sync_episode_02_precision.py
Updates episode_02_doha_2_hariharan.json with millisecond-exact speech recognition
timestamps, verified subtitle text, and direct file mappings.
Also regenerates 16:9 and 9:16 ASS and SRT subtitles.
"""

import json
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
SB_PATH = BASE_DIR / "episode_02_doha_2_hariharan.json"

SHOT_UPDATES = {
    "01a": {
        "duration": 3.82,
        "narration_script": "बुद्धिहीन तनु जानिके (Sung by Hariharan)",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "बुद्धिहीन तनु जानिके - अपने सीमित ज्ञान और देह-भाव का बोध",
        "subtitle_english": "Buddhiheen Tanu Janike - Acknowledging mortal limitations",
        "file": "01_Camera_pushing_into_temple_sanctum_hanuman_ji_inside.mp4",
        "existing_source_file": "01_Camera_pushing_into_temple_sanctum_hanuman_ji_inside.mp4"
    },
    "01b": {
        "duration": 3.82,
        "narration_script": "सुमिरौ (Sung by Hariharan)",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "सुमिरौ पवन-कुमार - पवनपुत्र श्री हनुमान का पावन स्मरण",
        "subtitle_english": "Sumirau Pavana-Kumara - Meditating upon the Son of the Wind",
        "file": "ep2_01b_macro_tulsi_mala_chanting.mp4",
        "existing_source_file": ""
    },
    "01c": {
        "duration": 3.81,
        "narration_script": "पवन-कुमार (Sung by Hariharan)",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "पवन-कुमार - प्राण-वायु के स्वामी संकटमोचन",
        "subtitle_english": "Pavana-Kumara - Lord of the Life-Breath and Dispeller of Sorrows",
        "file": "ep2_01c_pavan_putra_celestial_wind_vortex.mp4",
        "existing_source_file": ""
    },
    "02a": {
        "duration": 4.60,
        "narration_script": "चलिए, इस दोहे को अब बहुत ध्यान से समझते हैं।",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "चलिए, इस दोहे को अब बहुत ध्यान से समझते हैं",
        "subtitle_english": "Let us understand this sacred Doha with deep reverence",
        "file": "ep2_02a_devotee_bowing_floor_surrender.mp4",
        "existing_source_file": ""
    },
    "02b": {
        "duration": 8.20,
        "narration_script": "'बुद्धिहीन तनु जानिके' यानी तुलसीदास जी कह रहे हैं कि मैं स्वयं को सीमित बुद्धि और समझ वाला मानता हूँ।",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "'बुद्धिहीन तनु जानिके' यानी मैं स्वयं को सीमित समझ वाला मानता हूँ",
        "subtitle_english": "Buddhiheen Tanu Janike - I consider myself limited in intellect",
        "file": "04b_macro_folded_hands_rudraksha.mp4",
        "existing_source_file": "04b_macro_folded_hands_rudraksha.mp4"
    },
    "02c": {
        "duration": 3.60,
        "narration_script": "मुझे सब कुछ नहीं आता, मेरा ज्ञान अधूरा है।",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "मुझे सब कुछ नहीं आता, मेरा ज्ञान अधूरा है",
        "subtitle_english": "I do not know everything; my knowledge is incomplete",
        "file": "ep2_02c_single_diya_infinite_darkness.mp4",
        "existing_source_file": ""
    },
    "02d": {
        "duration": 11.70,
        "narration_script": "यहाँ तुलसीदास जी हमें एक बहुत बड़ी सीख देते हैं। जब हम भगवान के सामने प्रार्थना करते हैं, तो हमें अपने ज्ञान और अहंकार का घमंड छोड़कर विनम्र भाव से जाना चाहिए।",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "भगवान के सामने ज्ञान और अहंकार छोड़कर विनम्र भाव से जाना चाहिए",
        "subtitle_english": "Surrender intellectual pride and approach God with humility",
        "file": "ep2_02d_dissolving_shadow_of_human_ego.mp4",
        "existing_source_file": ""
    },
    "02e": {
        "duration": 8.70,
        "narration_script": "'सुमिरौं पवन-कुमार' यानी हे पवनपुत्र हनुमान जी, मैं आपका स्मरण करता हूँ, आपकी शरण में आता हूँ।",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "'सुमिरौं पवन-कुमार' यानी हे पवनपुत्र, मैं आपकी शरण में आता हूँ",
        "subtitle_english": "Sumirau Pavana-Kumara - O Hanuman, I take refuge in You",
        "file": "04_God_Lord_Hanuman_looking_up_serenely_b0383910.mp4",
        "existing_source_file": "04_God_Lord_Hanuman_looking_up_serenely_b0383910.mp4"
    },
    "03a": {
        "duration": 3.50,
        "narration_script": "अब समझिए, तुलसीदास जी हनुमान जी को क्यों याद कर रहे हैं?",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "तुलसीदास जी हनुमान जी को क्यों याद कर रहे हैं?",
        "subtitle_english": "Why does Tulsidas invoke Lord Hanuman?",
        "file": "ep2_03a_pavan_putra_wind_over_pilgrim.mp4",
        "existing_source_file": ""
    },
    "03b": {
        "duration": 2.90,
        "narration_script": "क्योंकि उन्हें अपनी सीमाओं का एहसास है...",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "क्योंकि उन्हें अपनी मानवीय सीमाओं का गहरा एहसास है...",
        "subtitle_english": "Because he is acutely aware of human limitations...",
        "file": "ep2_03b_seeker_walking_through_mist.mp4",
        "existing_source_file": ""
    },
    "03c": {
        "duration": 6.70,
        "narration_script": "...और वे जानते हैं कि सही मार्ग पर चलने के लिए ईश्वर की कृपा और मार्गदर्शन आवश्यक है।",
        "lyric_devanagari": "बुद्धिहीन तनु जानिके, सुमिरौ पवन-कुमार।",
        "subtitle_hindi": "सही मार्ग पर चलने के लिए ईश्वर की कृपा और मार्गदर्शन आवश्यक है",
        "subtitle_english": "Divine grace and guidance are essential to walk the righteous path",
        "file": "04c_ayodhya_temple_spires_sunrise.mp4",
        "existing_source_file": "04c_ayodhya_temple_spires_sunrise.mp4"
    },
    "04a": {
        "duration": 3.69,
        "narration_script": "बल (Sung by Hariharan)",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "बल - वज्र के समान अटूट आत्मिक और शारीरिक शक्ति",
        "subtitle_english": "Bala - Indomitable spiritual and physical strength",
        "file": "ep2_04a_golden_gada_vajra_strength.mp4",
        "existing_source_file": ""
    },
    "04b": {
        "duration": 3.69,
        "narration_script": "बुधि (Sung by Hariharan)",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "बुद्धि - सत्य और असत्य का भेद करने वाला विवेक",
        "subtitle_english": "Budhi - Sharp discernment and luminous clarity of mind",
        "file": "05b_macro_blazing_diya_embers.mp4",
        "existing_source_file": "05b_macro_blazing_diya_embers.mp4"
    },
    "04c": {
        "duration": 3.69,
        "narration_script": "बिद्या देहु मोहि (Sung by Hariharan)",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "विद्या - आत्मज्ञान और अज्ञानता का नाश करने वाला बोध",
        "subtitle_english": "Bidya - Sacred Vedic knowledge that dispels ignorance",
        "file": "ep2_04c_sacred_palm_leaf_scriptures_vidya.mp4",
        "existing_source_file": ""
    },
    "04d": {
        "duration": 3.68,
        "narration_script": "हरहु कलेस बिकार (Sung by Hariharan)",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "हरहु कलेस बिकार - मन के समस्त दुःख और विकारों का नाश",
        "subtitle_english": "Harahu Kalesa Bikara - Burning away all suffering and impurities",
        "file": "ep2_04d_yajna_fire_consuming_kalesa.mp4",
        "existing_source_file": ""
    },
    "05a": {
        "duration": 8.10,
        "narration_script": "अब इस दोहे की दूसरी पंक्ति समझिए, जहाँ तुलसीदास जी हनुमान जी से चार बहुत महत्वपूर्ण बातें माँगते हैं।",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "दूसरी पंक्ति: तुलसीदास जी हनुमान जी से चार महत्वपूर्ण बातें माँगते हैं",
        "subtitle_english": "Line 2: Tulsidas asks Hanuman for four vital blessings",
        "file": "05_Glowing_sacred_symbols_orbit_a2fb7aeb.mp4",
        "existing_source_file": "05_Glowing_sacred_symbols_orbit_a2fb7aeb.mp4"
    },
    "05b": {
        "duration": 5.60,
        "narration_script": "'बल' यानी शरीर और मन की शक्ति, ताकि हम कठिनाइयों का सामना कर सकें।",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "'बल' यानी शरीर और मन की शक्ति, ताकि हम कठिनाइयों से लड़ सकें",
        "subtitle_english": "'Bala' is strength of body and mind to face adversity",
        "file": "ep2_05b_warrior_monk_standing_resolute.mp4",
        "existing_source_file": ""
    },
    "05c": {
        "duration": 5.80,
        "narration_script": "'बुद्धि' यानी सही और गलत में अंतर समझने और सही निर्णय लेने की क्षमता।",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "'बुद्धि' यानी सही-गलत में भेद और सही निर्णय लेने की क्षमता",
        "subtitle_english": "'Budhi' is wisdom to discern right from wrong and decide wisely",
        "file": "ep2_05c_macro_eye_reflecting_steady_flame.mp4",
        "existing_source_file": ""
    },
    "05d": {
        "duration": 4.35,
        "narration_script": "'विद्या' यानी सच्चा ज्ञान, जो हमें अज्ञानता से बाहर निकालता है।",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "'विद्या' यानी सच्चा ज्ञान, जो हमें अज्ञानता से बाहर निकालता है",
        "subtitle_english": "'Vidya' is true knowledge that liberates us from ignorance",
        "file": "ep2_05d_sunlight_illuminating_sacred_scroll.mp4",
        "existing_source_file": ""
    },
    "05e": {
        "duration": 4.95,
        "narration_script": "'देहु मोहि' यानी हे प्रभु, मुझे ये तीनों गुण प्रदान कीजिए।",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "'देहु मोहि' यानी हे प्रभु, मुझे ये तीनों गुण प्रदान कीजिए",
        "subtitle_english": "'Dehu Mohi' means Lord, grant these three virtues unto me",
        "file": "05c_golden_blessing_light_devotee.mp4",
        "existing_source_file": "05c_golden_blessing_light_devotee.mp4"
    },
    "06a": {
        "duration": 5.85,
        "narration_script": "इसके बाद वे कहते हैं... 'हरहु कलेस बिकार'। 'हरहु' यानी दूर कर दीजिए।",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "'हरहु कलेस बिकार' - 'हरहु' यानी दूर कर दीजिए",
        "subtitle_english": "'Harahu Kalesa Bikara' - 'Harahu' means eradicate completely",
        "file": "ep2_06a_dark_storm_clouds_churning_kalesa.mp4",
        "existing_source_file": ""
    },
    "06b": {
        "duration": 11.20,
        "narration_script": "'कलेस' यानी जीवन के दुख, परेशानियाँ और मानसिक कष्ट। और 'बिकार' यानी हमारे मन की बुराइयाँ, जैसे क्रोध, लोभ, मोह और अहंकार।",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "'कलेस' यानी कष्ट, और 'बिकार' यानी क्रोध, लोभ, मोह और अहंकार",
        "subtitle_english": "'Kalesa' is suffering; 'Bikara' is anger, greed, ego and lust",
        "file": "ep2_06b_havan_flame_vaporizing_dark_smoke.mp4",
        "existing_source_file": ""
    },
    "06c": {
        "duration": 19.20,
        "narration_script": "यानी तुलसीदास जी प्रार्थना कर रहे हैं: हे प्रभु! मुझे इतनी शक्ति दीजिए कि मैं कठिनाइयों से लड़ सकूँ, इतनी बुद्धि दीजिए कि मैं सही रास्ता चुन सकूँ, इतना ज्ञान दीजिए कि मैं अज्ञानता से मुक्त हो सकूँ और मेरे मन से सारी बुराइयों और कष्टों को दूर कर दीजिए।",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "हे प्रभु! शक्ति, बुद्धि, ज्ञान दीजिए और सारे कष्ट दूर कर दीजिए",
        "subtitle_english": "Lord! Grant me strength, wisdom, truth and dispel all my sorrows",
        "file": "ep2_06c_crystal_water_droplet_calm_basin.mp4",
        "existing_source_file": ""
    },
    "07a": {
        "duration": 5.20,
        "narration_script": "इस पूरे दोहे का सार यही है कि भगवान से केवल सुख नहीं माँगना चाहिए...",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "दोहे का सार: भगवान से केवल सांसारिक सुख नहीं माँगना चाहिए...",
        "subtitle_english": "Essence: Do not pray merely for worldly comforts...",
        "file": "ep2_07a_material_gold_fading_in_shadow.mp4",
        "existing_source_file": ""
    },
    "07b": {
        "duration": 3.75,
        "narration_script": "...बल्कि वह शक्ति, बुद्धि और ज्ञान भी माँगना चाहिए...",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "...बल्कि वह शक्ति, बुद्धि और ज्ञान भी माँगना चाहिए...",
        "subtitle_english": "...but pray for that strength, wisdom and knowledge...",
        "file": "ep2_07b_pilgrim_walking_boldly_in_storm.mp4",
        "existing_source_file": ""
    },
    "07c": {
        "duration": 3.30,
        "narration_script": "...जिससे हम जीवन की हर परिस्थिति का सामना कर सकें।",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "...जिससे हम जीवन की हर परिस्थिति का सामना कर सकें",
        "subtitle_english": "...so that we can overcome every situation in life",
        "file": "ep2_07c_hanuman_golden_protective_aura.mp4",
        "existing_source_file": ""
    },
    "08a": {
        "duration": 1.30,
        "narration_script": "[Spiritual Reverence Pause - Flute Swell]",
        "lyric_devanagari": "बल बुधि बिद्या देहु मोहि, हरहु कलेस बिकार॥",
        "subtitle_hindi": "संकटमोचन श्री हनुमान का परम शांत और अभय स्वरूप",
        "subtitle_english": "Hanuman's serene and fear-dispelling divine presence",
        "file": "ep2_08a_hanuman_close_face_serene_grace.mp4",
        "existing_source_file": ""
    },
    "09a": {
        "duration": 3.15,
        "narration_script": "अगर यह अर्थ आपके दिल तक पहुँचा, तो इसे अपनों के साथ शेयर करें,",
        "lyric_devanagari": "अगला भाग: चौपाई १ - जय हनुमान ज्ञान गुन सागर...",
        "subtitle_hindi": "अगर यह अर्थ आपके दिल तक पहुँचा, तो इसे अपनों के साथ शेयर करें,",
        "subtitle_english": "If this meaning touched your heart, share with loved ones,",
        "file": "06a_temple_bell_tolling_dutch_angle.mp4",
        "existing_source_file": "06a_temple_bell_tolling_dutch_angle.mp4"
    },
    "09b": {
        "duration": 3.15,
        "narration_script": "...और चैनल को सब्सक्राइब करें।",
        "lyric_devanagari": "अगला भाग: चौपाई १ - जय हनुमान ज्ञान गुन सागर...",
        "subtitle_hindi": "...और चैनल को सब्सक्राइब करें।",
        "subtitle_english": "...and subscribe for upcoming Chaupais.",
        "file": "06_Temple_diya_flame_flickering_46fa37c6.mp4",
        "existing_source_file": "06_Temple_diya_flame_flickering_46fa37c6.mp4"
    },
    "09c": {
        "duration": 2.59,
        "narration_script": "जय श्री राम!",
        "lyric_devanagari": "अगला भाग: चौपाई १ - जय हनुमान ज्ञान गुन सागर...",
        "subtitle_hindi": "जय श्री राम! जय वीर हनुमान!",
        "subtitle_english": "Jai Shree Ram! Victory to Lord Hanuman!",
        "file": "ep2_09c_saffron_flag_twilight_stars.mp4",
        "existing_source_file": ""
    }
}

def main():
    with open(SB_PATH, "r", encoding="utf-8") as f:
        sb = json.load(f)

    total_calc = 0.0
    for s in sb["shots"]:
        sid = s["id"]
        if sid in SHOT_UPDATES:
            up = SHOT_UPDATES[sid]
            for k, v in up.items():
                s[k] = v
            total_calc += s["duration"]

    sb["episode"]["total_duration_sec"] = round(total_calc, 2)

    with open(SB_PATH, "w", encoding="utf-8") as f:
        json.dump(sb, f, indent=2, ensure_ascii=False)

    print(f"[✓] Storyboard updated with precision speech timings! Total duration: {total_calc:.2f}s")

    # Generate ASS & SRT subtitles
    sys.path.insert(0, str(BASE_DIR))
    from scripts.assemble_episode import generate_subtitles
    for aspect in ["16:9", "9:16"]:
        generate_subtitles(sb, aspect_ratio=aspect, sb_name=SB_PATH.name)
    print("[✓] Regenerated 16:9 and 9:16 ASS and SRT subtitles successfully!")

if __name__ == "__main__":
    main()

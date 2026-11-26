#!/usr/bin/env python3
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

with open(BASE_DIR / 'episode_01_doha_1_take2.json', 'r', encoding='utf-8') as f:
    d = json.load(f)

d['episode']['title_hindi'] = 'प्रारंभिक दोहा १: मन रूपी दर्पण की शुद्धि (Hariharan Vocal Experiment)'
d['episode']['title_english'] = 'Opening Doha 1: Cleansing the Mirror of the Mind (Hariharan Vocal Experiment)'
d['episode']['total_duration_sec'] = 67.98

shot_updates = {
    '02a': {
        'duration': 4.00,
        'subtitle_hindi': 'श्रीगुरु चरन सरोज रज - गुरु के कमल रूपी कोमल चरण',
        'subtitle_english': 'Shri Guru Charana Saroja Raja - Lotus feet of the Guru',
        'narration_script': 'श्रीगुरु चरन सरोज रज (Sung by Hariharan)'
    },
    '02b': {
        'duration': 4.00,
        'subtitle_hindi': 'निज मनु मुकुरु सुधारि - अपने मन रूपी दर्पण को साफ़ करना',
        'subtitle_english': 'Nija Manu Mukuru Sudhari - Cleansing the mirror of the mind',
        'narration_script': 'निज मनु मुकुरु सुधारि (Sung by Hariharan)'
    },
    '02c': {
        'duration': 3.80,
        'subtitle_hindi': 'सरोज यानी कमल - पावन एवं निष्कलंक',
        'subtitle_english': 'Saroja means Lotus - Pure and unblemished',
        'narration_script': 'यहाँ सरोज यानी कमल'
    },
    '02d': {
        'duration': 4.99,
        'subtitle_hindi': 'रज यानी पावन धूलि - चरणों की पवित्र रज',
        'subtitle_english': "Raja means Sacred Dust - Divine pollen from the Guru's feet",
        'narration_script': 'और रज यानी चरणों की पावन धूल।'
    },
    '04a': {
        'duration': 5.40,
        'subtitle_hindi': 'बरनउँ रघुबर बिमल जसु - श्री राम के निर्मल यश का गुणगान',
        'subtitle_english': 'Baranau Raghubara Bimala Jasu - Singing the pure glory of Rama',
        'narration_script': 'बरनउँ रघुबर बिमल जसु (Sung by Hariharan)'
    },
    '04b': {
        'duration': 5.45,
        'subtitle_hindi': 'जो दायकु फल चारि - जीवन के चारों फल प्रदान करने वाला',
        'subtitle_english': 'Jo Dayaku Phala Chari - Bestowing all four fruits of life',
        'narration_script': 'जो दायकु फल चारि (Sung by Hariharan)'
    },
    '04c': {
        'duration': 5.05,
        'subtitle_hindi': 'बरनउँ यानी गुणगान - प्रभु के पावन चरित्र का कीर्तन',
        'subtitle_english': 'Baranau means Singing Praise - Chanting divine glory',
        'narration_script': 'बरनउँ यानी गुणगान, प्रभु श्री राम के निर्मल चरित्र का।'
    }
}

for s in d['shots']:
    sid = s['id']
    if sid in shot_updates:
        s.update(shot_updates[sid])

out_json = BASE_DIR / 'episode_01_doha_1_hariharan_experiment.json'
with open(out_json, 'w', encoding='utf-8') as f:
    json.dump(d, f, indent=2, ensure_ascii=False)

print(f'[✓] Successfully created: {out_json}')

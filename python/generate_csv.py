import json, csv, os

script_dir = os.path.dirname(os.path.abspath(__file__))
json_path = os.path.join(script_dir, '..', 'data', 'cases.json')
csv_path = os.path.join(script_dir, '..', 'data', 'cases.csv')

with open(json_path, 'r', encoding='utf-8') as f:
    cases = json.load(f)

fieldnames = ['case_id', 'symptom', 'topology_note', 'show_output', 'expected_fault', 'osi_layer', 'concept_tag', 'severity']

with open(csv_path, 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    for case in cases:
        writer.writerow({k: case.get(k, '') for k in fieldnames})

print(f"Generated {csv_path} with {len(cases)} cases")

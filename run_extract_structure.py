#!/usr/bin/env python3
import json
import os
import subprocess
import tempfile
import sys

PROJECT_ROOT = "/home/d/sunnypilot-pc"
UNDERSTAND_DIR = os.path.join(PROJECT_ROOT, ".understand-anything")
BATCHES_PATH = os.path.join(UNDERSTAND_DIR, "intermediate", "batches.json")
SCAN_RESULT_PATH = os.path.join(UNDERSTAND_DIR, "intermediate", "scan-result.json")
EXTRACT_SCRIPT = os.path.join("/home/d/.copilot/skills/understand", "extract-structure.mjs")

# Load batches and scan result
with open(BATCHES_PATH) as f:
    batches_data = json.load(f)
with open(SCAN_RESULT_PATH) as f:
    scan_data = json.load(f)

# Map from file path to file info from scan result
path_to_file_info = {f['path']: f for f in scan_data['files']}

all_results = []
all_files_skipped = []

batches = batches_data['batches']
print(f"Found {len(batches)} batches to process.")

for i, batch in enumerate(batches):
    print(f"Processing batch {i+1}/{len(batches)} with {len(batch['files'])} files...")

    # Prepare batchFiles for input
    batch_files_input = []
    for file_path in batch['files']:
        file_info = path_to_file_info.get(file_path)
        if file_info is None:
            print(f"  Warning: File {file_path} not found in scan result. Skipping.")
            continue
        batch_files_input.append({
            "path": file_path,
            "language": file_info['language'],
            "sizeLines": file_info['sizeLines'],
            "fileCategory": file_info['fileCategory']
        })

    # Create input JSON
    input_data = {
        "projectRoot": PROJECT_ROOT,
        "batchFiles": batch_files_input,
        "batchImportData": {}  # We don't have import data yet, but the script expects it
    }

    # Write input to a temporary file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f_in:
        json.dump(input_data, f_in)
        input_path = f_in.name

    # Output file for this batch
    output_path = os.path.join(UNDERSTAND_DIR, "tmp", f"ua-file-extract-results-{i}.json")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # Run the extract-structure.mjs script
    cmd = ["node", EXTRACT_SCRIPT, input_path, output_path]
    print(f"  Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print(f"  Error running extract-structure.mjs for batch {i}:")
        print(f"  stderr: {result.stderr}")
        # We'll continue and see if we got any output anyway

    # Read the output
    if os.path.exists(output_path):
        with open(output_path) as f_out:
            output_data = json.load(f_out)
        all_results.extend(output_data.get('results', []))
        all_files_skipped.extend(output_data.get('filesSkipped', []))
        print(f"  Processed {len(output_data.get('results', []))} files, skipped {len(output_data.get('filesSkipped', []))}")
    else:
        print(f"  Warning: No output file generated for batch {i}")

    # Clean up input file
    os.unlink(input_path)

# Combine all results into a single output
combined_output = {
    "scriptCompleted": True,
    "filesAnalyzed": len(all_results),
    "filesSkipped": list(set(all_files_skipped)),  # deduplicate
    "results": all_results
}

# Write the combined output
combined_output_path = os.path.join(UNDERSTAND_DIR, "intermediate", "extract-results.json")
with open(combined_output_path, 'w') as f_out:
    json.dump(combined_output, f_out, indent=2)

print(f"Combined extraction complete. Results written to {combined_output_path}")
print(f"Total files analyzed: {len(all_results)}")
print(f"Total files skipped: {len(set(all_files_skipped))}")
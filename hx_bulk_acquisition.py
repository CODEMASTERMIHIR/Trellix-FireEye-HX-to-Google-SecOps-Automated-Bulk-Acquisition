
#!/usr/bin/env python3

import json
import base64
import requests
import urllib3
import sys
from pathlib import Path

# ============================================================
# CONFIGURATION
# ============================================================

HX_BASE_URL = (
    "YOUR URL"
)

USERNAME = "USERNAME"
PASSWORD = "PASSWORD"

# Your acquisition configuration file
JSON_FILE = "Standard Investigative Details-win.json"

# HXTool's All hosts host-set ID
HOSTSET_ID = 0

# Required Google SecOps audit comment
COMMENT = "Created by Google SecOps"

# Keep True for initial testing.
# Change to False only after validating the request.
DRY_RUN = True

VERIFY_TLS = False
TIMEOUT = 120

API_BASE = f"{HX_BASE_URL}/hx/api/v3"

# ============================================================
# INITIALIZATION
# ============================================================

urllib3.disable_warnings(
    urllib3.exceptions.InsecureRequestWarning
)

session = requests.Session()
session.verify = VERIFY_TLS

session.headers.update({
    "Accept": "application/json",
    "Content-Type": "application/json"
})


# ============================================================
# HTTP ERROR HANDLING
# ============================================================

def check_response(response, operation):

    if not response.ok:
        raise RuntimeError(
            f"{operation} failed\n"
            f"HTTP Status: {response.status_code}\n"
            f"Response: {response.text}"
        )


# ============================================================
# AUTHENTICATION
# ============================================================

def authenticate():

    url = f"{HX_BASE_URL}/hx/api/v1/token"

    response = requests.get(
        url,
        auth=(USERNAME, PASSWORD),
        verify=VERIFY_TLS,
        timeout=30
    )

    if response.status_code != 204:
        raise RuntimeError(
            f"Authentication failed: "
            f"HTTP {response.status_code}\n"
            f"{response.text}"
        )

    token = response.headers.get("X-FeApi-Token")

    if not token:
        raise RuntimeError(
            "Authentication succeeded but API token was not returned."
        )

    session.headers.update({
        "X-FeApi-Token": token
    })

    print("[+] HX authentication successful")


# ============================================================
# LOAD ACQUISITION CONFIGURATION
# ============================================================

def load_acquisition_script():

    file_path = Path(__file__).resolve().parent / JSON_FILE

    if not file_path.exists():
        raise FileNotFoundError(
            f"Acquisition JSON not found: {file_path}"
        )

    with open(file_path, "r", encoding="utf-8") as file:
        config = json.load(file)

    if not isinstance(config.get("commands"), list):
        raise ValueError(
            "Invalid acquisition configuration: "
            "'commands' array not found."
        )

    if not config["commands"]:
        raise ValueError("Acquisition configuration contains no commands.")

    script = json.dumps(
        config,
        separators=(",", ":")
    )

    print(
        f"[+] Loaded acquisition configuration: "
        f"{len(config['commands'])} commands"
    )

    return script


# ============================================================
# VERIFY ALL HOSTS HOST SET
# ============================================================

def verify_hostset():

    url = f"{API_BASE}/host_sets/{HOSTSET_ID}"

    response = session.get(
        url,
        timeout=30
    )

    check_response(response, "Host-set verification")

    result = response.json()

    print(f"[+] Host set ID {HOSTSET_ID} is accessible")
    print("[+] Host-set response:")
    print(json.dumps(result, indent=2))

    return result


# ============================================================
# SUBMIT BULK ACQUISITION
# ============================================================

def submit_bulk_acquisition(script):

    # HX API expects the script encoded in Base64.
    encoded_script = base64.b64encode(
        script.encode("utf-8")
    ).decode("ascii")

    payload = {
        "scripts": [
            {
                "platform": "*",
                "b64": encoded_script
            }
        ],
        "host_set": {
            "_id": HOSTSET_ID
        },
        "comment": COMMENT
    }

    print("\n========== ACQUISITION DETAILS ==========")
    print(f"Host set ID : {HOSTSET_ID}")
    print(f"Comment     : {COMMENT}")
    print(f"Script size : {len(script.encode('utf-8'))} bytes")
    print(f"Dry run     : {DRY_RUN}")
    print("=========================================\n")

    if DRY_RUN:
        print("[DRY RUN] Request not submitted.")
        print("[DRY RUN] Payload prepared successfully.")
        return

    url = f"{API_BASE}/acqs/bulk"

    print("[+] Submitting bulk acquisition...")

    response = session.post(
        url,
        json=payload,
        timeout=TIMEOUT
    )

    check_response(
        response,
        "Bulk acquisition submission"
    )

    try:
        result = response.json()
    except ValueError:
        raise RuntimeError(
            f"HX returned a non-JSON response:\n{response.text}"
        )

    print("\n[+] HX API response:")
    print(json.dumps(result, indent=2))

    data = result.get("data", {})
    acquisition_id = data.get("_id")

    if acquisition_id is not None:
        print("\n[SUCCESS] Bulk acquisition submitted.")
        print(f"[+] Bulk acquisition ID: {acquisition_id}")
    else:
        print(
            "\n[WARNING] Request returned successfully, "
            "but no acquisition ID was found in the response."
        )


# ============================================================
# MAIN
# ============================================================

def main():

    if USERNAME == "YOUR_HX_USERNAME":
        raise RuntimeError("Configure your HX username in the script.")

    if PASSWORD == "YOUR_HX_PASSWORD":
        raise RuntimeError("Configure your HX password in the script.")

    try:

        authenticate()

        script = load_acquisition_script()

        verify_hostset()

        submit_bulk_acquisition(script)

    except requests.exceptions.RequestException as error:

        print(f"\n[HTTP ERROR] {error}")
        sys.exit(1)

    except Exception as error:

        print(f"\n[ERROR] {error}")
        sys.exit(1)

def verify_comment():

    url = f"{API_BASE}/acqs/bulk"

    params = {
        "comment": "Created by Google SecOps",
        "offset": 0
    }

    response = session.get(
        url,
        params=params,
        timeout=30
    )

    check_response(response, "Comment verification")

    result = response.json()

    print("\n========== COMMENT VERIFICATION ==========")
    print(json.dumps(result, indent=2))

    entries = result.get("data", {}).get("entries", [])

    if entries:
        print("\n[+] Matching acquisition records found.")

        for entry in entries:
            print("Acquisition ID:", entry.get("_id"))
            print("Comment:", entry.get("comment"))

            if entry.get("comment") == "Created by Google SecOps":
                print("[CONFIRMED] Exact comment found in HX.")
            else:
                print("[WARNING] Comment does not match.")
    else:
        print("[NOT FOUND] No matching acquisition records returned.")

if __name__ == "__main__":
    main()
    authenticate()
    verify_comment()
